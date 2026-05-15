"""Minimal ingest → playable stream URL (VideoDB upload + ``generate_stream``)."""

from __future__ import annotations

from typing import Callable, Optional

from gaming_coach.videodb_common import ensure_stream_url, upload_video


def quick_stream(
    api_key: str,
    *,
    file_path: Optional[str] = None,
    url: Optional[str] = None,
    on_status: Optional[Callable[[str], None]] = None,
) -> dict:
    _, _, video = upload_video(api_key, file_path=file_path, url=url, on_status=on_status)
    if on_status:
        on_status("Generating stream URL…")
    stream = ensure_stream_url(video)
    return {
        "video_id": getattr(video, "id", "?"),
        "stream_url": stream,
        "player_url": getattr(video, "player_url", None),
        "name": getattr(video, "name", None),
    }
