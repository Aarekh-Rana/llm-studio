import json

PASS_MARK = 4.0  # out of 5. TODO: tune after the first full run.
TIE_MARGIN = 0.2


def average(values):
    values = [v for v in values if v is not None]
    return round(sum(values) / len(values), 3) if values else None


def summarize(records):
    """Average judge score and response time for one model on one task."""
    return {
        "score": average([r.get("score") for r in records]),
        "seconds": average([r.get("seconds") for r in records]),
        "count": len(records),
    }


def pick_winner(results):
    """results = {model: {"score": 4.2, "seconds": 6.0}}.

    Highest average score wins. If another model is within TIE_MARGIN of the best,
    the fastest of those close models wins instead.
    """
    scored = {m: r for m, r in results.items() if r.get("score") is not None}
    if not scored:
        return None
    best_score = max(r["score"] for r in scored.values())
    close = [m for m, r in scored.items() if best_score - r["score"] <= TIE_MARGIN]
    return min(close, key=lambda m: scored[m].get("seconds") or float("inf"))


def update_routing(path, task, winner, results, extra=None):
    """Write the winner for one task into routing.json, keeping every other task as it was."""
    routing = {"models": {}, "study_setup": {}, "results": {}}
    if path.exists():
        routing.update(json.loads(path.read_text(encoding="utf-8")))
    routing["models"][task] = winner
    routing["results"][task] = results
    if extra:
        routing.update(extra)
    path.write_text(json.dumps(routing, indent=2) + "\n", encoding="utf-8")
