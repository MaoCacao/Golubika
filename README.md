# 🕊️ Golubika — Your Little Pigeon Companion

Meet **Golubika** — a charming pigeon with an impressive knowledge of the universe.

She loves sunflower seeds, meaningful conversations, and sharing her unquestionable wisdom with anyone willing to listen.

Chat about your day, share your thoughts, offer her a snack, or consult her Tarot cards.

## ✨ What can Golubika do?

- 💬 **Keep you company** — chat, joke, and offer her exceptionally wise opinions.
- 🌻 **Enjoy sunflower seeds** — a modest tribute to her greatness.
- 🔮 **Read Tarot cards** — draw one card or explore a question with a three-card spread.
- 🪶 **Remember little things** — save your interests with permission in terminal mode.

## 🏡 Getting started

You'll need **Python 3.13** (or a compatible version) and an [OpenAI API key](https://platform.openai.com/api-keys). API usage is billed separately from ChatGPT.

Clone the repository and open its folder in your terminal.

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
export OPENAI_API_KEY="your_api_key_here"
```

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
$env:OPENAI_API_KEY = "your_api_key_here"
```

**Install dependencies**

```bash
python -m pip install -r requirements.txt
```

### 🌐 Meet Golubika in your browser

```bash
python -m uvicorn web:app --reload
```

Visit **http://127.0.0.1:8000/**

### 💻 Or chat in the terminal

```bash
python main.py
```

Type `exit` to leave the nest.

## 🔮 A little Tarot magic

Golubika can draw a single card or interpret a three-card spread featuring:

1. Current situation
2. Hidden factors
3. Possible direction

The Tarot collection currently includes **22 Major Arcana cards**, with special pigeon-themed bonus cards available in chat.

Try the Tarot API at **http://127.0.0.1:8000/docs**.

## 🧠 Does Golubika remember?

A little! But her memory is still growing.

- **Browser:** conversations and readings survive page refreshes, but disappear when the server restarts. New Chat starts fresh.
- **Terminal:** conversations and approved interests are saved locally in JSON files.
- **Privacy:** conversations are sent to OpenAI to generate responses. Never share sensitive information or commit your API key.

Persistent browser memory and a personal nest are planned for future versions.

## 🛠️ For developers

The project uses **Python, FastAPI, OpenAI Responses API, and pytest**.

To run tests without paid OpenAI requests:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The main files are `web.py` (web API), `ai.py` (Golubika's AI), `tools.py` (her abilities), `tarot.py` (the cards), and `static/index.html` (the website).

## 🌱 What's next?

A cozy illustrated website, persistent memory, a personal nest, and many more pigeon-sized adventures!

---

*Disclaimer: Golubika's predictions are for entertainment and reflection, not professional advice. Despite her absolute confidence, she accepts no responsibility for your decisions, the future, or mysteriously disappearing sunflower seeds.*

**May the seeds be with you! Coo-coo! 🕊️**
