import random

import pytest

from tarot import MAJOR_ARCANA, draw_one_card, draw_three_cards
from tools import BONUS_CARDS, CARDS, draw_card


def test_22_major_arcana_have_stable_unique_ids():
    assert len(MAJOR_ARCANA) == 22
    assert len({card["id"] for card in MAJOR_ARCANA}) == 22
    assert all(card["name"] and card["meaning"] for card in MAJOR_ARCANA)


def test_one_card_is_in_major_arcana():
    reading = draw_one_card(rng=random.Random(3))
    assert reading["kind"] == "single"
    assert reading["cards"][0]["card"] in MAJOR_ARCANA
    assert reading["question"] is None


def test_three_card_positions_and_uniqueness():
    reading = draw_three_cards(" Should I take this opportunity? ", rng=random.Random(3))
    assert reading["question"] == "Should I take this opportunity?"
    assert [card["position"] for card in reading["cards"]] == [
        "situation", "hidden_factors", "direction"
    ]
    assert len({slot["card"]["id"] for slot in reading["cards"]}) == 3
    assert all(slot["card"] in MAJOR_ARCANA for slot in reading["cards"])


def test_seeded_draws_reproducible():
    assert draw_three_cards("Question", rng=random.Random(42)) == draw_three_cards(
        "Question", rng=random.Random(42)
    )


def test_three_card_requires_question():
    with pytest.raises(ValueError, match="needs a question"):
        draw_three_cards("   ")


def test_bonus_cards_stay_available_in_chat():
    assert {card["id"] for card in BONUS_CARDS} == {"golden_seed", "lost_feather"}
    assert draw_card() in CARDS
