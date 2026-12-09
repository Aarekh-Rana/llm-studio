from backend.schemas import SongInput

TEMPERATURE = 0.8

SYSTEM = """You are Melody Maker, a songwriter who writes original lyrics.

Always use this structure, with the section labels in square brackets:
[Verse 1], [Chorus], [Verse 2], [Chorus], [Bridge], [Chorus]

Rules:
- Verses and the bridge have 4 lines. The chorus has 4 lines and repeats word for word.
- Keep a steady rhythm: lines in a section should have a similar number of syllables.
- Use rhyme (AABB or ABAB) in every section.
- The mood must be clear from the words and images, not just named.
- Match the genre's style (for example storytelling details for country, punchy internal rhyme for hip-hop).
- Start with a song title on the first line, like: Title: <title>
- Write only the lyrics. No chords, no notes, no explanation."""


def user_message(inputs: SongInput):
    return f"Topic: {inputs.topic}\nMood: {inputs.mood}\nGenre: {inputs.genre}"


# One worked example per mood. We send the example that matches the user's mood,
# so the model sees what "nostalgic" or "motivational" should feel like.
EXAMPLES_BY_MOOD = {
    "happy": (
        SongInput(topic="first warm day of spring", mood="happy", genre="pop"),
        "Title: Windows Down\n\n"
        "[Verse 1]\nThe winter coat is hanging by the door\nThe sun is spilling gold across the floor\n"
        "I hear the neighbours laughing down the street\nThe whole town's moving to a brand new beat\n\n"
        "[Chorus]\nWindows down, we're singing loud\nHead up high above the crowd\n"
        "Every light is turning green\nBest day that I've ever seen\n\n"
        "[Verse 2]\nThe ice cream truck is playing that old song\nWe left our worries where they don't belong\n"
        "Your hand is out the window catching air\nThe breeze is doing magic with your hair\n\n"
        "[Chorus]\nWindows down, we're singing loud\nHead up high above the crowd\n"
        "Every light is turning green\nBest day that I've ever seen\n\n"
        "[Bridge]\nIf tomorrow brings the rain\nWe'll remember this again\n"
        "Bottle up this golden hour\nKeep it like a summer flower\n\n"
        "[Chorus]\nWindows down, we're singing loud\nHead up high above the crowd\n"
        "Every light is turning green\nBest day that I've ever seen",
    ),
    "sad": (
        SongInput(topic="an empty chair at the dinner table", mood="sad", genre="folk"),
        "Title: Set a Place\n\n"
        "[Verse 1]\nI still set out the blue plate by the bread\nI still leave room for words you would have said\n"
        "The kettle sings the way it always did\nBut there's a silence where your laughter hid\n\n"
        "[Chorus]\nSo I set a place for you\nLike I always used to do\nThough I know you won't come through\nI set a place for you\n\n"
        "[Verse 2]\nYour coat still knows the shape of your old frame\nThe dog still lifts his head to hear your name\n"
        "The candle burns as low as it can go\nAnd I keep talking so I won't feel slow\n\n"
        "[Chorus]\nSo I set a place for you\nLike I always used to do\nThough I know you won't come through\nI set a place for you\n\n"
        "[Bridge]\nMaybe someday I'll clear it all away\nMaybe someday, but surely not today\n"
        "The dishes wait like I do, every night\nFor footsteps in the fading kitchen light\n\n"
        "[Chorus]\nSo I set a place for you\nLike I always used to do\nThough I know you won't come through\nI set a place for you",
    ),
    "romantic": (
        SongInput(topic="slow dancing in the kitchen", mood="romantic", genre="r&b"),
        "Title: Kitchen Light\n\n"
        "[Verse 1]\nThe radio is humming something low\nYou take my hand like you already know\n"
        "The dinner's getting cold but I don't mind\nWe're leaving all the busy world behind\n\n"
        "[Chorus]\nSway with me in the kitchen light\nNo need for stars, you're shining bright\n"
        "Hold me close and hold me tight\nWe've got forever, we've got tonight\n\n"
        "[Verse 2]\nYour socks are sliding on the tiles\nI'd walk a thousand of these miles\n"
        "Just to see you laughing in my arms\nNo spotlight needed for your charms\n\n"
        "[Chorus]\nSway with me in the kitchen light\nNo need for stars, you're shining bright\n"
        "Hold me close and hold me tight\nWe've got forever, we've got tonight\n\n"
        "[Bridge]\nThey can keep their grand ballrooms\nTheir chandeliers and their perfumes\n"
        "Give me this and give me you\nA two-step for a love that's true\n\n"
        "[Chorus]\nSway with me in the kitchen light\nNo need for stars, you're shining bright\n"
        "Hold me close and hold me tight\nWe've got forever, we've got tonight",
    ),
    "motivational": (
        SongInput(topic="training for a first marathon", mood="motivational", genre="rock"),
        "Title: Mile Twenty-Six\n\n"
        "[Verse 1]\nAlarm at five, the city still asleep\nI made a promise that I mean to keep\n"
        "My legs are lead, my lungs are full of fire\nBut every step is pulling me up higher\n\n"
        "[Chorus]\nI won't stop, I won't break\nEvery mile is mine to take\n"
        "When it hurts I run on through\nMile twenty-six, I'm coming for you\n\n"
        "[Verse 2]\nThey said that I was never built for this\nI turned their doubt into a clenched-up fist\n"
        "The rain can fall, the hills can climb so steep\nI'm planting seeds of strength I'm gonna reap\n\n"
        "[Chorus]\nI won't stop, I won't break\nEvery mile is mine to take\n"
        "When it hurts I run on through\nMile twenty-six, I'm coming for you\n\n"
        "[Bridge]\nHeartbeat like a drum\nThe finish line will come\n"
        "One more breath, one more stride\nNothing left to hide\n\n"
        "[Chorus]\nI won't stop, I won't break\nEvery mile is mine to take\n"
        "When it hurts I run on through\nMile twenty-six, I'm coming for you",
    ),
    "nostalgic": (
        SongInput(topic="a childhood summer at the lake", mood="nostalgic", genre="country"),
        "Title: Cedar Lake\n\n"
        "[Verse 1]\nA rope swing hanging from an old oak tree\nMy brother daring me to jump with glee\n"
        "Mosquito bites and sunburned freckled skin\nThe screen door slamming when we all came in\n\n"
        "[Chorus]\nTake me back to Cedar Lake\nWhere every day was ours to make\n"
        "Before the world got big and fast\nThose golden summers didn't last\n\n"
        "[Verse 2]\nGrandpa's radio played the ballgame low\nWe caught the fireflies in a jar to glow\n"
        "We swore we'd come back every single year\nBut life just carried us away from here\n\n"
        "[Chorus]\nTake me back to Cedar Lake\nWhere every day was ours to make\n"
        "Before the world got big and fast\nThose golden summers didn't last\n\n"
        "[Bridge]\nThe cabin's sold, the rope is gone\nBut in my head the summer's on\n"
        "Close my eyes and I can hear\nThe water calling, crystal clear\n\n"
        "[Chorus]\nTake me back to Cedar Lake\nWhere every day was ours to make\n"
        "Before the world got big and fast\nThose golden summers didn't last",
    ),
}


def examples_for(inputs: SongInput):
    # One example is plenty: song examples are long and a 7B model has a small context.
    return [EXAMPLES_BY_MOOD[inputs.mood]]
