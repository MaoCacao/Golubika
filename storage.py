import json
from pathlib import Path
import os
import tempfile

DATA_DIR = Path(__file__).resolve().parent
MEMORY_PATH = DATA_DIR / "memory.json"
PROFILE_PATH = DATA_DIR / "profile.json"

# Loading conversation history
def load_memory() -> list:
    try:
        with MEMORY_PATH.open("r", encoding="utf-8") as file:
            messages = json.load(file)

            if not isinstance(messages, list):
                raise ValueError("Memory must contain a list")

            return messages
    except FileNotFoundError:
        return []

# Saving conversation history
def save_memory(messages: list) -> None:
    save_json_atomic(MEMORY_PATH, messages)

# Loading user profile
def load_profile() -> dict:
    try:
        with PROFILE_PATH.open("r", encoding="utf-8") as file:
            profile = json.load(file)

            if not isinstance(profile, dict):
                raise ValueError("Profile must be a dictionary")

            return profile
    except FileNotFoundError:
        return {}

# Saving user profile
def save_profile(profile: dict) -> None:
    save_json_atomic(PROFILE_PATH, profile)

# Find positions of user messages in the conversation history
def find_turn_starts(messages: list) -> list[int]:
    starts = []
    for index, item in enumerate(messages):
        if item.get("role") == "user":
            starts.append(index)

    return starts

# Return only recent conversation turns, up to the specified limit
def get_recent_history(messages: list, turns: int = 5) -> list:
    turn_starts = find_turn_starts(messages)
    if len(turn_starts) <= turns:
        return messages.copy()
    start_index = turn_starts[-turns]
    return messages[start_index:]

def save_json_atomic(path: Path, data) -> None:
    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False
        ) as file:
            temporary_path = Path(file.name)

            json.dump(
                data,
                file,
                indent=2,
                ensure_ascii=False
            )

            file.flush()
            os.fsync(file.fileno())

        os.replace(temporary_path, path)

    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
