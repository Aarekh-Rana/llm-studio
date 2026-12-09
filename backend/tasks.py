from backend import ollama_client
from backend.prompts import email, joke, news, song, story, study
from backend.router import model_for

PROMPTS = {
    "joke": joke,
    "song": song,
    "story": story,
    "email": email,
    "news": news,
    "study": study,
}

# Study Buddy sends several retrieved chunks, so it needs a bigger context window.
CONTEXT_SIZE = {"study": 8192}


def build_messages(task, inputs, sources=None):
    """System prompt + few-shot examples + the user's request, as Ollama chat messages.

    The app and the competition both call this, so every model is judged on
    exactly the prompt users will see.
    """
    prompt = PROMPTS[task]
    messages = [{"role": "system", "content": prompt.SYSTEM}]

    for example in prompt.examples_for(inputs):
        if task == "study":
            example_inputs, example_sources, answer = example
            question = prompt.user_message(example_inputs, example_sources)
        else:
            example_inputs, answer = example
            question = prompt.user_message(example_inputs)
        messages.append({"role": "user", "content": question})
        messages.append({"role": "assistant", "content": answer})

    if task == "study":
        messages.append({"role": "user", "content": prompt.user_message(inputs, sources)})
    else:
        messages.append({"role": "user", "content": prompt.user_message(inputs)})
    return messages


async def stream_task(task, inputs, model=None, sources=None):
    """Stream the answer for one task. `model` is only passed by the competition."""
    model = model or model_for(task)
    messages = build_messages(task, inputs, sources)
    temperature = PROMPTS[task].TEMPERATURE
    num_ctx = CONTEXT_SIZE.get(task, 4096)
    async for text in ollama_client.stream_chat(model, messages, temperature, num_ctx):
        yield text


async def run_task(task, inputs, model=None, sources=None):
    parts = []
    async for text in stream_task(task, inputs, model, sources):
        parts.append(text)
    return "".join(parts)
