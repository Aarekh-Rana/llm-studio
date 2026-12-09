import json

from fastapi.testclient import TestClient

from backend import main

client = TestClient(main.app)


async def fake_stream(task, inputs, model=None, sources=None):
    for word in ["Hello", " there"]:
        yield word


def read_events(response):
    return [json.loads(line[6:]) for line in response.text.splitlines() if line.startswith("data: ")]


def test_generate_streams_tokens_then_done(monkeypatch):
    monkeypatch.setattr(main, "stream_task", fake_stream)
    response = client.post("/api/generate/joke", json={"topic": "owls", "style": "pun"})
    assert response.status_code == 200
    events = read_events(response)
    assert [e["text"] for e in events if e["type"] == "token"] == ["Hello", " there"]
    assert events[-1]["type"] == "done"


def test_generate_rejects_bad_inputs():
    assert client.post("/api/generate/joke", json={"topic": "owls", "style": "limerick"}).status_code == 422
    assert client.post("/api/generate/poem", json={}).status_code == 404


def test_tasks_lists_all_six_with_a_model():
    tasks = client.get("/api/tasks").json()
    assert [t["id"] for t in tasks] == ["joke", "song", "story", "email", "news", "study"]
    assert all(t["model"] for t in tasks)


def test_study_rejects_path_like_set_id():
    response = client.post("/api/study/ask", json={"set_id": "../../etc", "question": "hi"})
    assert response.status_code == 422


def test_ask_sends_sources_first(monkeypatch):
    monkeypatch.setattr(main, "stream_task", fake_stream)
    monkeypatch.setattr(main.rag, "find_sources", lambda *args: [{"title": "web", "text": "t"}])
    response = client.post("/api/study/ask", json={"question": "what is a cell?"})
    events = read_events(response)
    assert events[0]["type"] == "sources"
    assert events[-1]["type"] == "done"


def test_upload_refuses_unsupported_files():
    response = client.post("/api/study/upload", files={"files": ("virus.exe", b"MZ", "application/octet-stream")})
    assert response.status_code == 400
