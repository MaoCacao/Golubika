
from copy import deepcopy
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse
from openai import OpenAI
from pydantic import BaseModel

from ai import ask_golubika
from sessions import SessionState, get_session, reset_session
from storage import get_recent_history

# Configuration

STATIC_DIR = Path(__file__).resolve().parent / "static"
SESSION_COOKIE = "golubika_session"

app = FastAPI(title="Golubika")
client = OpenAI()

WEB_PROFILE = {
    "name": "Guest",
    "interests": [],
    "preferences": {},
    "profile_settings": {
        "auto_remember_interests": False
    }
}


# API models

class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str

# Session management

def get_or_create_session(
    request: Request,
    response: Response
) -> tuple[str, SessionState]:
    cookie = request.cookies.get(SESSION_COOKIE)
    session_id, session = get_session(cookie)
    if cookie != session_id:
        response.set_cookie(
            key=SESSION_COOKIE,
            value=session_id,
            httponly=True,
            samesite="lax",
            secure=False,  # Local HTTP development only
            path="/"
        )

    return session_id, session


# Web page

@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")


# Chat API

@app.get("/api/chat/history")
def history(request: Request, response: Response):
    _, session = get_or_create_session(request, response)
    response.headers["Cache-Control"] = "no-store"
    return {"messages": session.history.copy()}


@app.post("/api/chat", response_model=ChatResponse)
def chat(
    request_body: ChatRequest,
    request: Request,
    response: Response
):
    if not request_body.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    session_id, session = get_or_create_session(request, response)
    with session.turn_lock:
        if get_session(session_id)[1] is not session:
            raise HTTPException(409, "Chat was reset.")

        conversation = get_recent_history(session.messages, turns=5)
        old_length = len(conversation)
        user_message = {"role": "user", "content": request_body.message.strip()}
        conversation.append(user_message)

        working_profile = deepcopy(WEB_PROFILE)
        working_profile["last_drawn_card"] = session.last_drawn_card
        reply = ask_golubika(client, conversation, working_profile, web_chat=True)

        if get_session(session_id)[1] is not session:
            raise HTTPException(409, "Chat was reset.")

        session.messages.extend(conversation[old_length:])
        session.last_drawn_card = working_profile["last_drawn_card"]
        session.history.extend([
            user_message,
            {"role": "assistant", "content": reply},
        ])
        return ChatResponse(reply=reply)


@app.post("/api/chat/reset")
def reset_chat(request: Request, response: Response):
    session_id, _ = get_or_create_session(request, response)
    reset_session(session_id)
    return {"status": "reset"}
