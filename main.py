
from copy import deepcopy

from openai import OpenAI

from ai import ask_golubika
from storage import (
    load_memory,
    save_memory,
    load_profile,
    save_profile,
    get_recent_history,
)

from settings import set_auto_memory, get_memory_status

# Application entry point
def main():
    client = OpenAI()

    # Load full conversation history and user profile
    messages = load_memory()
    profile = load_profile()

    print("Golubika v0.5")
    print("Hello, dear human!")
    print("I am your personal oracle.")

    # Create a profile only for a new user
    if not profile:
        name = input("What's your name? ").strip()

        profile = {
            "name": name,
            "interests": [],
            "preferences": {},
            "profile_settings": {
                "auto_remember_interests": False
            },
        }

        save_profile(profile)
    else:
        # Add default settings to older profiles
        settings = profile.setdefault("profile_settings", {})

        if "auto_remember_interests" not in settings:
            settings["auto_remember_interests"] = False
            save_profile(profile)

        print(f"Coo! Welcome back, {profile['name']}!")

    print("What's your question, coo?")

    # Main conversation loop
    while True:
        message = input("You: ").strip()

        if message.lower() == "exit":
            print("Golubika: May the seeds be with you!")
            break

        if not message:
            continue

        # Application commands (no AI request) 
        if message in ("/memory on", "/memory off"):
            enabled = message == "/memory on"
            try:
                profile = set_auto_memory(profile, enabled)
                print(get_memory_status(profile))
            except OSError as error:
                print(f"Could not save memory setting: {error}")
            continue

        if message == "/memory off":
            print(set_auto_memory(profile, False))
            continue

        if message == "/memory status":
            print(get_memory_status(profile))
            continue

        # Get only the last 5 conversation turns
        conversation = get_recent_history(messages, turns=5)
        old_length = len(conversation)

        conversation.append({
            "role": "user",
            "content": message
        })

        try:
            # Work on an isolated copy of the profile
            working_profile = deepcopy(profile)

            # One AI request cycle per user message
            answer = ask_golubika(
                client,
                conversation,
                working_profile
            )

            # Prepare the completed conversation
            new_messages = conversation[old_length:]
            updated_messages = [*messages, *new_messages]

            # Persist the completed turn
            save_memory(updated_messages)
            save_profile(working_profile)

            # Update active state only after successful writes
            messages = updated_messages
            profile = working_profile

            print(f"Golubika: {answer}")

        except Exception as error:
            print(f"Encountered an error: {error}")


if __name__ == "__main__":
    main()
