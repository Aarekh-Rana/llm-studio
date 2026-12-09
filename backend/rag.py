"""Study Buddy retrieval: load -> chunk (fixed or smart) -> embed -> FAISS + BM25 -> rerank -> (web)."""
import json
import math
import re
from functools import lru_cache
from pathlib import Path

import faiss
import numpy as np
from rank_bm25 import BM25Okapi

from backend.config import EMBED_MODEL, INDEX_DIR, RERANK_MODEL, UPLOAD_DIR
from backend.router import study_setup

SUPPORTED_FILES = {".pdf", ".docx", ".txt", ".md"}
WORDS_PER_TOKEN = 0.75
OVERLAP = 0.15
# bge models want this prefix on the question (not on the passages) for retrieval.
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
# Below this rerank score the documents probably don't answer the question.
WEAK_MATCH = 0.3

_loaded_indexes = {}


# ---------- loading and chunking ----------

def read_document(path):
    """Return a list of (page_label, text) for one file."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(path)
        return [(f"p.{i}", page.extract_text() or "") for i, page in enumerate(reader.pages, start=1)]
    if suffix == ".docx":
        import docx
        paragraphs = [p.text for p in docx.Document(path).paragraphs]
        return [("", "\n".join(paragraphs))]
    return [("", path.read_text(encoding="utf-8", errors="ignore"))]


def chunk_text(text, chunk_size=500):
    """Split text into chunks of about `chunk_size` tokens with a small overlap."""
    words = text.split()
    size = max(20, int(chunk_size * WORDS_PER_TOKEN))
    step = size - int(size * OVERLAP)
    chunks = []
    for start in range(0, len(words), step):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break
    return chunks


# ---------- smart chunking: structure + recursive + similarity ----------

# bge-small puts most cosine scores between 0.6 and 1.0, so "same topic" needs a high bar.
SAME_TOPIC = 0.75
MARKDOWN_HEADING = re.compile(r"^#{1,6}\s+(.+)$")


def is_heading(line):
    """Markdown headings, or a short line with no end punctuation (common in PDF/Word titles)."""
    if MARKDOWN_HEADING.match(line):
        return True
    words = line.split()
    return 0 < len(words) <= 10 and line[0].isupper() and line[-1] not in ".,:;!?)\"'"


def split_sections(text):
    """Return [(heading, [paragraph, ...])]. Paragraphs are blank-line blocks, or lines if there are no blank lines."""
    text = text.replace("\r", "")
    sections = [["", []]]
    for block in re.split(r"\n\s*\n" if "\n\n" in text else r"\n", text):
        block = block.strip()
        if not block:
            continue
        first, _, rest = block.partition("\n")
        if is_heading(first.strip()):
            heading = MARKDOWN_HEADING.sub(r"\1", first.strip())
            sections.append([heading, []])
            block = rest.strip()
        if block:
            sections[-1][1].append(" ".join(block.split()))
    return [(heading, paragraphs) for heading, paragraphs in sections if paragraphs]


def split_long(paragraph, max_words):
    """Recursive split: keep the paragraph if it fits, else go to sentences, else to fixed word windows."""
    if len(paragraph.split()) <= max_words:
        return [paragraph]
    pieces, current = [], ""
    for sentence in re.split(r"(?<=[.!?])\s+", paragraph):
        if len(sentence.split()) > max_words:
            pieces += [current] if current else []
            pieces += chunk_text(sentence, int(max_words / WORDS_PER_TOKEN))
            current = ""
        elif len((current + " " + sentence).split()) > max_words:
            pieces.append(current)
            current = sentence
        else:
            current = (current + " " + sentence).strip()
    return pieces + ([current] if current else [])


def merge_by_topic(pieces, max_words):
    """Join neighbouring pieces while they fit and talk about the same thing."""
    if len(pieces) < 2:
        return pieces
    vectors = embed(pieces)
    chunks = [pieces[0]]
    for i in range(1, len(pieces)):
        same_topic = float(vectors[i] @ vectors[i - 1]) >= SAME_TOPIC
        too_small = min(len(chunks[-1].split()), len(pieces[i].split())) < max_words // 4
        fits = len((chunks[-1] + " " + pieces[i]).split()) <= max_words
        if fits and (same_topic or too_small):
            chunks[-1] += "\n\n" + pieces[i]
        else:
            chunks.append(pieces[i])
    return chunks


def smart_chunks(text, chunk_size=500):
    """Return [(heading, chunk)]. Sections never mix; the heading is put on top of every chunk."""
    max_words = max(20, int(chunk_size * WORDS_PER_TOKEN))
    result = []
    for heading, paragraphs in split_sections(text):
        pieces = [piece for paragraph in paragraphs for piece in split_long(paragraph, max_words)]
        result += [(heading, chunk) for chunk in merge_by_topic(pieces, max_words)]
    return result


def chunk_files(files, chunk_size, chunking="fixed"):
    chunks = []
    for path in files:
        name = Path(path).name
        for page, text in read_document(path):
            title = f"{name}, {page}" if page else name
            if chunking == "smart":
                for heading, piece in smart_chunks(text, chunk_size):
                    # The heading goes into the text too, so both search methods can match on it.
                    chunks.append({"title": f"{title} - {heading}" if heading else title,
                                   "text": f"{heading}\n{piece}" if heading else piece})
            else:
                chunks += [{"title": title, "text": piece} for piece in chunk_text(text, chunk_size)]
    return chunks


# ---------- embedding and index ----------

@lru_cache(maxsize=1)
def get_embedder():
    # Imported here because loading torch takes a few seconds.
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(EMBED_MODEL, device="cpu")


def embed(texts, is_query=False):
    if is_query:
        texts = [QUERY_PREFIX + t for t in texts]
    vectors = get_embedder().encode(texts, normalize_embeddings=True, convert_to_numpy=True)
    return np.asarray(vectors, dtype="float32")


def tokenize(text):
    return re.findall(r"\w+", text.lower())


def build_index(chunks):
    vectors = embed([c["text"] for c in chunks])
    vector_index = faiss.IndexFlatIP(vectors.shape[1])  # inner product = cosine on normalized vectors
    vector_index.add(vectors)
    return {"chunks": chunks, "faiss": vector_index, "bm25": BM25Okapi([tokenize(c["text"]) for c in chunks])}


def uploaded_files(set_id):
    folder = UPLOAD_DIR / set_id
    return sorted(p for p in folder.glob("*") if p.suffix.lower() in SUPPORTED_FILES)


def get_index(set_id, setup=None, files=None):
    """Load an index from memory or disk, or build it from the set's files."""
    setup = setup or study_setup()
    chunk_size, chunking = setup["chunk_size"], setup.get("chunking", "fixed")
    key = (set_id, chunking, chunk_size)
    if key in _loaded_indexes:
        return _loaded_indexes[key]

    folder = INDEX_DIR / set_id / f"{chunking}_{chunk_size}"
    if (folder / "chunks.json").exists():
        chunks = json.loads((folder / "chunks.json").read_text(encoding="utf-8"))
        vector_index = faiss.read_index(str(folder / "vectors.faiss"))
        # BM25 is quick to rebuild, so we don't bother saving it.
        index = {"chunks": chunks, "faiss": vector_index, "bm25": BM25Okapi([tokenize(c["text"]) for c in chunks])}
    else:
        files = files or uploaded_files(set_id)
        chunks = chunk_files(files, chunk_size, chunking)
        if not chunks:
            raise ValueError("No readable text found in the uploaded files.")
        print(f"building index {set_id} ({len(chunks)} chunks, {chunking} {chunk_size})")
        index = build_index(chunks)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "chunks.json").write_text(json.dumps(chunks), encoding="utf-8")
        faiss.write_index(index["faiss"], str(folder / "vectors.faiss"))

    _loaded_indexes[key] = index
    return index


# ---------- search ----------

def vector_search(index, question, k):
    _, ids = index["faiss"].search(embed([question], is_query=True), k)
    return [int(i) for i in ids[0] if i != -1]


def keyword_search(index, question, k):
    scores = index["bm25"].get_scores(tokenize(question))
    best = np.argsort(scores)[::-1][:k]
    return [int(i) for i in best if scores[i] > 0]


def reciprocal_rank_fusion(rankings, k=60):
    """Merge several ranked id lists. Items ranked high in any list float to the top."""
    scores = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking):
            scores[item] = scores.get(item, 0) + 1 / (k + rank + 1)
    return sorted(scores, key=scores.get, reverse=True)


def search_documents(index, question, mode="hybrid", top_k=15):
    if mode == "vector":
        ids = vector_search(index, question, top_k)
    else:
        ids = reciprocal_rank_fusion([
            vector_search(index, question, top_k),
            keyword_search(index, question, top_k),
        ])[:top_k]
    return [dict(index["chunks"][i]) for i in ids]


@lru_cache(maxsize=1)
def get_reranker():
    from sentence_transformers import CrossEncoder
    return CrossEncoder(RERANK_MODEL, device="cpu")


def to_probability(score):
    # Depending on the sentence-transformers version the reranker returns either
    # raw logits or values already squashed to 0..1. Normalise so WEAK_MATCH works for both.
    score = float(score)
    if 0.0 <= score <= 1.0:
        return score
    return 1 / (1 + math.exp(-score))


def rerank(question, chunks, keep=5):
    if not chunks:
        return []
    scores = get_reranker().predict([(question, c["text"]) for c in chunks])
    for chunk, score in zip(chunks, scores):
        chunk["score"] = round(to_probability(score), 3)
    return sorted(chunks, key=lambda c: c["score"], reverse=True)[:keep]


def web_search(question, max_results=3):
    try:
        from ddgs import DDGS
        results = DDGS().text(question, max_results=max_results)
    except Exception as error:  # network down, rate limited, etc. The answer still works without it.
        print("web search failed:", error)
        return []
    return [{"title": r.get("title", "web"), "text": r.get("body", ""), "url": r.get("href")} for r in results]


def find_sources(question, set_id=None, use_web=False, setup=None, files=None, web_fallback=True):
    """Everything Study Buddy will show the model, in order: documents first, web second."""
    setup = setup or study_setup()
    sources = []
    if set_id:
        index = get_index(set_id, setup, files)
        if setup["rerank"]:
            sources = rerank(question, search_documents(index, question, setup["search"], top_k=15), keep=5)
        else:
            sources = search_documents(index, question, setup["search"], top_k=5)

    best_score = max((s.get("score", 1.0) for s in sources), default=0.0)
    if use_web or (web_fallback and best_score < WEAK_MATCH):
        sources += web_search(question)
    return sources
