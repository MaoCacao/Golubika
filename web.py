from copy import deepcopy
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse
from openai import OpenAI
from pydantic import BaseModel

from ai import ask_golubika, interpret_reading
from sessions import SessionState, get_session, reset_session
from storage import get_recent_history
from tarot import draw_one_card, draw_three_cards

STATIC_DIR = Path(__file__).resolve().parent / "static"
SESSION_COOKIE = "golubika_session"

app = FastAPI(title="Golubika")
client = OpenAI()

WEB_PROFILE = {
    "name": "Guest", "interests": [], "preferences": {},
    "profile_settings": {"auto_remember_interests": False},
}


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


class TarotRequest(BaseModel):
    kind: Literal["single", "three_card"]
    question: str = ""


def get_or_create_session(request: Request, response: Response) -> tuple[str, SessionState]:
    cookie = request.cookies.get(SESSION_COOKIE)
    session_id, session = get_session(cookie)
    if cookie != session_id:
        response.set_cookie(
            key=SESSION_COOKIE, value=session_id, httponly=True,
            samesite="lax", secure=False,  # Local HTTP development only
            path="/",
        )
    return session_id, session


@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/chat/history")
def history(request: Request, response: Response):
    _, session = get_or_create_session(request, response)
    response.headers["Cache-Control"] = "no-store"
    with session.turn_lock:
        return {"messages": deepcopy(session.history)}


@app.post("/api/chat", response_model=ChatResponse)
def chat(request_body: ChatRequest, request: Request, response: Response):
    if not request_body.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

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
        working_profile["last_reading"] = session.last_reading
        reply = ask_golubika(client, conversation, working_profile, web_chat=True)

        if get_session(session_id)[1] is not session:
            raise HTTPException(409, "Chat was reset.")

        session.messages.extend(conversation[old_length:])
        session.last_drawn_card = working_profile["last_drawn_card"]
        session.last_reading = working_profile["last_reading"]
        session.history.extend([user_message, {"role": "assistant", "content": reply}])
        return ChatResponse(reply=reply)


@app.post("/api/tarot/reading")
def tarot_reading(body: TarotRequest, request: Request, response: Response):
    question = body.question.strip()
    if len(question) > 500:
        raise HTTPException(400, "Question must contain at most 500 characters.")
    if body.kind == "three_card" and not question:
        raise HTTPException(400, "A three-card spread needs a question.")

    session_id, session = get_or_create_session(request, response)
    with session.turn_lock:
        if get_session(session_id)[1] is not session:
            raise HTTPException(409, "Chat was reset.")

        # All randomness occurs before calling the language model.
        reading = (
            draw_one_card(question)
            if body.kind == "single"
            else draw_three_cards(question)
        )
        interpretation = interpret_reading(client, reading)

        # An unsuccessful model request must not overwrite the previous reading.
        if get_session(session_id)[1] is not session:
            raise HTTPException(409, "Chat was reset.")
        saved = {**reading, "interpretation": interpretation}
        session.last_reading = saved
        session.readings.append(saved)
        session.last_drawn_card = reading["cards"][0]["card"] if body.kind == "single" else None
        return saved


@app.get("/api/tarot/latest")
def latest_tarot(request: Request, response: Response):
    _, session = get_or_create_session(request, response)
    response.headers["Cache-Control"] = "no-store"
    with session.turn_lock:
        return {"reading": deepcopy(session.last_reading)}


@app.get("/api/tarot/history")
def tarot_history(request: Request, response: Response):
    _, session = get_or_create_session(request, response)
    response.headers["Cache-Control"] = "no-store"
    with session.turn_lock:
        return {"readings": deepcopy(session.readings)}


@app.post("/api/chat/reset")
def reset_chat(request: Request, response: Response):
    session_id, _ = get_or_create_session(request, response)
    reset_session(session_id)
    return {"status": "reset"}
