import json

from backend.config import DEFAULT_MODEL, ROUTING_PATH

DEFAULT_STUDY_SETUP = {"chunking": "fixed", "chunk_size": 500, "search": "hybrid", "rerank": True}

# Friendly names for the "Powered by ..." badge on each card.
MODEL_LABELS = {
    "qwen2.5:7b": "Qwen 2.5 7B",
    "llama3.1:8b": "Llama 3.1 8B",
    "mistral:7b": "Mistral 7B",
    "gemma2:9b": "Gemma 2 9B",
    "phi3.5": "Phi-3.5 Mini",
}


def load_routing():
    # Read the file every time so a new contest result shows up without a restart.
    if not ROUTING_PATH.exists():
        return {"models": {}, "study_setup": DEFAULT_STUDY_SETUP, "results": {}}
    with open(ROUTING_PATH, encoding="utf-8") as f:
        return json.load(f)


def model_for(task):
    return load_routing().get("models", {}).get(task) or DEFAULT_MODEL


def study_setup():
    setup = dict(DEFAULT_STUDY_SETUP)
    setup.update(load_routing().get("study_setup", {}))
    return setup


def model_label(model):
    return MODEL_LABELS.get(model, model)
