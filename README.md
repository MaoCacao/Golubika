# 🕊️ Golubika — The Pigeon Oracle

Golubika is a playful AI pigeon oracle. Chat with her in your browser or terminal, offer her sunflower seeds, or ask her to draw a tarot card.

[Getting started](#getting-started) · [Browser chat](#browser-chat) · [Terminal chat](#terminal-chat) · [Running tests](#running-tests)

## How memory works

| Feature | Browser | Terminal |
| --- | --- | --- |
| Conversation history | Refreshing restores messages from the current server session. | `memory.json` keeps conversations between runs. |
| Tarot readings | Golubika keeps the last card in the session until a new draw or **New Chat**. | Golubika can refer to cards in recent messages. |
| Interests | Guest mode with interest saving disabled. | `profile.json` stores approved interests and memory preferences. |

Both modes send up to five previous conversation turns with each new message. The browser also sends the last drawn card as context, so you can ask about it after the reading leaves that window.

## 🗺️ Development Roadmap

The project is being developed incrementally, with each milestone introducing new AI engineering concepts and application capabilities.

### Phase 1 — The Pigeon Awakens

- [x] Set up the Python project and OpenAI SDK.
- [x] Build a console chatbot.
- [x] Implement multi-turn conversations.
- [x] Introduce function calling.
- [x] Add sunflower seed feeding.
- [x] Add tarot card drawing.

### Phase 2 — Memory and Intelligence

- [x] Persist conversation history in JSON.
- [x] Create a separate user profile.
- [x] Implement recent conversation context selection.
- [x] Add a tool for remembering user-approved interests.

### Phase 3 — Project Architecture

- [x] Separate the CLI, AI calls, configuration, storage, and tools into modules.
- [x] Add unit tests.

### Phase 4 — Web Alpha

- [x] Add a FastAPI chat endpoint.
- [x] Build a browser interface for chat.
- [x] Restore messages after a page refresh.
- [x] Remember the last tarot card in each browser session.
- [x] Reset the conversation and discard pending replies with **New Chat**.
- [x] Test session isolation, history, and resets.

### Phase 5 — Android Beta

*The roadmap may change as the project develops.*

## 🛠️ Technology Stack

**Current:**

- Python
- OpenAI Responses API
- JSON-based local storage
- OpenAI function calling
- FastAPI and Uvicorn for the web API
- pytest for unit tests

## Project Structure

| File | Role |
| --- | --- |
| `main.py` | Runs the command-line app and handles startup and the conversation loop. |
| `web.py` | Serves the browser app and the chat, history, and reset endpoints. |
| `sessions.py` | Creates and resets in-memory web sessions. |
| `static/index.html` | Renders the chat and handles message submission, history loading, and resets. |
| `ai.py` | Calls the OpenAI Responses API and handles tool results. |
| `config.py` | Defines the model, assistant instructions, and tool-round limit. |
| `settings.py` | Reads and updates the automatic memory setting. |
| `storage.py` | Loads and saves local JSON data and selects recent conversation turns. |
| `tools.py` | Defines and runs the feeding, tarot, and interest-saving tools. |
| `tests/` | Covers AI calls, tools, storage, settings, web endpoints, and sessions. |

## Getting started

### Prerequisites

You will need:

- Python 3.13 or a compatible version
- Git
- An OpenAI API key with API billing enabled for CLI chat and the web API

**Note:** OpenAI API usage is billed separately from ChatGPT subscriptions.

### 1. Clone the repository.

Open a terminal in the cloned project directory and run the remaining commands from there.

### 2. Create a virtual environment.

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell prevents script activation, you can run Python directly from `.venv\Scripts\python.exe`.

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies.

```bash
python -m pip install -r requirements.txt
```

### 4. Configure your OpenAI API key for CLI chat and the web API.

Create an API key at [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys).

**Windows PowerShell:**

```powershell
$env:OPENAI_API_KEY = "your_api_key_here"
```

**macOS / Linux:**

```bash
export OPENAI_API_KEY="your_api_key_here"
```

## Browser chat

With the virtual environment active and the API key set, start the development server.

```bash
python -m uvicorn web:app --reload
```

Open [Golubika](http://127.0.0.1:8000/) and try “Draw a tarot card for me.” Refresh the page, then ask “What did my card mean?”

**New Chat** clears the messages and last card for the current session. Tabs sharing the same session cookie share the conversation. Refresh another tab to see the latest messages.

Web sessions live in one server process. Restarting the server or triggering a code reload clears them. Run a single worker while using this in-memory store.

### Chat API

| Method | Path | Behavior |
| --- | --- | --- |
| `POST` | `/api/chat` | Accepts `{"message":"Hello!"}` and returns `{"reply":"…"}`. |
| `GET` | `/api/chat/history` | Returns `{"messages":[...]}` with each message’s `role` and `content`. Internal tool calls are omitted. |
| `POST` | `/api/chat/reset` | Clears the current conversation and returns `{"status":"reset"}`. |

For interactive requests, open [FastAPI Docs](http://127.0.0.1:8000/docs). Other API clients should retain the `golubika_session` cookie between requests. A blank message returns HTTP 400. If a reset interrupts a pending reply, the chat endpoint returns HTTP 409.

## Terminal chat

```bash
python main.py
```

On the first launch, Golubika will ask for your name and create a local user profile. After that, you can chat with her, offer sunflower seeds, or request a tarot reading.

| Command | What it does |
| --- | --- |
| `/memory status` | Shows whether automatic interest saving is on or off. |
| `/memory on` | Lets Golubika save new interests without asking for confirmation. |
| `/memory off` | Makes Golubika ask before saving a new interest. This is the default. |
| `exit` | Closes Golubika. |

## Running tests

Install the development dependencies in the active virtual environment. These include the runtime packages. The tests mock OpenAI calls and run without a real API key.

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -v
```

## Claude Code skills

Open the project root in Claude Code and enter one of these commands in the Claude Code chat. Both skills run only when you invoke them.

| Command | What it does |
| --- | --- |
| [`/golubika-review`](.claude/skills/golubika-review/SKILL.md) | Reviews staged, unstaged, and relevant untracked changes. Reports bugs, privacy risks, and missing tests by severity, with file locations and suggested fixes. |
| [`/golubika-test`](.claude/skills/golubika-test/SKILL.md) | Runs `python -m pytest -v`, summarizes results, and explains whether failures point to application bugs or outdated tests. |

Both skills leave code unchanged unless you explicitly request edits.

## 🔒 Privacy and Local Data

The terminal app stores two files in the project directory.

- `memory.json` — conversation history.
- `profile.json` — persistent user profile.

These files are excluded from version control through `.gitignore`.

When Golubika asks whether to remember an interest, type `yes` to approve it. New interests are written to `profile.json` after Golubika finishes generating a reply for that turn. The `/memory on` and `/memory off` commands save your preference immediately. Conversation history is saved separately, regardless of the automatic memory setting.

The browser app keeps its history separate from these files. The browser stores a session ID in an HTTP-only cookie. Clearing that cookie disconnects the browser from the session. Use **New Chat** before clearing cookies to reset the conversation on the server.

To generate replies, Golubika sends your message, recent conversation turns, profile context, and any relevant tool results to the OpenAI API. Web requests use a guest profile and include the last drawn card when available.

*May the seeds be with you! Coo-coo! 🕊️*
