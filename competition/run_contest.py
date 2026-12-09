"""Model competition for the five creative tasks.

    python -m competition.run_contest                       # everything
    python -m competition.run_contest --tasks joke song     # only some tasks
    python -m competition.run_contest --skip-generate       # re-judge saved outputs

Step 1 runs every candidate model on every golden prompt and saves the answers.
Step 2 sends each answer to GPT-5 (DeepEval G-Eval) with the task's rubric.
Step 3 picks the winner per task and writes it to routing.json.
"""
import argparse
import asyncio
import json
import os
import time
from pathlib import Path

from backend.config import ROUTING_PATH
from backend.schemas import INPUT_MODELS
from backend.tasks import PROMPTS, run_task
from competition.rubrics import RUBRICS
from competition.scoring import PASS_MARK, pick_winner, summarize, update_routing

CANDIDATES = ["qwen2.5:7b", "llama3.1:8b", "mistral:7b", "gemma2:9b", "phi3.5"]
CREATIVE_TASKS = ["joke", "song", "story", "email", "news"]

HERE = Path(__file__).parent
GOLDEN_DIR = HERE / "golden_sets"
OUTPUT_DIR = HERE / "outputs"
JUDGE_MODEL = os.getenv("JUDGE_MODEL", "gpt-5")


def load_golden_set(task):
    with open(GOLDEN_DIR / f"{task}.json", encoding="utf-8") as f:
        return json.load(f)["items"]


def output_path(task, model):
    return OUTPUT_DIR / task / f"{model.replace(':', '_')}.json"


def load_records(task, model):
    path = output_path(task, model)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def save_records(task, model, records):
    path = output_path(task, model)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")


# ---------- step 1: generate ----------

async def generate_outputs(task, model):
    """Answer every golden prompt with one model. Skips prompts already answered, so a crash can resume."""
    records = load_records(task, model)
    done = {r["id"] for r in records}
    for item in load_golden_set(task):
        if item["id"] in done:
            continue
        inputs = INPUT_MODELS[task].model_validate(item["inputs"])
        start = time.perf_counter()
        try:
            answer = await run_task(task, inputs, model=model)
        except RuntimeError as error:
            # Ollama stopped the model (e.g. it looped); count it as a failed answer, not a crash
            answer = f"[no answer: {error}]"
        seconds = round(time.perf_counter() - start, 2)
        records.append({"id": item["id"], "level": item["level"], "output": answer, "seconds": seconds})
        save_records(task, model, records)
        print(f"  {task} {item['id']} {model}: {seconds}s")
    return records


# ---------- step 2: judge ----------

def make_judge(task):
    from deepeval.metrics import GEval
    from deepeval.test_case import LLMTestCaseParams

    return GEval(
        name=f"{task} quality",
        evaluation_steps=RUBRICS[task],
        evaluation_params=[
            LLMTestCaseParams.INPUT,
            LLMTestCaseParams.ACTUAL_OUTPUT,
            LLMTestCaseParams.EXPECTED_OUTPUT,
        ],
        model=JUDGE_MODEL,
        async_mode=False,
    )


def judge_outputs(task, model):
    from deepeval.test_case import LLMTestCase

    judge = make_judge(task)
    golden = {item["id"]: item for item in load_golden_set(task)}
    records = load_records(task, model)
    for record in records:
        if record.get("score") is not None:
            continue  # already judged, don't pay twice
        item = golden[record["id"]]
        inputs = INPUT_MODELS[task].model_validate(item["inputs"])
        test_case = LLMTestCase(
            input=PROMPTS[task].user_message(inputs),
            actual_output=record["output"],
            expected_output=item["expected"],
        )
        judge.measure(test_case)
        # G-Eval gives 0..1, the rubric talks in 1..5
        record["score"] = round(1 + 4 * judge.score, 2)
        record["reason"] = judge.reason
        save_records(task, model, records)
        print(f"  judged {record['id']} {model}: {record['score']}")
    return records


# ---------- step 3: pick winners ----------

def log_to_mlflow(task, model, summary):
    import mlflow

    mlflow.set_experiment("llm-studio-contest")
    with mlflow.start_run(run_name=f"{task}-{model}"):
        mlflow.log_params({"task": task, "model": model, "judge": JUDGE_MODEL})
        mlflow.log_metrics({"avg_score": summary["score"] or 0, "avg_seconds": summary["seconds"] or 0})
        mlflow.log_artifact(str(output_path(task, model)))


def finish_task(task, models):
    results = {}
    for model in models:
        records = load_records(task, model)
        if not records:
            continue
        results[model] = summarize(records)
        log_to_mlflow(task, model, results[model])

    winner = pick_winner(results)
    if winner is None:
        print(f"{task}: no scored results yet")
        return
    update_routing(ROUTING_PATH, task, winner, results)
    status = "PASS" if results[winner]["score"] >= PASS_MARK else "below pass mark"
    print(f"{task}: winner {winner} with {results[winner]['score']} ({status})")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks", nargs="+", default=CREATIVE_TASKS, choices=CREATIVE_TASKS)
    parser.add_argument("--models", nargs="+", default=CANDIDATES)
    parser.add_argument("--skip-generate", action="store_true")
    parser.add_argument("--skip-judge", action="store_true")
    args = parser.parse_args()

    if not args.skip_generate:
        # Models on the outside loop so Ollama loads each model once, not once per task.
        for model in args.models:
            print(f"== generating with {model}")
            for task in args.tasks:
                asyncio.run(generate_outputs(task, model))

    if args.skip_judge:
        print("generation done. Run again with --skip-generate to judge and pick winners.")
        return

    for task in args.tasks:
        for model in args.models:
            print(f"== judging {task} / {model}")
            judge_outputs(task, model)

    for task in args.tasks:
        finish_task(task, args.models)


if __name__ == "__main__":
    main()
