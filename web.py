from fastapi import FastAPI
from pydantic import BaseModel

from openai import OpenAI
from ai import ask_golubika

app = FastAPI(title="Golubika")

client = OpenAI()

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str

@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    profile = {
        "name": "Guest",
        "interests": [],
        "preferences": {},
        "profile_settings": {
            "auto_remember_interests": False
        }
    }

    messages = [
        {
            "role": "user",
            "content": request.message
        }
    ]

    reply = ask_golubika(
        client,
        messages,
        profile
    )

    return ChatResponse(reply=reply)
