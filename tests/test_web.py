from concurrent.futures import ThreadPoolExecutor
from threading import Event
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

import tools
from sessions import sessions


@pytest.fixture
def browser(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-only")
    import web

    client = Mock()
    monkeypatch.setattr(web, "client", client)
    with TestClient(web.app) as browser:
        yield browser, client.responses.create
    sessions.clear()


def answer(text):
    item = Mock(type="message")
    item.model_dump.return_value = {
        "type": "message", "role": "assistant",
        "content": [{"type": "output_text", "text": text}],
    }
    return SimpleNamespace(output=[item], output_text=text)


def call_tool(name, arguments="{}"):
    item = Mock(type="function_call", arguments=arguments, call_id="abc")
    item.name = name
    item.model_dump.return_value = {
        "type": item.type, "arguments": arguments, "name": name, "call_id": "abc"
    }
    return SimpleNamespace(output=[item])


def send(client, text="hello"):
    return client.post("/api/chat", json={"message": text})


def history(client):
    return client.get("/api/chat/history").json()["messages"]


def test_card_survives_refresh_and_context_limit(browser, monkeypatch):
    client, create = browser
    draw = Mock(return_value=tools.CARDS[0])
    monkeypatch.setattr(tools, "draw_card", draw)
    create.side_effect = [call_tool("draw_card"), answer("Your reading")]
    assert send(client, "draw").status_code == 200
    assert client.get("/").status_code == 200
    assert history(client) == [
        {"role": "user", "content": "draw"},
        {"role": "assistant", "content": "Your reading"},
    ]
    create.side_effect = None
    create.return_value = answer("ok")
    for _ in range(6):
        assert send(client).status_code == 200
    send(client, "Which card?")
    assert "golden_seed" in create.call_args.kwargs["instructions"]
    assert "golden_seed" not in str(create.call_args.kwargs["input"])
    draw.assert_called_once()
    assert client.post("/api/chat/reset").status_code == 200
    assert history(client) == []
    send(client)
    assert '"last_drawn_card": null' in create.call_args.kwargs["instructions"]


def test_web_never_prompts_in_terminal(browser, monkeypatch):
    client, create = browser
    monkeypatch.setattr("builtins.input", lambda *_: pytest.fail("terminal prompt"))
    create.side_effect = [
        call_tool("remember_interest", '{"interest":"music"}'), answer("ok")
    ]
    assert send(client).status_code == 200
    assert all(t["name"] != "remember_interest" for t in create.call_args.kwargs["tools"])


def test_independent_browsers(browser):
    client, create = browser
    create.return_value = answer("ok")
    send(client)
    with TestClient(client.app) as other:
        assert history(other) == []
        other.post("/api/chat/reset")
        assert len(history(client)) == 2


def test_reset_during_request(browser):
    client, create = browser
    assert history(client) == []
    started, release = Event(), Event()

    def slow(**kwargs):
        started.set()
        assert release.wait(5)
        return answer("late")

    create.side_effect = slow
    with TestClient(client.app, cookies=dict(client.cookies)) as tab:
        with ThreadPoolExecutor() as pool:
            pending = pool.submit(send, client)
            try:
                assert started.wait(5)
                assert tab.post("/api/chat/reset").status_code == 200
            finally:
                release.set()
            assert pending.result().status_code == 409
    assert history(client) == []


def test_failed_reading_is_not_committed(browser):
    client, create = browser
    history(client)
    create.side_effect = [call_tool("draw_card"), RuntimeError("offline")]
    with pytest.raises(RuntimeError, match="offline"):
        send(client)
    assert history(client) == []
    assert next(iter(sessions.values())).last_drawn_card is None
