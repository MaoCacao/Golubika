from tools import feed_golubika, CARDS, draw_card

def test_feeding_one_seed():
    result = feed_golubika(1)

    assert result == "Thank you! A little snack!"

def test_feeding_zero_seeds():
    result = feed_golubika(0)

    assert result == "Coo... Have you forgotten about me?"

def test_feeding_six_seeds():
    result = feed_golubika(6)

    assert result == "Delicious! I am a happy pigeon!"

def test_feeding_jackpot_seeds():
    result = feed_golubika(21)

    assert result == "BEHOLD! I AM THE QUEEN OF PIGEONS!"

def test_draw_card_returns_known_card():
    card = draw_card()

    assert card in CARDS
    assert "name" in card
    assert "meaning" in card