"""Rock–paper–scissors: parse a strict model line and map to a winning counter."""

from __future__ import annotations

import re

_BEATS = {"rock": "paper", "paper": "scissors", "scissors": "rock"}


def parse_gesture(text: str) -> str:
    """Return rock | paper | scissors | unknown."""
    if not text:
        return "unknown"
    m = re.search(r"GESTURE\s*=\s*(rock|paper|scissors|unknown)\b", text, re.I)
    if m:
        return m.group(1).lower()
    low = text.lower()
    for g in ("rock", "paper", "scissors"):
        if re.search(rf"\b{g}\b", low):
            return g
    return "unknown"


def counter_to_beat(opponent: str) -> str:
    """If opponent shows ``opponent`` gesture, what wins against it."""
    o = (opponent or "unknown").lower()
    return _BEATS.get(o, "unknown")
