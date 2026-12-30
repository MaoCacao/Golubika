from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from sessions import sessions


@pytest.fixture
def browser(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-only")
    import web

    client = Mock()
    monkeypatch.setattr(web, "client", client)
    client.responses.create.return_value = SimpleNamespace(output_text="A thoughtful pigeon reading.")
    with TestClient(web.app) as browser:
        yield browser, client.responses.create
    sessions.clear()


def test_three_cards_only_interpreted_by_model(browser):
    client, create = browser
    response = client.post("/api/tarot/reading", json={"kind": "three_card", "question": "New job?"})
    assert response.status_code == 200
    reading = response.json()
    assert reading["kind"] == "three_card"
    assert reading["question"] == "New job?"
    assert len(reading["cards"]) == 3
    assert len({item["card"]["id"] for item in reading["cards"]}) == 3
    assert reading["interpretation"] == "A thoughtful pigeon reading."
    assert create.call_count == 1
    assert create.call_args.kwargs["store"] is False
    assert '"cards"' in create.call_args.kwargs["input"]
    assert "tools" not in create.call_args.kwargs
    assert client.get("/api/tarot/latest").json()["reading"] == reading
    assert client.get("/api/tarot/history").json()["readings"] == [reading]


def test_chat_can_access_last_spread(browser):
    client, create = browser
    reading = client.post(
        "/api/tarot/reading", json={"kind": "three_card", "question": "My project?"}
    ).json()
    message = SimpleNamespace(
        type="message", model_dump=lambda **_: {"type": "message", "role": "assistant", "content": []}
    )
    create.return_value = SimpleNamespace(output=[message], output_text="Let's discuss it!")
    response = client.post("/api/chat", json={"message": "Why the second card?"})
    assert response.status_code == 200
    instructions = create.call_args.kwargs["instructions"]
    assert reading["cards"][1]["card"]["id"] in instructions
    assert "hidden_factors" in instructions


def test_invalid_three_card_does_not_call_ai(browser):
    client, create = browser
    assert client.post("/api/tarot/reading", json={"kind": "three_card", "question": " "}).status_code == 400
    assert create.call_count == 0


def test_failed_interpretation_does_not_save_reading(browser):
    client, create = browser
    create.side_effect = RuntimeError("upstream failed")
    with pytest.raises(RuntimeError, match="upstream failed"):
        client.post("/api/tarot/reading", json={"kind": "single"})
    assert client.get("/api/tarot/latest").json()["reading"] is None


def test_browsers_and_new_chat_keep_readings_separate(browser):
    client, create = browser
    assert client.post("/api/tarot/reading", json={"kind": "single"}).status_code == 200
    with TestClient(client.app) as other:
        assert other.get("/api/tarot/history").json()["readings"] == []
        assert other.post("/api/tarot/reading", json={"kind": "single"}).status_code == 200
        assert other.post("/api/chat/reset").status_code == 200
        assert other.get("/api/tarot/latest").json()["reading"] is None
        assert len(client.get("/api/tarot/history").json()["readings"]) == 1
