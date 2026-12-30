"""Deterministic Tarot data and random draws, independent of the language model.

The 22 Major Arcana are the beta Tarot deck.  Reversed cards and additional
special cards can be introduced later without changing existing card IDs.
"""

import random
from typing import Any

# Stable identifiers are important for saved readings and future illustrations.
MAJOR_ARCANA: tuple[dict[str, str], ...] = (
    {"id": "the_fool", "name": "The Fool", "meaning": "New beginnings, curiosity, and a leap of faith"},
    {"id": "the_magician", "name": "The Magician", "meaning": "Initiative, skill, and making use of what you have"},
    {"id": "the_high_priestess", "name": "The High Priestess", "meaning": "Intuition, quiet knowledge, and mystery"},
    {"id": "the_empress", "name": "The Empress", "meaning": "Care, creativity, and abundance"},
    {"id": "the_emperor", "name": "The Emperor", "meaning": "Structure, responsibility, and stability"},
    {"id": "the_hierophant", "name": "The Hierophant", "meaning": "Tradition, mentorship, and shared values"},
    {"id": "the_lovers", "name": "The Lovers", "meaning": "Connection, alignment, and meaningful choices"},
    {"id": "the_chariot", "name": "The Chariot", "meaning": "Determination, direction, and self-control"},
    {"id": "strength", "name": "Strength", "meaning": "Courage, patience, and gentle resilience"},
    {"id": "the_hermit", "name": "The Hermit", "meaning": "Reflection, solitude, and inner guidance"},
    {"id": "wheel_of_fortune", "name": "Wheel of Fortune", "meaning": "Cycles, turning points, and change"},
    {"id": "justice", "name": "Justice", "meaning": "Fairness, accountability, and consequences"},
    {"id": "the_hanged_man", "name": "The Hanged Man", "meaning": "A new perspective, pausing, and letting go"},
    {"id": "death", "name": "Death", "meaning": "Endings, transition, and transformation"},
    {"id": "temperance", "name": "Temperance", "meaning": "Balance, patience, and integration"},
    {"id": "the_devil", "name": "The Devil", "meaning": "Attachment, limiting patterns, and temptation"},
    {"id": "the_tower", "name": "The Tower", "meaning": "Disruption, revelation, and clearing what is unstable"},
    {"id": "the_star", "name": "The Star", "meaning": "Hope, healing, and renewed trust"},
    {"id": "the_moon", "name": "The Moon", "meaning": "Uncertainty, imagination, and hidden feelings"},
    {"id": "the_sun", "name": "The Sun", "meaning": "Joy, clarity, and openness"},
    {"id": "judgement", "name": "Judgement", "meaning": "Reckoning, awakening, and a fresh perspective"},
    {"id": "the_world", "name": "The World", "meaning": "Completion, belonging, and integration"},
)

THREE_CARD_POSITIONS: tuple[tuple[str, str], ...] = (
    ("situation", "Current situation"),
    ("hidden_factors", "Hidden factors"),
    ("direction", "Possible direction"),
)


def draw_one_card(question: str = "", *, rng: random.Random | None = None) -> dict[str, Any]:
    """Draw one Major Arcana card; allow a seeded RNG in tests."""
    picked = (rng or random).choice(MAJOR_ARCANA)
    return {
        "kind": "single",
        "question": question.strip() or None,
        "cards": [{"position": "focus", "label": "Card for reflection", "card": dict(picked)}],
    }


def draw_three_cards(question: str, *, rng: random.Random | None = None) -> dict[str, Any]:
    """Draw three *different* cards on an explicit question."""
    question = question.strip()
    if not question:
        raise ValueError("A three-card spread needs a question.")

    picked = (rng or random).sample(MAJOR_ARCANA, k=3)
    return {
        "kind": "three_card",
        "question": question,
        "cards": [
            {"position": position, "label": label, "card": dict(card)}
            for (position, label), card in zip(THREE_CARD_POSITIONS, picked)
        ],
    }
