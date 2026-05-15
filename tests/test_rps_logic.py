import pytest

from gaming_coach.rps_logic import counter_to_beat, parse_gesture


@pytest.mark.parametrize(
    "text,expected",
    [
        ("GESTURE=rock", "rock"),
        ("prefix GESTURE=PAPER suffix", "paper"),
        ("The hand shows scissors", "scissors"),
        ("GESTURE=unknown", "unknown"),
        ("", "unknown"),
    ],
)
def test_parse_gesture(text, expected):
    assert parse_gesture(text) == expected


def test_counter():
    assert counter_to_beat("rock") == "paper"
    assert counter_to_beat("paper") == "scissors"
    assert counter_to_beat("scissors") == "rock"
    assert counter_to_beat("unknown") == "unknown"
