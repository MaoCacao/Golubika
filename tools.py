import json
import random

from tarot import MAJOR_ARCANA

# Available AI tools
TOOLS = [
    {
        "type": "function",
        "name": "feed_golubika",
        "description": "Feed Golubika with sunflower seeds when the user offers her seeds.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "seeds": {"type": "integer", "description": "Number of sunflower seeds offered."},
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
        "parameters": {"type": "object", "properties": {}, "required": [], "additionalProperties": False},
    },
    {
        "type": "function",
        "name": "remember_interest",
        "description": (
            "Save an ordinary, non-sensitive hobby or interest mentioned by the user. "
            "The application checks whether automatic memory is enabled before allowing the save."
        ),
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "interest": {"type": "string", "description": "The hobby or interest to remember."},
            },
            "required": ["interest"],
            "additionalProperties": False,
        },
    },
]

# Keep the original two pigeon-themed bonus cards available in chat.
# The dedicated /api/tarot/reading endpoint draws only from the 22 Major Arcana.
BONUS_CARDS = (
    {"id": "golden_seed", "name": "The Golden Seed", "meaning": "Opportunity and new beginnings"},
    {"id": "lost_feather", "name": "The Lost Feather", "meaning": "Change and letting go"},
)
CARDS = [*BONUS_CARDS, *MAJOR_ARCANA]


def draw_card() -> dict:
    return dict(random.choice(CARDS))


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
    if any(item.casefold() == interest.casefold() for item in interests):
        return f"Already remembered: {interest}"
    profile["interests"] = [*interests, interest]
    return f"Remembered: {interest}"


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
