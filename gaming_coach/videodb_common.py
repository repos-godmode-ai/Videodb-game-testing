"""Shared VideoDB helpers: upload, time-windowed visual indexing, poll scene records."""

from __future__ import annotations

import math
import time
from typing import Callable, List, Optional, Tuple

import videodb
from videodb._constants import IndexType


def record_texts(records: list) -> str:
    parts: List[str] = []
    for r in records or []:
        if isinstance(r, dict):
            t = r.get("text") or r.get("description") or r.get("scene_description")
            if t:
                parts.append(str(t))
        elif isinstance(r, str):
            parts.append(r)
    return "\n".join(parts)


def wait_for_scene_records(
    video: "videodb.Video",
    scene_index_id: str,
    timeout_s: float = 180.0,
    poll_s: float = 4.0,
    on_tick: Optional[Callable[[str], None]] = None,
) -> Tuple[list, str]:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        records = video.get_scene_index(scene_index_id) or []
        blob = record_texts(records)
        if records and blob.strip():
            return records, blob
        if on_tick:
            on_tick(f"Index {scene_index_id}: {len(records)} record(s), waiting…")
        time.sleep(poll_s)
    records = video.get_scene_index(scene_index_id) or []
    return records, record_texts(records)


def _video_length_seconds(video: "videodb.Video") -> float:
    try:
        return float(getattr(video, "length", None) or 12.0)
    except (TypeError, ValueError):
        return 12.0


def time_batch_config(video: "videodb.Video") -> dict:
    """Integer `time` window required by VideoDB API."""
    length_sec = _video_length_seconds(video)
    window = max(1, min(int(math.ceil(length_sec)), 600))
    fc = int(min(3, max(1, window)))
    return {
        "type": "time",
        "value": window,
        "frame_count": fc,
        "select_frames": ["first", "middle", "last"],
    }


def upload_video(
    api_key: str,
    *,
    file_path: Optional[str] = None,
    url: Optional[str] = None,
    on_status: Optional[Callable[[str], None]] = None,
):
    if not file_path and not url:
        raise ValueError("Provide file_path or url.")

    def log(m: str) -> None:
        if on_status:
            on_status(m)

    conn = videodb.connect(api_key=api_key)
    coll = conn.get_collection()
    log("Uploading media to VideoDB…")
    if file_path:
        video = coll.upload(file_path=file_path)
    else:
        video = coll.upload(url=url)
    if video is None:
        raise RuntimeError("Upload failed (no video returned).")
    log(f"Uploaded video `{getattr(video, 'id', '?')}`")
    return conn, coll, video


def run_visual_index_pipeline(
    api_key: str,
    *,
    prompt: str,
    file_path: Optional[str] = None,
    url: Optional[str] = None,
    on_status: Optional[Callable[[str], None]] = None,
    index_timeout_s: float = 180.0,
    fallback_search_query: Optional[str] = None,
) -> dict:
    """
    Upload → ``index_visuals`` → poll ``get_scene_index`` → optional scene search fallback.

    Returns serializable dict including ``video`` for follow-up ``search`` in the same process.
    """
    def log(m: str) -> None:
        if on_status:
            on_status(m)

    _, _, video = upload_video(api_key, file_path=file_path, url=url, on_status=on_status)
    vid = getattr(video, "id", "?")

    log("Starting visual scene index…")
    batch_config = time_batch_config(video)
    scene_index_id = video.index_visuals(prompt=prompt, batch_config=batch_config)
    if not scene_index_id:
        return {
            "error": "index_visuals returned no scene_index_id.",
            "video_id": vid,
            "video": video,
        }

    log(f"Scene index `{scene_index_id}` — waiting for records…")

    def tick(m: str) -> None:
        log(m)

    _, raw = wait_for_scene_records(
        video, scene_index_id, timeout_s=index_timeout_s, on_tick=tick
    )

    if not raw.strip() and fallback_search_query:
        log("Trying semantic scene search as fallback…")
        try:
            res = video.search(fallback_search_query, index_type=IndexType.scene)
            texts = [s.text for s in res.shots if getattr(s, "text", None)]
            raw = "\n".join(texts) or raw
        except Exception as e:
            log(f"Search fallback failed: {e}")

    return {
        "video_id": vid,
        "video": video,
        "scene_index_id": scene_index_id,
        "raw_text": raw,
        "stream_url": getattr(video, "stream_url", None),
        "player_url": getattr(video, "player_url", None),
    }


def scene_search(video: "videodb.Video", query: str, *, top_k: int = 8) -> list[dict]:
    """Semantic search over visual scene index."""
    res = video.search(query, index_type=IndexType.scene, result_threshold=top_k)
    out: list[dict] = []
    for s in getattr(res, "shots", []) or []:
        out.append(
            {
                "start": getattr(s, "start", None),
                "end": getattr(s, "end", None),
                "text": getattr(s, "text", None),
                "score": getattr(s, "search_score", None),
            }
        )
    return out


def ensure_stream_url(video: "videodb.Video") -> Optional[str]:
    """Refresh stream URL if needed."""
    try:
        return video.generate_stream()
    except Exception:
        return getattr(video, "stream_url", None)
