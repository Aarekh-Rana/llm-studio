import json
import uuid
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import ValidationError

from backend import rag
from backend.config import UPLOAD_DIR
from backend.ollama_client import list_local_models
from backend.router import model_for, model_label, study_setup
from backend.schemas import INPUT_MODELS, StudyInput
from backend.tasks import PROMPTS, stream_task

app = FastAPI(title="LLM Studio")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_UPLOAD_MB = 25


def sse(event):
    return f"data: {json.dumps(event)}\n\n"


async def stream_events(task, inputs, sources=None):
    model = model_for(task)
    if sources is not None:
        yield sse({"type": "sources", "sources": sources})
    try:
        async for text in stream_task(task, inputs, model, sources):
            yield sse({"type": "token", "text": text})
        yield sse({"type": "done", "model": model})
    except httpx.ConnectError:
        yield sse({"type": "error", "message": "Can't reach Ollama. Is it running? Try `ollama serve`."})
    except Exception as error:
        yield sse({"type": "error", "message": str(error)})


def event_stream(generator):
    return StreamingResponse(generator, media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.get("/api/health")
async def health():
    models = await list_local_models()
    return {"ollama": models is not None, "models": models or []}


@app.get("/api/tasks")
def tasks():
    result = []
    for task in PROMPTS:
        model = model_for(task)
        result.append({"id": task, "model": model, "model_label": model_label(model)})
    return result


@app.post("/api/generate/{task}")
async def generate(task: str, body: dict):
    if task not in INPUT_MODELS or task == "study":
        raise HTTPException(404, f"Unknown task '{task}'")
    try:
        inputs = INPUT_MODELS[task].model_validate(body)
    except ValidationError as error:
        raise RequestValidationError(error.errors())
    return event_stream(stream_events(task, inputs))


@app.post("/api/study/upload")
async def upload(files: list[UploadFile]):
    # Check everything first so a bad file doesn't leave a half-saved set behind.
    contents = {}
    for file in files:
        name = Path(file.filename or "file.txt").name  # drop any folder parts from the name
        if Path(name).suffix.lower() not in rag.SUPPORTED_FILES:
            raise HTTPException(400, f"{name}: only PDF, DOCX, TXT and MD files are supported")
        data = await file.read()
        if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
            raise HTTPException(400, f"{name} is larger than {MAX_UPLOAD_MB} MB")
        contents[name] = data

    set_id = uuid.uuid4().hex[:12]
    folder = UPLOAD_DIR / set_id
    folder.mkdir(parents=True, exist_ok=True)
    for name, data in contents.items():
        (folder / name).write_bytes(data)
    saved = list(contents)

    try:
        index = await run_in_threadpool(rag.get_index, set_id, study_setup())
    except ValueError as error:
        raise HTTPException(400, str(error))
    return {"set_id": set_id, "files": saved, "chunks": len(index["chunks"])}


@app.post("/api/study/ask")
async def ask(inputs: StudyInput):
    if inputs.set_id and not (UPLOAD_DIR / inputs.set_id).is_dir():
        raise HTTPException(404, "That document set doesn't exist. Upload the files again.")
    sources = await run_in_threadpool(rag.find_sources, inputs.question, inputs.set_id, inputs.use_web)
    return event_stream(stream_events("study", inputs, sources))
