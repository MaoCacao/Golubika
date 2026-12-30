from dataclasses import dataclass, field
from threading import Lock
from uuid import uuid4


@dataclass
class SessionState:
    messages: list[dict] = field(default_factory=list)
    history: list[dict[str, str]] = field(default_factory=list)
    last_drawn_card: dict | None = None
    last_reading: dict | None = None
    readings: list[dict] = field(default_factory=list)
    turn_lock: Lock = field(default_factory=Lock, repr=False, compare=False)


sessions: dict[str, SessionState] = {}
_registry_lock = Lock()


def get_session(session_id: str | None) -> tuple[str, SessionState]:
    with _registry_lock:
        if session_id not in sessions:
            session_id = str(uuid4())
            sessions[session_id] = SessionState()
        return session_id, sessions[session_id]


def reset_session(session_id: str) -> None:
    # In-flight requests can only write to the detached conversation.
    with _registry_lock:
        sessions[session_id] = SessionState()
