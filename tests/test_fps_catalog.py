from __future__ import annotations

from gaming_coach.fps_catalog import CURATED_VODS, EXTENDED_VODS


def _assert_youtube_vod(row) -> None:
    url = row["url"]
    assert url.startswith("https://"), url
    assert "youtube.com" in url or "youtu.be" in url, url
    assert row["game"] in ("cs2", "valorant")
    assert row["title"]


def test_curated_vods_have_youtube_watch_urls() -> None:
    for row in CURATED_VODS:
        _assert_youtube_vod(row)


def test_extended_vods_have_youtube_watch_urls() -> None:
    for row in EXTENDED_VODS:
        _assert_youtube_vod(row)


def test_primary_list_is_short_single_map_focused() -> None:
    """Guardrail: primary catalog should stay small for demo UX."""
    assert 3 <= len(CURATED_VODS) <= 8
    assert len(EXTENDED_VODS) >= 1
