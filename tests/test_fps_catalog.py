from __future__ import annotations

from gaming_coach.fps_catalog import CURATED_VODS, EXTENDED_VODS, SHORT_CLIPS_VODS
from gaming_coach.vod_pipeline import CLIP_PROMPTS, PROMPTS


def _assert_youtube_vod(row) -> None:
    url = row["url"]
    assert url.startswith("https://"), url
    assert "youtube.com" in url or "youtu.be" in url, url
    assert row["game"] in ("cs2", "valorant")
    assert row["title"]


def test_curated_vods_have_youtube_watch_urls() -> None:
    for row in CURATED_VODS:
        _assert_youtube_vod(row)


def test_short_clip_vods_have_youtube_watch_urls() -> None:
    for row in SHORT_CLIPS_VODS:
        _assert_youtube_vod(row)


def test_extended_vods_have_youtube_watch_urls() -> None:
    for row in EXTENDED_VODS:
        _assert_youtube_vod(row)


def test_primary_list_is_short_single_map_focused() -> None:
    """Guardrail: primary catalog should stay small for demo UX."""
    assert 3 <= len(CURATED_VODS) <= 8
    assert len(EXTENDED_VODS) >= 1


def test_short_clip_list_stays_tiny() -> None:
    assert 1 <= len(SHORT_CLIPS_VODS) <= 6


def test_clip_prompts_differ_from_broadcast() -> None:
    for g in ("cs2", "valorant"):
        assert "SHORT" in CLIP_PROMPTS[g]
        assert CLIP_PROMPTS[g] != PROMPTS[g]
