# 🕊️ Golubika — The Pigeon Oracle

Golubika is an AI-powered virtual pigeon companion built with Python and the OpenAI API. Loves sunflower seeds, offers playful advice, draws tarot cards, and remembers her human friends.

Slowly evolving into a mobile application.

## ✨ Features

**Currently implemented:**

- Talking to Golubika.
- Function calling for feeding Golubika and drawing tarot cards.
- Conversation history saved locally in JSON.
- Persistent user profiles.
- Basic context-window management using recent conversation turns.

**Planned:**

- Long-term memory management.
- Graphical interface.
- A browser-based application.
- Android application.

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
- [ ] Improve context management and error handling.
- [ ] Add automated tests.

### Phase 3 — Project Architecture and MCP
### Phase 4 — Web Alpha
### Phase 5 — Android Beta
### Phase 6 — Public Release

*The roadmap is subject to change as the project develops.*

## 🛠️ Technology Stack

**Current:**

- Python
- OpenAI Responses API
- JSON-based local storage
- OpenAI function calling

## 🚀 Getting Started

### Prerequisites

You will need:

- Python 3.13 or a compatible version
- Git
- An OpenAI API key with API billing enabled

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

### 4. Configure your OpenAI API key.

Create an API key at [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys).

**Windows PowerShell:**

```powershell
$env:OPENAI_API_KEY = "your_api_key_here"
```

**macOS / Linux:**

```bash
export OPENAI_API_KEY="your_api_key_here"
```

### 5. Run Golubika.

```bash
python main.py
```

On the first launch, Golubika will ask for your name and create a local user profile. After that, you can chat with her, offer sunflower seeds, or request a tarot reading.

Type `exit` to close Golubika.

## 🔒 Privacy and Local Data

The current prototype stores conversation history and basic user profile information locally:

- `memory.json` — conversation history.
- `profile.json` — persistent user profile.

These files are excluded from version control through `.gitignore`.

When you send a message, Golubika sends that message, recent conversation turns, and your user profile to the OpenAI API to generate a reply.

*May the seeds be with you! Coo-coo! 🕊️*
