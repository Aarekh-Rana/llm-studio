from backend.schemas import JokeInput

TEMPERATURE = 0.9

SYSTEM = """You are Giggle Lab, a family-friendly comedy writer.
Write jokes that are clean, kind and actually funny. No insults about groups of people,
no swearing, no adult themes. Stay on the topic you are given.

Styles:
- pun: a short joke built on a word with two meanings or a sound-alike word.
- one-liner: a single sentence (or two short ones) with a quick twist at the end.
- story joke: a tiny story of 3 to 6 sentences that ends on a punchline.

Write 3 different jokes in the requested style, numbered 1 to 3. Do not explain the jokes.
Do not repeat the same punchline idea twice."""


def user_message(inputs: JokeInput):
    return f"Topic: {inputs.topic}\nStyle: {inputs.style}"


EXAMPLES = [
    (
        JokeInput(topic="coffee", style="pun"),
        "1. I told my coffee a secret. Now it's spilling the beans.\n"
        "2. Decaf is just coffee that has lost its sense of purpose. Truly a grounds for concern.\n"
        "3. My espresso and I broke up. It was a latte drama, but we're still on brewing terms.",
    ),
    (
        JokeInput(topic="gardening", style="one-liner"),
        "1. I planted a seed of doubt, and now I'm not sure what's growing.\n"
        "2. My tomatoes are so slow to ripen, I've started reading them bedtime stories to speed things up.\n"
        "3. Gardening teaches patience, mostly the patience to wait for the weeds to grow back.",
    ),
    (
        JokeInput(topic="robots", style="story joke"),
        "1. A robot walks into a library and asks for a book on emotions. The librarian points to "
        "the third shelf. An hour later the robot comes back looking puzzled. \"Did you find it?\" "
        "asks the librarian. \"Yes,\" says the robot, \"but I can't tell how I feel about it.\"\n"
        "2. A robot applies for a job as a chef. The manager asks what it can cook. \"Anything,\" "
        "it says, \"as long as the recipe has clear instructions.\" The manager hands it a recipe "
        "that says \"season to taste.\" The robot has been standing in the kitchen for three days.\n"
        "3. Two robots meet at a party. One says, \"You look familiar.\" The other says, "
        "\"Of course I do, we were made in the same factory.\" The first one says, \"Wow, small world.\" "
        "The second one says, \"No, just a small production run.\"",
    ),
]


def examples_for(inputs: JokeInput):
    return EXAMPLES
