# Golubika — Project Instructions

## Project
Golubika is a playful AI-powered pigeon oracle.
She chats with users, draws tarot cards, enjoys sunflower seeds,
and remembers user-approved interests.

The project is currently a Python learning prototype.
The next major goal is a working local browser chat.

## Architecture
- `main.py`: console application entry point.
- `config.py`: model configuration and system instructions.
- `ai.py`: LLM communication and tool-calling loop.
- `tools.py`: tarot, feeding, and interest memory.
- `storage.py`: current JSON-based persistence.
- `settings.py`: memory preferences.
- `database.py`: planned SQLite persistence (not yet implemented).
- `web.py`: FastAPI application with a homepage and health endpoint.
- `tests/`: pytest tests.

Inspect the repository before assuming a module is complete.

## Development Commands
Run these commands from the project root with the virtual environment activated.

- Run the console application with `python main.py`.
- Run the web application with `python -m uvicorn web:app --reload`.
- Run tests with `python -m pytest`.

## Learning Guidelines
- Explain non-obvious changes and why they are needed.
- Prefer readable, beginner-friendly Python.
- Avoid unnecessary abstractions and dependencies.
- Explain architectural decisions before major refactoring.

## Development Rules
- Prefer small, incremental changes.
- Preserve existing behavior unless a change is requested.
- Keep UI, LLM logic, tools, and persistence separate.
- Never commit API keys, profiles, chat history, or databases.
- Do not silently enable automatic memory.
- Validate and authorize state-changing operations in Python.
- Never expose the OpenAI API key in browser code.
- Do not make live API calls in unit tests.
- Run relevant pytest tests after changes.
- Report test failures and unverified assumptions honestly.
- Do not commit or push without explicit permission.
