from sessions import get_session, reset_session, sessions


def test_unknown_cookie_is_replaced_and_sessions_are_isolated():
    key, first = get_session("unknown")
    other_key, second = get_session(None)
    try:
        assert key != "unknown" and key != other_key
        assert get_session(key)[1] is first
        first.messages.append({"role": "user"})
        assert second.messages == []
    finally:
        sessions.pop(key)
        sessions.pop(other_key)


def test_reset_detaches_pending_turn():
    key, old = get_session(None)
    try:
        reset_session(key)
        old.history.append({"role": "assistant", "content": "late"})
        old.last_drawn_card = {"name": "The Fool"}
        current = get_session(key)[1]
        assert current is not old
        assert current.history == []
        assert current.last_drawn_card is None
    finally:
        sessions.pop(key)
