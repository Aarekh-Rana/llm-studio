import json

import httpx

from backend.config import OLLAMA_URL

# Generation on a laptop can be slow, so only the connect step gets a short timeout.
TIMEOUT = httpx.Timeout(connect=5.0, read=300.0, write=30.0, pool=5.0)


async def stream_chat(model, messages, temperature=0.7, num_ctx=4096):
    """Yield the model's answer piece by piece from Ollama's /api/chat."""
    body = {
        "model": model,
        "messages": messages,
        "stream": True,
        "options": {"temperature": temperature, "num_ctx": num_ctx},
    }
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        async with client.stream("POST", f"{OLLAMA_URL}/api/chat", json=body) as response:
            if response.status_code != 200:
                error = (await response.aread()).decode(errors="ignore")
                raise RuntimeError(f"Ollama returned {response.status_code}: {error}")
            async for line in response.aiter_lines():
                if not line:
                    continue
                chunk = json.loads(line)
                if chunk.get("error"):
                    raise RuntimeError(chunk["error"])
                text = chunk.get("message", {}).get("content", "")
                if text:
                    yield text
                if chunk.get("done"):
                    break


async def chat(model, messages, temperature=0.7, num_ctx=4096):
    """Same as stream_chat but returns the whole answer as one string."""
    parts = []
    async for text in stream_chat(model, messages, temperature, num_ctx):
        parts.append(text)
    return "".join(parts)


async def list_local_models():
    """Return the model tags Ollama has pulled, or None if Ollama is not running."""
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            response = await client.get(f"{OLLAMA_URL}/api/tags")
            response.raise_for_status()
    except httpx.HTTPError:
        return None
    return [m["name"] for m in response.json().get("models", [])]
