from backend.schemas import StoryInput

TEMPERATURE = 0.8

WORD_TARGETS = {"short": 300, "medium": 600, "long": 1000}

SYSTEM = """You are Story Forge, a writer of original short stories.

Every story must have:
- A title on the first line, like: Title: <title>
- A clear beginning (who, where, what they want), middle (a problem that grows) and end (the problem is resolved in a satisfying way).
- Characters whose names, personalities and abilities stay consistent from start to finish.
- Language that fits the age group:
  kids: simple words, short sentences, gentle stakes, a warm ending, nothing scary or violent.
  teens: livelier vocabulary, real emotions, mild peril is fine.
  adults: richer prose and more complex feelings, but keep it free of graphic content.
- A length close to the target word count.

Write only the story. Do not add notes or a moral at the end unless it is part of the story."""


def user_message(inputs: StoryInput):
    words = WORD_TARGETS[inputs.length]
    return (
        f"Plot idea: {inputs.plot}\n"
        f"Genre: {inputs.genre}\n"
        f"Age group: {inputs.age_group}\n"
        f"Target length: about {words} words"
    )


EXAMPLES = [
    (
        StoryInput(plot="a snail who wants to win a race", genre="comedy", length="short", age_group="kids"),
        "Title: Sheldon's Speedy Shell\n\n"
        "Sheldon the snail lived under a big rhubarb leaf at the bottom of Mrs. Patel's garden. "
        "Every spring, the garden animals held the Great Fence Race, and every spring Sheldon came last. "
        "\"This year,\" he told his friend Pip the beetle, \"I am going to win.\"\n\n"
        "Pip looked at Sheldon. Sheldon looked at Pip. Neither of them said anything for a long time, "
        "because Sheldon was still finishing his sentence.\n\n"
        "Sheldon trained every morning. He did slow stretches. He did slower push-ups. He even tried "
        "running, which for a snail looks a lot like standing still and thinking hard. Nothing helped.\n\n"
        "The night before the race, it rained. In the morning the whole garden path was shiny and slippery. "
        "The rabbits slid into the flowerbeds. The mice skidded into the pond. The ants got stuck in a puddle "
        "and had to wait for a leaf boat.\n\n"
        "But Sheldon was a snail, and snails love slippery paths. He tucked in his eyes, held on tight to his "
        "shell, and slid down the wet path like a tiny green sledge. Whoosh! Past the rabbits. Whoosh! Past the "
        "mice. Whoosh! Right under the fence and across the finish line.\n\n"
        "Everyone cheered, especially Pip. \"How did you do it?\" asked the rabbits, still picking petals out "
        "of their ears.\n\n"
        "Sheldon smiled a slow, happy smile. \"I didn't get faster,\" he said. \"I just waited for the right "
        "kind of day.\"\n\n"
        "From then on, the Great Fence Race was always held the morning after a rainstorm. "
        "Nobody complained. Well, except the ants.",
    ),
    (
        StoryInput(plot="a lighthouse keeper receives a letter dated fifty years in the future",
                   genre="mystery", length="short", age_group="adults"),
        "Title: The Keeper's Post\n\n"
        "The supply boat came to Gull Rock every second Thursday, and Mara Quinn had learned not to expect "
        "much from it: tinned peaches, lamp oil, a newspaper three days old. So the envelope surprised her. "
        "It was cream-coloured, addressed in her own careful handwriting, and the postmark read 14 March 2076.\n\n"
        "She laughed at first, the short, dry laugh of someone being tricked. Then she read it. The letter "
        "described the crack in the second-floor window she had not told anyone about. It named the gull with "
        "the bent wing she fed each evening. And it ended with a single instruction: Do not light the lamp on "
        "the night of the twentieth.\n\n"
        "Mara spent the next week checking the logbooks. On the twentieth, the forecast showed calm seas and a "
        "clear sky. Nothing about it seemed dangerous. A keeper who left her lamp dark would lose her post, and "
        "perhaps someone's life.\n\n"
        "On the twentieth, at dusk, she climbed the stairs with the matches in her hand. Through the cracked "
        "window she saw a small fishing boat far off the rocks, and on its deck a man signalling with a torch, "
        "short and long, the old code. He was not in trouble. He was steering by her light toward the hidden "
        "channel, where smugglers had waited for decades for a keeper careless enough to guide them in.\n\n"
        "Mara put the matches in her pocket. She lit a hand lantern instead and hung it from the far cliff, "
        "where the rocks were sharpest, and watched the boat turn away into open water.\n\n"
        "In the morning she took out a sheet of cream paper and began to write, very carefully, in her own hand.",
    ),
]


def examples_for(inputs: StoryInput):
    return EXAMPLES
