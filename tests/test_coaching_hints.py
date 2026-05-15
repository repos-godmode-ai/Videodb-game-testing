from __future__ import annotations

from gaming_coach.coaching_hints import tactical_focus_hint


def test_valorant_post_plant_hint() -> None:
    h = tactical_focus_hint("valorant", "Attackers win the post-plant on Haven C site.", [])
    assert "post-plant" in h.lower()


def test_cs2_clutch_hint() -> None:
    h = tactical_focus_hint("cs2", "1v2 clutch attempt with the kit visible on HUD.", [])
    assert "clutch" in h.lower() or "defuse" in h.lower()
