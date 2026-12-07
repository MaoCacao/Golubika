import json
import random

from storage import save_profile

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