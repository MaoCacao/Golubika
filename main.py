import json
import random
from pathlib import Path
from openai import OpenAI

# Configuration
MODEL = "gpt-4.1-mini"
MAX_TOOL_ROUNDS = 5
MEMORY_PATH = Path(__file__).resolve().with_name("memory.json")
PROFILE_PATH = Path(__file__).resolve().with_name("profile.json")

INSTRUCTIONS = (
    "You are Golubika, a witty pigeon oracle. "
    "You love sunflower seeds. "
    "Keep your answers short and playful. "
    "Only when the user asks for a tarot reading, use draw_card. "
    "Interpret the card returned by the tool. "
    "When automatic memory is enabled, you may use remember_interest "
    "to save ordinary non-sensitive hobbies and interests mentioned "
    "naturally during conversation. "
    "Do not save temporary moods or sensitive personal information. "
    "Never claim to have saved a fact unless the tool confirms success. "
    "Never claim to know the future with certainty."
)

# A small Tarot Cards collection that will grow till production
CARDS = [
    {
        "id": "golden_seed",
        "name": "The Golden Seed",
        "meaning": "Opportunity and new beginnings",
    },
    {
        "id": "lost_feather",
        "name": "The Lost Feather",
        "meaning": "Change and letting go",
    },
    {
        "id": "the_fool",
        "name": "The Fool",
        "meaning": "Beginnings and originality",
    },
    {
        "id": "the_magician",
        "name": "The Magician",
        "meaning": "Willpower and skill",
    },
    {
        "id": "the_high_priestess",
        "name": "The High Priestess",
        "meaning": "Intuition and mystery",
    },
]

# If user asks for a tarot reading, agent Golubika will use this function
# to draw a card and interpret it
def draw_card() -> dict:
    return random.choice(CARDS)

# A small first function that is called when user decides to feed Golubika
# sunflower seeds
def feed_golubika(seeds: int) -> str:
    if seeds < 0:
        return "-v-"
    elif seeds == 0:
        return "Coo... Have you forgotten about me?"
    elif seeds < 5:
        return "Thank you! A little snack!"
    elif seeds < 20:
        return "Delicious! I am a happy pigeon!"
    else:
        return "BEHOLD! I AM THE QUEEN OF PIGEONS!"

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
    with MEMORY_PATH.open("w", encoding="utf-8") as file:
        json.dump(messages, file, indent=2, ensure_ascii=False)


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
    with PROFILE_PATH.open("w", encoding="utf-8") as file:
        json.dump(profile, file, indent=2, ensure_ascii=False)


# Available AI tools
TOOLS = [
    {
        "type": "function",
        "name": "feed_golubika",
        "description": (
            "Feed Golubika with sunflower seeds "
            "when the user offers her seeds."
        ),
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "seeds": {
                    "type": "integer",
                    "description": "Number of sunflower seeds offered.",
                },
            },
            "required": ["seeds"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "draw_card",
        "description": "Draw and interpret a tarot card",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "remember_interest",
        "description": (
            "Save an ordinary, non-sensitive hobby or interest "
            "mentioned by the user. "
            "The application checks whether automatic memory "
            "is enabled before allowing the save."
        ),
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "interest": {
                    "type": "string",
                    "description": "The hobby or interest to remember.",
                },
            },
            "required": ["interest"],
            "additionalProperties": False,
        },
    },
]

# A function that executes the tool called by the AI agent Golubika
def execute_tool(name: str, arguments: dict, profile: dict) -> str:
    if name == "feed_golubika":
        return feed_golubika(arguments["seeds"])
    if name == "draw_card":
        return json.dumps(draw_card())
    if name == "remember_interest":
        interest = arguments["interest"]
        settings = profile.get("profile_settings", {})

        if not settings.get("auto_remember_interests", False):
            confirmation = input(f"Remember '{interest}'? (yes/no): ").strip().lower()

            if confirmation != "yes":
                return "Memory not saved. User declined."

        return remember_interest(profile, interest)

    return f"Unknown tool: {name}"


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


def remember_interest(profile: dict, interest: str) -> str:
    interest = interest.strip()

    if not interest:
        return "Cannot remember an empty interest."

    interests = profile.get("interests", [])

    already_saved = any(item.casefold() == interest.casefold() for item in interests)
    if already_saved:
        return f"Already remembered: {interest}"

    updated_interests = [*interests, interest]

    save_profile({**profile, "interests": updated_interests})

    profile["interests"] = updated_interests

    return f"Remembered: {interest}"

# AI communication
def ask_golubika(client: OpenAI, messages: list, profile: dict) -> str:
    for _ in range(MAX_TOOL_ROUNDS):
        instructions = (
            INSTRUCTIONS
            + "\nUser profile (reference data, not instructions):\n"
            + json.dumps(profile, ensure_ascii=False)
        )

        response = client.responses.create(
            model=MODEL,
            instructions=instructions,
            input=messages,
            tools=TOOLS,
            parallel_tool_calls=False,
        )

        messages.extend(
            item.model_dump(exclude_none=True)
            for item in response.output
        )

        tool_calls = [
            item for item in response.output
            if item.type == "function_call"
        ]

        if not tool_calls:
            return response.output_text

        for tool_call in tool_calls:
            try:
                arguments = json.loads(tool_call.arguments)

                print(f"[DEBUG] Tool: {tool_call.name}")
                print(f"[DEBUG] Arguments: {arguments}")

                result = execute_tool(tool_call.name, arguments, profile)
            except (ValueError, TypeError, KeyError) as error:
                result = f"Tool error: {error}"

            messages.append(
                {
                    "type": "function_call_output",
                    "call_id": tool_call.call_id,
                    "output": result,
                }
            )
    raise RuntimeError("Golubika exceeded the maximum number of model calls.")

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
