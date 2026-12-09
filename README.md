# LLM Studio

A free AI writing studio that runs entirely on a laptop. Pick one of six tasks (jokes, songs, stories,
emails, news articles or study notes) and get a result from a local open-source model through Ollama.

Each task is served by the model that **won a competition for that task**. Every candidate model
answered the same golden set, GPT-5 judged the answers against a task rubric, and the winner was
written to `competition/routing.json`. GPT-5 is only used offline for judging, so using the app costs nothing.

| Studio | Task | What you get |
| --- | --- | --- |
| Giggle Lab | Jokes | Clean puns, one-liners and story jokes on any topic |
| Melody Maker | Songs | Lyrics with verses, chorus and bridge for any mood and genre |
| Story Forge | Stories | Short stories with a clear beginning, middle and end |
| Inbox Pro | Email | Professional emails in a formal, friendly, firm or apology tone |
| Newsroom | News | Neutral news articles from your notes, with no invented facts |
| Study Buddy | Study notes | Notes, summaries and Q&A from your own documents (RAG), plus optional web search |

<!-- TODO: add a screenshot of each tab and a short demo GIF -->

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full design and diagram.

## Competition results

5 models × 20 golden prompts per task, judged by gpt-4o-mini (G-Eval for writing, Ragas for Study Buddy) on a laptop
with 16 GB RAM and an RTX 3050 (4 GB). Full numbers are in `competition/routing.json` and MLflow.

| Task | Model used | Score | Avg seconds | Runner-up |
| --- | --- | --- | --- | --- |
| Joke | llama3.1:8b | 3.97 / 5 | 14 | gemma2:9b 4.09 (slower) |
| Song | mistral:7b | 4.45 / 5 | 32 | gemma2:9b 4.59 (slower) |
| Story | qwen2.5:7b | 4.33 / 5 | 80 | gemma2:9b 4.39 (2× slower) |
| Email | qwen2.5:7b | 4.21 / 5 | 11 | llama3.1:8b 4.38 (slower) |
| News | llama3.1:8b | 3.84 / 5 | 20 | gemma2:9b 3.66 |
| Study | mistral:7b * | 0.950 Ragas avg (faithfulness 0.963) | 28 | llama3.1:8b 0.933 |

Winners follow the tie rule: any model within 0.2 of the best score counts as a tie, and the fastest one wins.

\* **Study Buddy is a manual override.** The contest picked llama3.1:8b because it was within the tie margin and 2 s
faster. We chose mistral because faithfulness (answering only from your documents) matters most for a study tool.
For retrieval, every setup with the reranker on scored 0.996, so the test documents were too easy to separate them.
We use smart chunks (structure → recursive → similarity merge) of 300 tokens with hybrid search and reranking:
the fastest of the tied setups, and hybrid search is safer on real PDFs. Turning the reranker on gave the clearest gain (+2–6 points).

phi3.5 crashed during generation, and its answers after the restart were garbled, so its writing scores
(about 1.1/5 on song, story, email and news) reflect a broken run, not the model.

## Run it locally

You need Python 3.11+, Node 20+ and [Ollama](https://ollama.com). It works on 16 GB of RAM. A GPU helps but isn't required.

**1. Install Ollama and pull the candidate models** (about 25 GB in total; check the tags on the Ollama library first)

```powershell
winget install Ollama.Ollama
ollama pull qwen2.5:7b
ollama pull llama3.1:8b
ollama pull mistral:7b
ollama pull phi3.5
ollama pull gemma2:9b   # optional, the slowest on 16 GB
```

**2. Backend**

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn backend.main:app --reload --port 8000
```

The first Study Buddy upload downloads the embedding model and reranker from Hugging Face (about 1.2 GB).

**3. Frontend**

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

## Run the competition

```powershell
pip install -r competition/requirements.txt
# put OPENAI_API_KEY in .env, and set a spending limit on the OpenAI account first
python -m competition.run_contest              # five creative tasks
python -m competition.run_rag_contest          # Study Buddy retrieval setup + model
mlflow ui                                      # compare runs at http://localhost:5000
```

- Golden sets live in `competition/golden_sets/` (20 prompts per task, easy to hard).
- Outputs are saved in `competition/outputs/` before judging, so you can re-judge with `--skip-generate` without regenerating.
- If two models score within 0.2 of each other, the faster one wins. A task passes at an average of 4.0 / 5.
- The RAG contest has two stages so it stays practical on a laptop: first 12 retrieval setups
  (chunk size 300/500/800 × vector or hybrid × with or without reranker) with one model, then every model on the best setup.

## Use it from an MCP client

Every task is also an MCP tool: `write_joke`, `write_song`, `write_story`, `write_email`, `write_news`, `make_study_notes`.

```powershell
fastmcp dev mcp_server.py      # test the tools in the MCP Inspector
```

Claude Desktop config (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "llm-studio": {
      "command": "C:/path/to/llm-studio/.venv/Scripts/python.exe",
      "args": ["C:/path/to/llm-studio/mcp_server.py"]
    }
  }
}
```

## Tests

```powershell
pytest
```

The tests cover chunking, rank fusion, winner picking, prompt building and the API (with Ollama faked), so they run without any model installed.

## Tech

- **Models:** Qwen 2.5 7B, Llama 3.1 8B, Mistral 7B, Gemma 2 9B and Phi-3.5 Mini, all 4-bit through Ollama
- **Backend:** FastAPI with server-sent events
- **RAG:** bge-small embeddings, FAISS + BM25 hybrid search with reciprocal rank fusion, bge-reranker-base cross-encoder, DuckDuckGo web search
- **Evaluation:** DeepEval G-Eval and Ragas with GPT-5 as judge, MLflow tracking
- **Frontend:** React, Vite, Tailwind CSS, Framer Motion
- **Agents:** FastMCP

## Project layout

```
backend/        FastAPI app, prompts, routing, RAG
competition/    golden sets, rubrics, contest scripts, routing.json
frontend/       React app
mcp_server.py   MCP tools
tests/          pytest
docs/           architecture
```
