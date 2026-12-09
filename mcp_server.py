"""LLM Studio as MCP tools. Each tool uses the same prompts and routed model as the web app.

    python mcp_server.py                      # stdio, for Claude Desktop
    fastmcp dev mcp_server.py                 # opens the MCP Inspector
"""
import shutil
import uuid
from pathlib import Path
from typing import Literal

from fastapi.concurrency import run_in_threadpool
from fastmcp import FastMCP

from backend import rag
from backend.config import UPLOAD_DIR
from backend.schemas import EmailInput, JokeInput, NewsInput, SongInput, StoryInput, StudyInput
from backend.tasks import run_task

mcp = FastMCP("LLM Studio")


@mcp.tool
async def write_joke(topic: str, style: Literal["pun", "one-liner", "story joke"] = "one-liner") -> str:
    """Write three clean jokes about a topic in the chosen style."""
    return await run_task("joke", JokeInput(topic=topic, style=style))


@mcp.tool
async def write_song(
    topic: str,
    mood: Literal["happy", "sad", "romantic", "motivational", "nostalgic"] = "happy",
    genre: Literal["pop", "rock", "country", "hip-hop", "folk", "r&b"] = "pop",
) -> str:
    """Write original song lyrics with verses, chorus and bridge."""
    return await run_task("song", SongInput(topic=topic, mood=mood, genre=genre))


@mcp.tool
async def write_story(
    plot: str,
    genre: Literal["fantasy", "adventure", "mystery", "sci-fi", "comedy", "fairy tale"] = "fantasy",
    length: Literal["short", "medium", "long"] = "short",
    age_group: Literal["kids", "teens", "adults"] = "kids",
) -> str:
    """Write a short story with a clear beginning, middle and end."""
    return await run_task("story", StoryInput(plot=plot, genre=genre, length=length, age_group=age_group))


@mcp.tool
async def write_email(
    purpose: str,
    recipient: str,
    tone: Literal["formal", "friendly", "firm", "apology"] = "formal",
) -> str:
    """Write a professional email with subject line, greeting, body and sign-off."""
    return await run_task("email", EmailInput(purpose=purpose, recipient=recipient, tone=tone))


@mcp.tool
async def write_news(facts: str, angle: str = "", word_count: Literal[200, 400, 600] = 400) -> str:
    """Turn a list of facts into a neutral news article. Never adds facts that were not given."""
    return await run_task("news", NewsInput(facts=facts, angle=angle, word_count=word_count))


@mcp.tool
async def make_study_notes(
    question: str,
    file_paths: list[str] | None = None,
    mode: Literal["notes", "summary", "qa"] = "notes",
    use_web: bool = False,
) -> str:
    """Make study notes, a summary or a Q&A answer from local documents (PDF, DOCX, TXT, MD),
    optionally adding web search results. Sources are listed at the end."""
    set_id = None
    if file_paths:
        set_id = uuid.uuid4().hex[:12]
        folder = UPLOAD_DIR / set_id
        folder.mkdir(parents=True, exist_ok=True)
        for path in file_paths:
            path = Path(path)
            if path.suffix.lower() not in rag.SUPPORTED_FILES:
                return f"Unsupported file type: {path.name}"
            shutil.copy(path, folder / path.name)

    inputs = StudyInput(set_id=set_id, question=question, mode=mode, use_web=use_web)
    sources = await run_in_threadpool(rag.find_sources, question, set_id, use_web)
    answer = await run_task("study", inputs, sources=sources)

    source_lines = [f"[{i}] {s['title']}" + (f" - {s['url']}" if s.get("url") else "")
                    for i, s in enumerate(sources, start=1)]
    return answer + "\n\nSources:\n" + "\n".join(source_lines)


if __name__ == "__main__":
    mcp.run()
