from __future__ import annotations

from gaming_coach.fps_catalog import CURATED_VODS


def test_curated_vods_have_youtube_watch_urls() -> None:
    for row in CURATED_VODS:
        url = row["url"]
        assert url.startswith("https://"), url
        assert "youtube.com" in url or "youtu.be" in url, url
        assert row["game"] in ("cs2", "valorant")
        assert row["title"]
