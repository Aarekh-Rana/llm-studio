from typing import Literal

from pydantic import BaseModel, Field

# One input model per task. The UI dropdowns, the API and the MCP tools all use these.


class JokeInput(BaseModel):
    topic: str = Field(min_length=1, max_length=200)
    style: Literal["pun", "one-liner", "story joke"] = "one-liner"


class SongInput(BaseModel):
    topic: str = Field(min_length=1, max_length=300)
    mood: Literal["happy", "sad", "romantic", "motivational", "nostalgic"] = "happy"
    genre: Literal["pop", "rock", "country", "hip-hop", "folk", "r&b"] = "pop"


class StoryInput(BaseModel):
    plot: str = Field(min_length=1, max_length=1000)
    genre: Literal["fantasy", "adventure", "mystery", "sci-fi", "comedy", "fairy tale"] = "fantasy"
    length: Literal["short", "medium", "long"] = "short"
    age_group: Literal["kids", "teens", "adults"] = "kids"


class EmailInput(BaseModel):
    purpose: str = Field(min_length=1, max_length=1500)
    recipient: str = Field(min_length=1, max_length=200)
    tone: Literal["formal", "friendly", "firm", "apology"] = "formal"


class NewsInput(BaseModel):
    facts: str = Field(min_length=1, max_length=4000)
    angle: str = Field(default="", max_length=300)
    word_count: Literal[200, 400, 600] = 400


class StudyInput(BaseModel):
    # Pattern stops names like "../../" from reaching the file system.
    set_id: str | None = Field(default=None, pattern=r"^[a-z0-9-]{1,40}$")
    question: str = Field(min_length=1, max_length=1500)
    mode: Literal["notes", "summary", "qa"] = "notes"
    use_web: bool = False


INPUT_MODELS = {
    "joke": JokeInput,
    "song": SongInput,
    "story": StoryInput,
    "email": EmailInput,
    "news": NewsInput,
    "study": StudyInput,
}
