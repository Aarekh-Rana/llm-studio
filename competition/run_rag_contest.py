"""Study Buddy competition, scored with Ragas.

    python -m competition.run_rag_contest
    python -m competition.run_rag_contest --models qwen2.5:7b mistral:7b

Two stages, so retrieval and writing are judged separately:
  Stage 1 (retrieval): every setup (chunking x chunk size x search mode x reranker) only
          retrieves; Ragas checks the retrieved text with context precision and recall.
          No local model runs here, so all 24 setups take minutes, not hours.
  Stage 2 (answers): every candidate model answers using the best setup; Ragas scores
          faithfulness, answer relevancy, context precision and recall.
Answers and scores are cached in outputs/study/, so a re-run never pays twice.
"""
import argparse
import asyncio
import json
import os
import time
from itertools import product
from pathlib import Path

from backend import rag
from backend.config import ROUTING_PATH
from backend.schemas import StudyInput
from backend.tasks import run_task
from competition.run_contest import CANDIDATES, OUTPUT_DIR
from competition.scoring import average, pick_winner, update_routing

HERE = Path(__file__).parent
DOCS_DIR = HERE / "rag_docs"
STUDY_DIR = OUTPUT_DIR / "study"
SET_ID = "rag-contest"
JUDGE_MODEL = os.getenv("JUDGE_MODEL", "gpt-5")

CHUNKINGS = ["fixed", "smart"]
CHUNK_SIZES = [300, 500, 800]
SEARCH_MODES = ["vector", "hybrid"]
RERANK_OPTIONS = [False, True]


def load_study_golden_set():
    with open(HERE / "golden_sets" / "study.json", encoding="utf-8") as f:
        data = json.load(f)
    files = [DOCS_DIR / name for name in data["documents"]]
    return data["items"], files


def setup_name(setup):
    rerank = "rerank" if setup["rerank"] else "norerank"
    return f"{setup['chunking']}{setup['chunk_size']}-{setup['search']}-{rerank}"


def all_setups():
    return [
        {"chunking": chunking, "chunk_size": size, "search": search, "rerank": rerank}
        for chunking, size, search, rerank in product(CHUNKINGS, CHUNK_SIZES, SEARCH_MODES, RERANK_OPTIONS)
    ]


def retrieve_golden_set(setup, items, files):
    records = []
    for item in items:
        start = time.perf_counter()
        sources = rag.find_sources(item["question"], SET_ID, use_web=False, setup=setup,
                                   files=files, web_fallback=False)
        records.append({
            "id": item["id"],
            "mode": item["mode"],
            "user_input": item["question"],
            "retrieved_contexts": [s["text"] for s in sources],
            "retrieved_titles": [s["title"] for s in sources],
            "reference": item["reference"],
            "seconds": round(time.perf_counter() - start, 2),
        })
    return records


async def answer_golden_set(setup, model, items, files):
    """Retrieve + generate for every golden question. Cached on disk so re-runs are free."""
    path = STUDY_DIR / f"{setup_name(setup)}__{model.replace(':', '_')}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))

    records = retrieve_golden_set(setup, items, files)
    for record in records:
        start = time.perf_counter()
        inputs = StudyInput(question=record["user_input"], mode=record["mode"])
        sources = [{"title": title, "text": text}
                   for title, text in zip(record["retrieved_titles"], record["retrieved_contexts"])]
        try:
            record["response"] = await run_task("study", inputs, model=model, sources=sources)
        except RuntimeError as error:
            record["response"] = f"[no answer: {error}]"
        record["seconds"] = round(record["seconds"] + time.perf_counter() - start, 2)
        print(f"  {setup_name(setup)} {model} {record['id']}: {record['seconds']}s")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
    return records


def score_with_ragas(records, metrics):
    from langchain_openai import ChatOpenAI, OpenAIEmbeddings
    from ragas import EvaluationDataset, evaluate
    from ragas.embeddings import LangchainEmbeddingsWrapper
    from ragas.llms import LangchainLLMWrapper

    columns = ("user_input", "retrieved_contexts", "response", "reference")
    dataset = EvaluationDataset.from_list([{k: r[k] for k in columns if k in r} for r in records])
    result = evaluate(
        dataset,
        metrics=metrics,
        llm=LangchainLLMWrapper(ChatOpenAI(model=JUDGE_MODEL)),
        embeddings=LangchainEmbeddingsWrapper(OpenAIEmbeddings(model="text-embedding-3-small")),
        show_progress=False,
    )
    means = result.to_pandas().mean(numeric_only=True).round(3).to_dict()
    scores = {name: value for name, value in means.items() if value == value}  # drop NaN (metric failed)
    # One number to rank by: the plain average of the Ragas metrics.
    scores["score"] = round(sum(scores.values()) / len(scores), 3)
    return scores


def cached_score(name, compute):
    """Judging costs money, so every score is saved and reused."""
    path = STUDY_DIR / "scores.json"
    scores = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if name not in scores:
        scores[name] = compute()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(scores, indent=2), encoding="utf-8")
    return scores[name]


def log_to_mlflow(stage, setup, model, scores):
    import mlflow

    mlflow.set_experiment("llm-studio-rag-contest")
    with mlflow.start_run(run_name=f"{stage}-{setup_name(setup)}-{model or 'retrieval'}"):
        mlflow.log_params({"stage": stage, "model": model or "none", "judge": JUDGE_MODEL, **setup})
        mlflow.log_metrics(scores)


def run_stage_1(items, files):
    from ragas.metrics import LLMContextPrecisionWithReference, LLMContextRecall

    results = {}
    for setup in all_setups():
        name = setup_name(setup)

        def compute():
            records = retrieve_golden_set(setup, items, files)
            scores = score_with_ragas(records, [LLMContextPrecisionWithReference(), LLMContextRecall()])
            return {**scores, "seconds": average([r["seconds"] for r in records])}

        scores = cached_score(f"retrieval/{name}", compute)
        log_to_mlflow("retrieval", setup, None, scores)
        print(f"retrieval {name}: {scores}")
        results[name] = (setup, scores)
    return results


def run_stage_2(setup, models, items, files):
    from ragas.metrics import (Faithfulness, LLMContextPrecisionWithReference,
                               LLMContextRecall, ResponseRelevancy)

    results = {}
    for model in models:
        records = asyncio.run(answer_golden_set(setup, model, items, files))

        def compute():
            metrics = [Faithfulness(), ResponseRelevancy(), LLMContextPrecisionWithReference(), LLMContextRecall()]
            return {**score_with_ragas(records, metrics), "seconds": average([r["seconds"] for r in records])}

        scores = cached_score(f"answers/{setup_name(setup)}/{model}", compute)
        log_to_mlflow("answers", setup, model, scores)
        print(f"answers {model}: {scores}")
        results[model] = scores
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", nargs="+", default=CANDIDATES)
    args = parser.parse_args()

    items, files = load_study_golden_set()

    print("== stage 1: retrieval setups")
    setup_results = run_stage_1(items, files)
    best_setup, best_scores = max(setup_results.values(), key=lambda pair: pair[1]["score"])
    print(f"best setup: {setup_name(best_setup)} ({best_scores['score']})")

    print("== stage 2: models on the best setup")
    model_results = run_stage_2(best_setup, args.models, items, files)

    winner = pick_winner(model_results)
    update_routing(ROUTING_PATH, "study", winner, model_results, extra={"study_setup": best_setup})
    print(f"study: winner {winner} with setup {setup_name(best_setup)}")


if __name__ == "__main__":
    main()
