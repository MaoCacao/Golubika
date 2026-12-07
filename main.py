import json
from openai import OpenAI

from ai import ask_golubika

from storage import (
    load_memory,
    save_memory,
    load_profile,
    save_profile,
    get_recent_history,
)

from tools import TOOLS, execute_tool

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
            "profile_settings": {"auto_remember_interests": False},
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

        # Get only the last 5 conversation turns
        conversation = get_recent_history(messages, turns=5)

        # Remember where the new turn starts
        old_length = len(conversation)

        conversation.append({"role": "user", "content": message})

        try:
            # Send recent history and profile to the AI
            answer = ask_golubika(client, conversation, profile)

            # Extract only the new conversation turn
            new_messages = conversation[old_length:]

            # Add new messages to the FULL history
            messages.extend(new_messages)

            # Save complete history
            save_memory(messages)

            print(f"Golubika: {answer}")

        except Exception as error:
            print(f"Encountered an error: {error}")


if __name__ == "__main__":
    main()
