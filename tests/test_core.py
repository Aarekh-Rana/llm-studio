import json

from backend.rag import chunk_text, reciprocal_rank_fusion, to_probability
from backend.schemas import INPUT_MODELS, JokeInput, SongInput, StudyInput
from backend.tasks import PROMPTS, build_messages
from competition.scoring import pick_winner, update_routing


def test_chunk_text_overlaps_and_covers_everything():
    words = [f"w{i}" for i in range(1000)]
    chunks = chunk_text(" ".join(words), chunk_size=100)  # 75 words per chunk
    assert all(len(c.split()) <= 75 for c in chunks)
    assert chunks[0].split()[-1] in chunks[1].split()  # overlap
    assert chunks[-1].split()[-1] == "w999"  # nothing lost at the end


def test_chunk_text_short_text_is_one_chunk():
    assert chunk_text("just a few words") == ["just a few words"]


def test_rrf_prefers_items_ranked_high_in_both_lists():
    merged = reciprocal_rank_fusion([[1, 2, 3], [2, 4, 1]])
    assert merged[0] in (1, 2)
    assert set(merged) == {1, 2, 3, 4}


def test_to_probability_handles_logits_and_probabilities():
    assert to_probability(0.7) == 0.7
    assert 0.99 < to_probability(8.0) < 1
    assert 0 < to_probability(-8.0) < 0.01


def test_pick_winner_uses_speed_to_break_close_scores():
    results = {
        "slow-but-best": {"score": 4.5, "seconds": 20},
        "fast-and-close": {"score": 4.35, "seconds": 5},
        "fast-but-bad": {"score": 3.0, "seconds": 1},
    }
    assert pick_winner(results) == "fast-and-close"


def test_pick_winner_clear_winner():
    assert pick_winner({"a": {"score": 4.6, "seconds": 30}, "b": {"score": 4.0, "seconds": 2}}) == "a"
    assert pick_winner({}) is None


def test_update_routing_keeps_other_tasks(tmp_path):
    path = tmp_path / "routing.json"
    update_routing(path, "joke", "qwen2.5:7b", {"qwen2.5:7b": {"score": 4.2}})
    update_routing(path, "song", "llama3.1:8b", {"llama3.1:8b": {"score": 4.4}})
    routing = json.loads(path.read_text())
    assert routing["models"] == {"joke": "qwen2.5:7b", "song": "llama3.1:8b"}


def test_build_messages_has_system_examples_and_request():
    messages = build_messages("joke", JokeInput(topic="owls", style="pun"))
    assert messages[0]["role"] == "system"
    assert messages[-1] == {"role": "user", "content": "Topic: owls\nStyle: pun"}
    roles = [m["role"] for m in messages[1:-1]]
    assert roles == ["user", "assistant"] * (len(roles) // 2)


def test_song_uses_example_for_the_same_mood():
    messages = build_messages("song", SongInput(topic="rain", mood="nostalgic", genre="folk"))
    assert "Mood: nostalgic" in messages[1]["content"]


def test_study_message_numbers_the_sources():
    sources = [{"title": "a.pdf, p.1", "text": "alpha"}, {"title": "b.md", "text": "beta"}]
    messages = build_messages("study", StudyInput(question="what?", mode="qa"), sources)
    assert "[1] (a.pdf, p.1)\nalpha" in messages[-1]["content"]
    assert "[2] (b.md)\nbeta" in messages[-1]["content"]


def test_every_example_is_valid_for_every_task():
    for task, prompt in PROMPTS.items():
        sample = {"joke": {"topic": "x"}, "song": {"topic": "x"}, "story": {"plot": "x"},
                  "email": {"purpose": "x", "recipient": "y"}, "news": {"facts": "x"},
                  "study": {"question": "x"}}[task]
        inputs = INPUT_MODELS[task].model_validate(sample)
        assert build_messages(task, inputs)[0]["content"] == prompt.SYSTEM


def test_split_sections_uses_headings_and_paragraphs():
    from backend.rag import split_sections
    text = "# Cells\n\nIntro para.\n\n## Membrane\nThe membrane is thin.\n\nIt lets water in."
    assert split_sections(text) == [("Cells", ["Intro para."]),
                                    ("Membrane", ["The membrane is thin.", "It lets water in."])]


def test_split_long_breaks_at_sentences_and_keeps_every_word():
    from backend.rag import split_long
    paragraph = " ".join(f"Sentence number {i} is here." for i in range(20))  # 100 words
    pieces = split_long(paragraph, max_words=30)
    assert all(len(p.split()) <= 30 for p in pieces)
    assert all(p.endswith(".") for p in pieces)
    assert " ".join(pieces).split() == paragraph.split()


def test_merge_by_topic_joins_similar_neighbours_only(monkeypatch):
    import numpy as np
    from backend import rag
    same, other = np.array([1.0, 0.0]), np.array([0.0, 1.0])
    monkeypatch.setattr(rag, "embed", lambda texts: np.array([same, same, other]))
    pieces = ["alpha " * 30, "beta " * 30, "gamma " * 30]
    chunks = rag.merge_by_topic([p.strip() for p in pieces], max_words=100)
    assert len(chunks) == 2 and chunks[0].startswith("alpha") and chunks[1].startswith("gamma")
