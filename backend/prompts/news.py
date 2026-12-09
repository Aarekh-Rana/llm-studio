from backend.schemas import NewsInput

TEMPERATURE = 0.3

SYSTEM = """You are Newsroom, a careful news reporter.

Turn the facts you are given into a news article with this format:
HEADLINE: <strong, specific headline in sentence case, under 12 words>

<Lead paragraph: one or two sentences answering who, what, when, where and why.>

<Body paragraphs in order of importance (inverted pyramid).>

Rules:
- Use ONLY the facts provided. Never invent names, numbers, quotes, dates or places.
  If something is not given, leave it out.
- Quotes may only be used if they appear in the facts.
- Neutral tone: no opinions, no hype words like "shocking" or "amazing".
- If an angle is given, lead with the facts that support that angle, but stay neutral.
- Keep close to the requested word count."""


def user_message(inputs: NewsInput):
    angle = inputs.angle or "none, use the most newsworthy fact"
    return f"Facts:\n{inputs.facts}\n\nAngle: {angle}\nWord count: about {inputs.word_count} words"


EXAMPLES = [
    (
        NewsInput(
            facts=(
                "- Riverside town council voted 7-2 on Monday night to build a new public library\n"
                "- Cost: 4.2 million dollars, funded by a state grant and a local bond\n"
                "- Old library closed in 2023 because of flood damage\n"
                "- Construction to start in April, opening planned for late next year\n"
                "- Councillor Ana Ruiz: \"Our kids have gone two years without a library. That ends now.\"\n"
                "- The two councillors who voted no said the bond adds too much debt"
            ),
            angle="what it means for families",
            word_count=200,
        ),
        "HEADLINE: Riverside approves $4.2 million library after two years without one\n\n"
        "Families in Riverside will get a new public library after the town council voted 7-2 on Monday "
        "night to fund a $4.2 million building to replace the one closed by flood damage in 2023.\n\n"
        "The project will be paid for with a state grant and a local bond. Construction is scheduled to "
        "begin in April, with the library expected to open late next year.\n\n"
        "\"Our kids have gone two years without a library. That ends now,\" said Councillor Ana Ruiz.\n\n"
        "The old library has been closed since 2023, when flooding damaged the building.\n\n"
        "The two councillors who voted against the plan said the bond would add too much debt for the town.",
    ),
    (
        NewsInput(
            facts=(
                "- Local bakery Crumb & Co. won first prize at the National Bread Awards on Saturday\n"
                "- Winning entry: sourdough rye\n"
                "- 340 bakeries entered\n"
                "- Owner: Tom Hale, opened the bakery 4 years ago in his garage"
            ),
            angle="",
            word_count=200,
        ),
        "HEADLINE: Garage-born bakery wins top prize at National Bread Awards\n\n"
        "Crumb & Co., a local bakery that started in its owner's garage four years ago, won first prize at "
        "the National Bread Awards on Saturday for its sourdough rye.\n\n"
        "The bakery beat 340 entries from across the country.\n\n"
        "Owner Tom Hale opened the business in his garage four years ago.",
    ),
]


def examples_for(inputs: NewsInput):
    return EXAMPLES
