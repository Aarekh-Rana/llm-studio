# How LLM Studio works: a full walkthrough

This guide explains the whole project from zero: what each part does, which tool we used and why,
how one request travels through the system, how the model competition works, and the problems we hit.
Read it top to bottom the first time; later use it as a map.

---

## 1. The big picture

LLM Studio is a writing app with six "studios" (tabs). You fill in a small form, press **Write it**,
and a local AI model writes the result, word by word, on screen.

The twist: each studio uses **a different model**, the one that won a fair competition for that task.

```
                    ┌──────────────── runs on your laptop ────────────────┐
 You (browser) ──►  React UI  ──►  FastAPI backend  ──►  Ollama  ──►  model (Mistral / Llama / Qwen ...)
   localhost:5173   (frontend/)    (backend/)  :8000      :11434
                                     │
                                     ├── routing.json   "which model for which task"  ◄── written by the competition
                                     └── Study Buddy RAG: your files → chunks → search → best 5 chunks → model

 Claude Desktop ──► mcp_server.py ──► same backend code ──► Ollama       (optional, same tasks as tools)

 Offline, once:  competition/  → every model answers test prompts → OpenAI judge scores them → winners → routing.json
```

Three ideas to remember:

1. **Everything you use day to day is local and free.** Ollama runs the models on your CPU/GPU.
2. **The paid part (OpenAI) is only for judging**, once, to pick winners. The app never calls OpenAI.
3. **The app and the competition use the exact same prompt code**, so the scores describe what users really get.

---

## 2. The tools we used, and why

| Area | Tool | What it does here | Why this one |
| --- | --- | --- | --- |
| Run models | **Ollama** | Downloads and runs open models, gives a local HTTP API | Easiest local LLM runner; handles GPU/CPU split automatically |
| Models | qwen2.5:7b, llama3.1:8b, mistral:7b, gemma2:9b, phi3.5 | The candidates | Small (7–9B, 4-bit) so they fit 16 GB RAM + 4 GB GPU |
| Backend | **FastAPI** + Uvicorn | The web API in Python | Fast, async, automatic input checking with Pydantic |
| Input checking | **Pydantic** | Defines what each form must contain | Bad input is rejected with a clear 422 error before reaching a model |
| HTTP client | **httpx** | Backend talks to Ollama, streaming | Async + streaming support |
| Streaming | **SSE** (Server-Sent Events) | Sends words to the browser as they are written | Simple one-way stream over normal HTTP |
| Frontend | **React 19** + **Vite** | The user interface | React for components, Vite for an instant dev server |
| Styling | **Tailwind CSS v4** | Utility classes for layout and colours | Fast to write; each studio has its own theme via CSS variables |
| Animation | **Framer Motion** | Card → full screen expand, hover effects | `layoutId` makes shared-element animation one line |
| Icons / text | lucide-react, react-markdown | Icons; render the model's Markdown nicely | Small and standard |
| Embeddings | **BAAI/bge-small-en-v1.5** (sentence-transformers) | Turns text into vectors (384 numbers) | Small, fast on CPU, strong for retrieval |
| Vector search | **FAISS** | Finds chunks with the most similar vectors | The standard library for this; very fast |
| Keyword search | **BM25** (rank-bm25) | Finds chunks sharing the exact words | Catches names, numbers, rare terms that vectors miss |
| Reranker | **BAAI/bge-reranker-base** (cross-encoder) | Re-scores the top 15 chunks, keeps the best 5 | Much more accurate than vector search alone |
| File reading | pypdf, python-docx | Read PDF and Word uploads | Pure Python, no extra programs |
| Judge (writing) | **DeepEval G-Eval** + gpt-4o-mini | An LLM grades each answer with a rubric | Standard LLM-as-judge method; gpt-4o-mini is cheap |
| Judge (Study Buddy) | **Ragas** + gpt-4o-mini | RAG-specific metrics (faithfulness etc.) | The standard RAG evaluation library |
| Experiment log | **MLflow** | Saves every score and setting of every run | Lets you compare runs later in a UI |
| AI tool server | **FastMCP** | Exposes the six tasks as MCP tools | Lets Claude Desktop (or any MCP app) use your local models |
| Tests | **pytest** | 20 automatic tests | Catch mistakes without running models |

---

## 3. The journey of one request (step by step)

Example: you open **Melody Maker**, type "first day of summer", pick *happy* + *pop*, press **Write it**.

1. **React** (`frontend/src/components/TaskScreen.jsx`) collects the form values.
2. `frontend/src/api.js → streamEvents()` sends `POST /api/generate/song` with JSON
   `{"topic": "first day of summer", "mood": "happy", "genre": "pop"}`.
   It uses `fetch` and reads the response body as a stream (the browser's `EventSource` can't send POST bodies).
3. **Vite** (`frontend/vite.config.js`) forwards anything starting with `/api` to `localhost:8000`.
   So the browser only ever talks to one address and there are no CORS problems in development.
4. **FastAPI** (`backend/main.py → generate()`) receives it.
   - Unknown task → 404.
   - It checks the body with the Pydantic model for that task (`backend/schemas.py → SongInput`).
     Wrong mood like "angry" → **422** with a clear message. Nothing reaches the model.
5. **Router** (`backend/router.py → model_for("song")`) reads `competition/routing.json`
   and returns `mistral:7b`. It re-reads the file every time, so a new contest result needs no restart.
   If there is no winner yet, it falls back to `DEFAULT_MODEL` from `.env`.
6. **Prompt building** (`backend/tasks.py → build_messages()`) creates the chat:
   - a **system** message (the rules, from `backend/prompts/song.py → SYSTEM`)
   - **few-shot examples**: a fake user request + a perfect answer (for songs, one example matching the mood)
   - the **real user message** made from your inputs (`user_message()`)
7. **Ollama client** (`backend/ollama_client.py → stream_chat()`) calls `POST localhost:11434/api/chat`
   with `stream: true`, the task's **temperature** (song 0.8) and context size.
   Ollama answers with one JSON line per few tokens.
8. **Back to the browser**: `main.py → stream_events()` turns each piece into an SSE event:
   ```
   data: {"type": "token", "text": "Sunshine"}

   data: {"type": "done"}
   ```
   Event types: `sources` (Study Buddy only, sent first), `token`, `done`, `error`.
   If Ollama is off, you get a friendly `error` event instead of a crash.
9. **React** appends each token to the screen (`OutputPanel.jsx`), shows a blinking cursor,
   and renders Markdown. **Stop** aborts the fetch with an `AbortController`.

---

## 4. Folder by folder, file by file

```
llm-studio/
├── backend/            the Python API (the "brain" the UI talks to)
├── frontend/           the React website
├── competition/        golden sets, judges, contest scripts, routing.json (the results)
├── tests/              pytest tests
├── docs/               ARCHITECTURE.md (design) and this guide
├── mcp_server.py       the six tasks as MCP tools
├── requirements.txt    Python packages for the app
├── .env.example        settings template (copy to .env; .env is never committed)
└── README.md           overview, results table, how to run
```

### backend/

| File | Job |
| --- | --- |
| `config.py` | Reads `.env` (Ollama URL, default model) and defines paths (`data/uploads`, `data/index`, `routing.json`) and the embedding/reranker model names. |
| `schemas.py` | One Pydantic class per task = the allowed fields. `StudyInput.set_id` has a strict pattern (`^[a-z0-9-]{1,40}$`) so nobody can send `../../` to read other folders. |
| `prompts/*.py` | One file per task. Each has `TEMPERATURE`, `SYSTEM`, `user_message(inputs)`, `examples_for(inputs)`. |
| `tasks.py` | `build_messages()` (system + examples + request), `stream_task()` and `run_task()` (stream vs full text). |
| `ollama_client.py` | Talks to Ollama: `stream_chat()`, `chat()`, `list_local_models()`. |
| `router.py` | Which model and which Study Buddy setup to use, from `routing.json`. |
| `rag.py` | Everything Study Buddy: read files, chunk, embed, index, search, rerank. |
| `main.py` | The API endpoints (below). |

**API endpoints** (`main.py`):

| Endpoint | What it does |
| --- | --- |
| `GET /api/health` | Is Ollama running, which models are installed (the green pill on the home page) |
| `GET /api/tasks` | Each task's model and a nice label ("Powered by Mistral 7B") |
| `POST /api/generate/{task}` | Joke, song, story, email, news; streams SSE |
| `POST /api/study/upload` | Upload files (max 25 MB each, pdf/docx/txt/md), checks every file **before** saving, builds the index, returns a `set_id` |
| `POST /api/study/ask` | Question + `set_id` → find sources → stream the answer with sources first |

### Why temperatures differ

Temperature = how random the model is. Higher = more creative, lower = more careful.

| Task | Temperature | Reason |
| --- | --- | --- |
| Joke | 0.9 | Surprise is the point |
| Song, Story | 0.8 | Creative but must keep structure |
| Email | 0.4 | Clear and polite, little invention |
| News | 0.3 | Must not invent facts |
| Study | 0.2 | Must stick to your documents |

### frontend/

| File | Job |
| --- | --- |
| `src/tasks.js` | The list of six studios: name, tagline, icon, colours (theme) and form fields. Adding a field here adds it to the form. |
| `src/api.js` | All calls to the backend; `streamEvents()` reads the SSE stream. |
| `src/App.jsx` | Home grid of cards, Ollama status pill, opens a studio. |
| `components/TaskCard.jsx` | One card. `layoutId` lets Framer Motion grow the card into the full screen. |
| `components/TaskScreen.jsx` | The studio: form on the left, output on the right, Esc to close, disables "Write it" while files upload. |
| `components/Field.jsx` | Renders one input/select/textarea from `tasks.js`. |
| `components/OutputPanel.jsx` | Streaming text, Copy, Regenerate, Stop, Download. |
| `components/StudyUpload.jsx` | Drag-and-drop upload for Study Buddy. |
| `components/SourcesPanel.jsx` | Shows which document chunks were used, with their match %. |
| `src/index.css` | Tailwind import + shared styles (`.themed-input`, Markdown styles, blinking cursor). |
| `vite.config.js` | React + Tailwind plugins, `/api` proxy to port 8000. |

**Themes:** each studio sets CSS variables (`--accent`, `--bg`, ...) on its screen, and every component
uses those variables. So one component looks yellow in Giggle Lab and green in Study Buddy.

---

## 5. Study Buddy (RAG) in detail

RAG = **R**etrieval-**A**ugmented **G**eneration: first *find* the relevant text in your documents,
then give only that text to the model and tell it to answer from it, with citations.

```
upload ─► read ─► chunk ─► embed ─► FAISS + BM25 index (saved to data/index/)
question ─► vector search (15) + keyword search (15) ─► merge (RRF) ─► rerank ─► best 5 ─► prompt ─► model
```

### Step 1: Read
`read_document()` turns PDF (per page), Word and text/Markdown into plain text.
PDF pages keep their number, so a source can say "notes.pdf, p.3".

### Step 2: Chunk (cut into pieces)
Models can't read a whole book at once, and search works better on small focused pieces. Two methods:

**Fixed** (`chunk_text`): windows of N tokens (≈ 0.75 words per token) with 15% overlap so a sentence cut
at the edge still appears whole in the next chunk. Simple, but cuts in the middle of topics.

**Smart** (`smart_chunks`), the one we use, in three layers:
1. **Structure:** split by headings (`# Title` in Markdown, or a short title-like line in PDF/Word),
   then by paragraphs. A chunk never mixes two sections.
2. **Recursive:** a paragraph that is too long is split at sentence ends; only one giant sentence
   falls back to fixed windows.
3. **Similarity merge:** neighbouring small pieces are joined if their embeddings are similar
   (cosine ≥ 0.75, same topic) or if one piece is tiny.

Extra: the **section heading is written on top of every chunk**, so both searches can match on it,
and the source card shows "cell_biology.md - Organelles and their functions".

### Step 3: Embed and index
Each chunk becomes a vector with **bge-small** (384 numbers, normalised). Similar meaning → similar vector.
FAISS `IndexFlatIP` stores them; on normalised vectors, inner product = cosine similarity.
BM25 is built from the chunk words. The index is cached in memory and on disk, per setup.

bge models want a special prefix on the *question* (not on the chunks):
`"Represent this sentence for searching relevant passages: "`.

### Step 4: Hybrid search + RRF
- **Vector search** understands meaning ("car" ≈ "vehicle").
- **BM25** matches exact words (names, dates, codes like "ATP").
- **Reciprocal Rank Fusion** merges the two ranked lists: each chunk gets `1 / (60 + rank)` from each list.
  A chunk ranked high in either list rises to the top. No score scaling needed.

### Step 5: Rerank
A **cross-encoder** (bge-reranker-base) reads *question + chunk together* and scores how well the chunk
answers it. This is slower but much smarter than comparing two separate vectors, so we only run it on the
top 15 and keep the best 5. Scores are turned into 0–1 (`to_probability`), shown as "match %".

If the best score is under 0.3 (`WEAK_MATCH`), the documents probably don't contain the answer.
(The code can then try web search, but we decided Study Buddy stays **documents only**.)

### Step 6: Answer with citations
`prompts/study.py` numbers the sources `[1] (title) text ...` and the system prompt says:
answer only from the sources, cite like [1], say so if the answer isn't there.
Three modes: **notes**, **summary**, **qa** (Q&A + "Check yourself" questions).

---

## 6. The competition: how the winners were chosen

### 6.1 Writing tasks (joke, song, story, email, news)

**Golden dataset** (`competition/golden_sets/*.json`): 20 test prompts per task, levels easy/normal/hard.
Each has the inputs and an `expected` description of a good answer (a description, not text to copy):
```json
{"id": "joke-01", "level": "easy", "inputs": {"topic": "cats", "style": "one-liner"},
 "expected": "Three distinct clean one-liners about cats, each with a twist at the end."}
```

**Step 1: generate** (`run_contest.py → generate_outputs`), free and local.
Every model answers all 100 prompts with the *same* prompt code as the app.
The loop is model-first (all tasks for one model, then the next) so each model loads into memory once.
Each answer and its time are saved immediately to `competition/outputs/<task>/<model>.json`,
so a crash can resume where it stopped. If Ollama aborts an answer, it is saved as `[no answer: ...]`
and scored as a failure instead of crashing the run.

**Step 2: judge** (`judge_outputs`), paid, cents.
**G-Eval** (from DeepEval) is the LLM-as-judge method: the judge model (gpt-4o-mini) gets
the prompt, the answer, the expected description and the **rubric steps** (`competition/rubrics.py`),
then gives a score 0–1 with a written reason. We convert to 1–5: `score = 1 + 4 × g_eval`.
Example rubric (news): strong headline · key facts in the lead · neutral tone ·
**heavy penalty for any fact not in the input** · length close to the target.
Already-scored answers are skipped, so re-running never pays twice.

**Step 3: pick winners** (`scoring.py`)
- Average score per model per task.
- **Pass mark 4.0.**
- **Tie rule:** every model within 0.2 of the best is "tied", and the **fastest** of them wins
  (on a laptop, speed matters).
- Scores go to **MLflow** and the winner to `routing.json`.

### 6.2 Study Buddy (`run_rag_contest.py`)

Two stages, because retrieval and writing are different skills:

**Stage 1: retrieval only, 24 setups** = chunking (fixed, smart) × size (300, 500, 800)
× search (vector, hybrid) × reranker (off, on). No local model runs; we only check *what was retrieved*:
- **Context precision:** are the retrieved chunks the relevant ones, ranked high?
- **Context recall:** does the retrieved text contain everything needed for the reference answer?

**Stage 2: answers, 5 models** on the best setup, plus:
- **Faithfulness:** is every claim in the answer supported by the retrieved text? (= no hallucination)
- **Answer relevancy:** does the answer address the question?

Score = average of the metrics. Everything is cached in `competition/outputs/study/` (answers + `scores.json`).

### 6.3 Results

| Task | Model used | Score |
| --- | --- | --- |
| Joke | llama3.1:8b | 3.97 / 5 |
| Song | mistral:7b | 4.45 / 5 |
| Story | qwen2.5:7b | 4.33 / 5 |
| Email | qwen2.5:7b | 4.21 / 5 |
| News | llama3.1:8b | 3.84 / 5 |
| Study | mistral:7b (manual override) | 0.950 Ragas, faithfulness 0.963 |

What we learned:
- **The reranker was the biggest win** in retrieval (+2–6 points). Chunking and search mode only mattered
  without it. 9 setups tied at 0.996, so the test documents were too easy to separate them.
- For Study Buddy we **overrode** the contest: it picked llama by the speed tie-break (2 s faster),
  but mistral was clearly more faithful (0.963 vs 0.912). The override and reason are saved in
  `routing.json → overrides`, so the decision is transparent.
- phi3.5 crashed mid-run and wrote garbled text afterwards, so its low writing scores are not real.

---

## 7. The MCP server (`mcp_server.py`)

**MCP** (Model Context Protocol) is a standard way to give an AI app (like Claude Desktop) extra tools.
`FastMCP("LLM Studio")` + a `@mcp.tool` decorator on six plain Python functions:
`write_joke`, `write_song`, `write_story`, `write_email`, `write_news`, `make_study_notes`.

They call the same `run_task()` and RAG code as the web app, so they use the winning models too.
It talks over **stdio** (no port): Claude Desktop starts the script itself when it opens.
To connect it, add the snippet from the README to Claude Desktop's config. It needs Ollama running,
but not the FastAPI backend or the frontend.

---

## 8. Tests (`tests/`)

20 tests, run with `.venv\Scripts\python -m pytest -q`. They need no models (model calls are faked):
- chunking: fixed overlap, sections/paragraphs, sentence splitting, similarity merge
- search: RRF ordering, reranker score normalisation
- competition: tie rule, routing.json update keeps other tasks
- prompts: correct message order and few-shot examples
- API: SSE format, sources sent first, 404 unknown task, 422 bad input, path-like `set_id` blocked,
  unsupported upload rejected without creating a folder

---

## 9. Problems we hit and how we solved them

These are the most useful lessons of the project.

| Problem | Cause | Fix |
| --- | --- | --- |
| Asking a question before the upload finished sent no document set | Race condition in the UI | "Write it" is disabled while uploading |
| A bad file still created an upload folder | Validation happened after saving | Check every file first, then save |
| phi3.5 crashed the whole contest ("token repeat limit") | Ollama stopped a looping model; the error was not caught | Save it as a failed answer and continue |
| Judging packages failed: "DLL load failed ... filename too long" | The project folder path is very long; Windows can't load some DLLs from such paths even with long paths enabled | Separate judging environment in a short folder |
| Installing judge packages broke Study Buddy | They added `datasets`/`pyarrow`/langsmith, which the embedding library and pytest then tried to load (same long-path error) | Removed judge-only packages from the app's environment |
| ragas wouldn't import | ragas 0.3 needs langchain 0.3; pip had installed langchain 1.x | Pinned versions in `competition/requirements.txt` |
| Web search in Study Buddy failed | Same long-path DLL problem | Study Buddy is documents-only by design |
| Contest winner for Study Buddy chosen by a 2-second tie-break | Tie rule ignores what matters most for RAG | Documented manual override |
| The link stopped working after a while | Dev servers were tied to a closed session | Run them in your own terminal |

---

## 10. Running it

Three things must run: **Ollama** (Start menu), the **backend** and the **frontend**.

```powershell
# terminal 1, in the project folder
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --port 8000
```
```powershell
# terminal 2, in the frontend folder
npm run dev
```
Open http://localhost:5173. Stop with Ctrl+C.

Contest commands (only to re-run the competition; needs `OPENAI_API_KEY` in `.env`, costs a little):
```powershell
python -m competition.run_contest --skip-judge      # generate only (free)
python -m competition.run_contest --skip-generate   # judge + pick winners
python -m competition.run_rag_contest               # Study Buddy contest
mlflow ui                                           # browse all scores at http://localhost:5000
```

---

## 11. Glossary

| Term | Meaning |
| --- | --- |
| LLM | Large language model: predicts the next word; here 7–9 billion parameters |
| 4-bit quantization | Storing model weights with fewer bits so a 7B model fits in ~5 GB |
| Token | A piece of a word (~0.75 words); models read and write tokens |
| Context window (`num_ctx`) | How many tokens the model can see at once (4096; 8192 for Study Buddy) |
| System prompt | Hidden instructions that set the model's role and rules |
| Few-shot | Showing the model example request/answer pairs before the real request |
| Temperature | Randomness of the output |
| Streaming / SSE | Sending the answer piece by piece as it is generated |
| Embedding | A list of numbers that represents the meaning of a text |
| Cosine similarity | How close two embeddings point; 1 = same meaning |
| FAISS | Library for fast nearest-vector search |
| BM25 | Classic keyword ranking (like a search engine) |
| Hybrid search | Vector + keyword search combined |
| RRF | Reciprocal Rank Fusion: merges ranked lists by position |
| Cross-encoder / reranker | Model that reads question + chunk together to score relevance |
| RAG | Retrieve relevant text, then generate an answer from it |
| Golden dataset | Fixed test set with expected answers, used to compare systems fairly |
| Rubric | The checklist the judge grades against |
| LLM-as-judge | Using a strong model to grade another model's output |
| G-Eval | LLM-as-judge method with explicit evaluation steps and a 0–1 score |
| Ragas | Library of RAG metrics (faithfulness, relevancy, precision, recall) |
| Faithfulness | Share of the answer's claims supported by the sources |
| MLflow | Tool that logs experiments (parameters + metrics) |
| MCP | Model Context Protocol: standard for giving AI apps tools |
| Pydantic | Python library that validates data against a class |

---

## 12. Ideas to go further

- Make the golden set for Study Buddy harder (long, messy PDFs) so retrieval setups actually differ.
- Re-run phi3.5 cleanly for a fair table.
- Change the tie rule to prefer models that pass 4.0, or weight faithfulness more for RAG.
- Add a "compare models" view in the UI that runs two models side by side.
- Deploy: the backend + Ollama on one machine with a GPU, the frontend built with `npm run build`.
