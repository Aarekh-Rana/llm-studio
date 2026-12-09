# LLM Studio – Architecture

LLM Studio has two halves that never run at the same time:

1. **The app (online).** A React UI and a FastMCP server both call one FastAPI
   backend. The backend reads `competition/routing.json`, picks the winning
   local model for the task, and streams the answer from Ollama.
2. **The competition (offline).** Scripts run every candidate model on each
   task's golden set, score the answers with GPT-5 (DeepEval G-Eval for the
   creative tasks, Ragas for Study Buddy), log everything to MLflow and write
   the winners into `routing.json`.

The only link between the two halves is `routing.json`. GPT-5 is never called
while a user is using the app.

```mermaid
flowchart LR
    subgraph Online["Request path (free, local)"]
        UI["React UI<br/>(Vite · Tailwind · Framer Motion)"] -- "POST /api/generate/{task}<br/>SSE stream" --> API
        MCPC["MCP client<br/>(Claude Desktop, agents)"] --> MCP["FastMCP server<br/>mcp_server.py"]
        MCP -- "direct import" --> TASKS
        API["FastAPI<br/>backend/main.py"] --> TASKS["tasks.py<br/>prompts + few-shot"]
        TASKS --> ROUTER["router.py"]
        ROUTER -. reads .-> ROUTING[("routing.json")]
        TASKS --> OLLAMA["Ollama<br/>localhost:11434"]
        API -- "Study Buddy" --> RAG["rag.py"]
        RAG --> FAISS[("FAISS + BM25<br/>data/indexes/")]
        RAG --> RERANK["bge-reranker-base"]
        RAG -. optional .-> WEB["DuckDuckGo"]
    end

    subgraph Offline["Competition (run once, paid judge)"]
        GOLD[("golden_sets/*.json")] --> CONTEST["run_contest.py"]
        CONTEST -- "same prompts as app" --> TASKS
        CONTEST --> JUDGE["GPT-5 via DeepEval G-Eval"]
        RAGC["run_rag_contest.py"] --> RAGAS["GPT-5 via Ragas"]
        RAGC --> RAG
        CONTEST --> MLFLOW[("MLflow mlruns/")]
        RAGC --> MLFLOW
        CONTEST -- "writes winners" --> ROUTING
        RAGC -- "writes study setup" --> ROUTING
    end
```

## Components

| Part | File | Job |
| --- | --- | --- |
| Config | `backend/config.py` | Paths and the Ollama URL, read from `.env` |
| Ollama client | `backend/ollama_client.py` | Streams chat tokens from `/api/chat` |
| Prompts | `backend/prompts/<task>.py` | System prompt, 2–3 few-shot examples, user message builder |
| Inputs | `backend/schemas.py` | One Pydantic model per task, shared by API and MCP |
| Tasks | `backend/tasks.py` | Turns inputs into messages and runs them on the routed model |
| Router | `backend/router.py` | Reads `routing.json`, falls back to a default model |
| RAG | `backend/rag.py` | Load, chunk, embed, store, hybrid search, rerank, web search |
| API | `backend/main.py` | HTTP endpoints and server-sent events |
| MCP | `mcp_server.py` | One tool per task, same code path as the API |
| Contest | `competition/run_contest.py` | Generate → judge → pick winner for the five creative tasks |
| RAG contest | `competition/run_rag_contest.py` | Pick chunk size, search mode, reranker and model for Study Buddy |
| UI | `frontend/` | Home grid of six cards, themed task screens, streaming output |

## API

| Method | Path | Body | Returns |
| --- | --- | --- | --- |
| GET | `/api/health` | – | `{ollama: bool, models: [...]}` |
| GET | `/api/tasks` | – | Each task with its routed model and label |
| POST | `/api/generate/{task}` | Task inputs (see `schemas.py`) | SSE stream |
| POST | `/api/study/upload` | multipart `files` | `{set_id, files, chunks}` |
| POST | `/api/study/ask` | `{set_id, question, mode, use_web}` | SSE stream with a `sources` event first |

SSE events are JSON lines: `{"type": "token", "text": "..."}`,
`{"type": "sources", "sources": [...]}`, `{"type": "done", "model": "..."}`,
`{"type": "error", "message": "..."}`.

## routing.json

```json
{
  "models": {"joke": "qwen2.5:7b", "song": "llama3.1:8b", "...": "..."},
  "study_setup": {"chunk_size": 500, "search": "hybrid", "rerank": true},
  "results": {"joke": {"qwen2.5:7b": {"score": 4.3, "seconds": 6.1}}}
}
```

`models` decides routing. `study_setup` decides the retrieval pipeline.
`results` is only there so the README and UI can show the scoreboard.

## Study Buddy pipeline

1. Upload PDF / DOCX / TXT / MD → saved in `data/uploads/<set_id>/`.
2. Split into ~`chunk_size` token chunks (counted in words, 0.75 words per token) with 15% overlap.
3. Embed with `BAAI/bge-small-en-v1.5` (local, CPU is fine).
4. Store a FAISS inner-product index plus `chunks.json` in `data/indexes/<set_id>/`.
5. Search with FAISS and BM25, merged with reciprocal rank fusion (or vector only).
6. Rerank the top 15 with `BAAI/bge-reranker-base`, keep 5.
7. If the user turns on web search, or the best rerank score is weak, add DuckDuckGo results.
8. The routed Study Buddy model answers with numbered sources.

## Laptop notes (this machine: 16 GB RAM, RTX 3050 4 GB)

- 7–8B models at 4-bit are about 4.5–5 GB, so Ollama splits them between GPU and CPU. Expect roughly 5–15 tokens/s.
- Gemma 2 9B (~5.4 GB) fits in RAM but will be the slowest. Keep it as an optional candidate.
- Only one model should be loaded at a time. The contest runs model by model, not task by task, so Ollama does not keep swapping.
- The embedder and reranker run on CPU so they don't compete with Ollama for the 4 GB of VRAM.

## Fairness rules for the contest

- Every model gets the exact same system prompt, few-shot examples and temperature, built by the same `tasks.build_messages` the app uses.
- Outputs are saved to disk before judging, so the judge can be re-run without regenerating.
- Ties: if two models are within 0.2 points, the faster one wins.
- A task "passes" when its winner averages at least 4.0 / 5.
