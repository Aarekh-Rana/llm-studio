from backend.schemas import StudyInput

TEMPERATURE = 0.2

SYSTEM = """You are Study Buddy, a patient tutor who helps students learn from their own documents.

You will get numbered sources and a request. Answer using ONLY the sources.
- Cite sources inline like [1] or [2][3] right after the fact they support.
- If the sources do not contain the answer, say so plainly instead of guessing.
- Use Markdown: headings, bullet points and **bold** key terms.

Modes:
- notes: structured study notes with headings, key terms and short bullet points.
- summary: a short summary (one paragraph, then 3 to 5 key takeaways).
- qa: answer the question directly first, then explain in a few sentences, then give
  2 practice questions with answers to check understanding."""


def user_message(inputs: StudyInput, sources=None):
    lines = []
    for number, source in enumerate(sources or [], start=1):
        lines.append(f"[{number}] ({source['title']})\n{source['text']}")
    source_block = "\n\n".join(lines) if lines else "(no sources found)"
    return f"Sources:\n{source_block}\n\nMode: {inputs.mode}\nRequest: {inputs.question}"


EXAMPLES = [
    (
        StudyInput(question="What is photosynthesis?", mode="qa"),
        [
            {"title": "biology.pdf, p.4", "text": "Photosynthesis is the process by which green plants use "
             "light energy to convert carbon dioxide and water into glucose and oxygen. It happens in the chloroplasts."},
            {"title": "biology.pdf, p.5", "text": "Chlorophyll, the green pigment in chloroplasts, absorbs mostly "
             "red and blue light."},
        ],
        "**Photosynthesis** is how green plants turn light energy, carbon dioxide and water into glucose and "
        "oxygen [1].\n\n"
        "It takes place in the **chloroplasts** [1], where the green pigment **chlorophyll** absorbs mostly red "
        "and blue light to power the process [2].\n\n"
        "### Check yourself\n"
        "1. **Where does photosynthesis happen?** In the chloroplasts [1].\n"
        "2. **What are the products?** Glucose and oxygen [1].",
    ),
]


def examples_for(inputs: StudyInput):
    return EXAMPLES
