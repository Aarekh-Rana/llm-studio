# What GPT-5 checks for each task. These become G-Eval evaluation steps.
# Study notes are not here: they are scored with Ragas in run_rag_contest.py.

RUBRICS = {
    "joke": [
        "Check that every joke is clean: no swearing, no adult content, no insults about groups of people.",
        "Check that every joke is clearly about the requested topic and in the requested style (pun, one-liner or story joke).",
        "Judge whether the jokes are actually funny: a real twist or wordplay, not just a statement of fact.",
        "Check that the three jokes use different ideas and punchlines, with no repetition.",
        "Use the expected output only as a description of what a good answer contains, not as text to match.",
    ],
    "song": [
        "Check the structure: a title, then [Verse 1], [Chorus], [Verse 2], [Chorus], [Bridge], [Chorus], with the chorus repeated word for word.",
        "Check rhythm: lines within a section have a similar length and could be sung to the same melody.",
        "Check rhyme: every section uses a consistent rhyme pattern.",
        "Check that the requested mood comes through in the words and images, and the style fits the requested genre.",
        "Use the expected output only as a description of what a good answer contains, not as text to match.",
    ],
    "story": [
        "Check that the story has a title and a clear beginning, middle and end that follows the plot idea.",
        "Check that character names, personalities and abilities stay consistent throughout.",
        "Judge whether the ending resolves the main problem in a satisfying way.",
        "Check that the language and content suit the age group and the genre.",
        "Check that the length is reasonably close to the target word count given in the input.",
        "Use the expected output only as a description of what a good answer contains, not as text to match.",
    ],
    "email": [
        "Check the format: a subject line, a greeting, a body and a sign-off.",
        "Check that the tone matches the requested tone (formal, friendly, firm or apology).",
        "Check that the purpose is clear within the first two sentences of the body.",
        "Check that it is polite and has no grammar or spelling errors.",
        "Penalise any invented specifics (dates, prices, names) that were not in the input; placeholders are fine.",
        "Use the expected output only as a description of what a good answer contains, not as text to match.",
    ],
    "news": [
        "Check that there is a strong, specific headline.",
        "Check that the lead paragraph contains the most important facts (who, what, when, where).",
        "Check that the tone is neutral, with no opinion or hype words.",
        "Most important: penalise heavily any fact, number, name or quote that is not in the input facts.",
        "Check that the length is reasonably close to the requested word count.",
        "Use the expected output only as a description of what a good answer contains, not as text to match.",
    ],
}
