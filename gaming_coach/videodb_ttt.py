"""VideoDB pipeline: upload → visual scene index → read frames / descriptions → board string."""

from __future__ import annotations

import math
import time
from typing import Callable, List, Optional, Tuple

import videodb
from videodb._constants import IndexType

from gaming_coach.ttt_logic import parse_board_line

VLM_PROMPT = """You are analyzing a short video of a tic-tac-toe board (3x3 grid).
Cells are row-major: index 0 = top-left, 8 = bottom-right.
Identify X, O, and empty cells. Use only uppercase X and O, and dot (.) for empty.

Reply with EXACTLY one line in this format (no other text before or after):
BOARD=.........
where there are exactly nine characters: only . X or O.

If you cannot see a tic-tac-toe board clearly, reply:
BOARD=?????????
"""


def _record_texts(records: list) -> str:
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
    """Poll VideoDB until scene index has records or timeout."""
    deadline = time.time() + timeout_s
    last_log = ""
    while time.time() < deadline:
        records = video.get_scene_index(scene_index_id) or []
        blob = _record_texts(records)
        if records and blob.strip():
            return records, blob
        last_log = f"Index {scene_index_id}: {len(records)} record(s), waiting…"
        if on_tick:
            on_tick(last_log)
        time.sleep(poll_s)
    records = video.get_scene_index(scene_index_id) or []
    return records, _record_texts(records)


def analyze_board_video(
    api_key: str,
    *,
    file_path: Optional[str] = None,
    url: Optional[str] = None,
    on_status: Optional[Callable[[str], None]] = None,
    index_timeout_s: float = 180.0,
) -> dict:
    """
    Upload video, run visual indexing with tic-tac-toe prompt, merge scene text, parse BOARD= line.

    Returns dict with keys: video_id, scene_index_id, raw_text, board_guess, error (optional)
    """
    def log(msg: str) -> None:
        if on_status:
            on_status(msg)

    if not file_path and not url:
        return {"error": "Provide file_path or url."}

    conn = videodb.connect(api_key=api_key)
    coll = conn.get_collection()
    log("Uploading media to VideoDB…")
    if file_path:
        video = coll.upload(file_path=file_path)
    else:
        video = coll.upload(url=url)

    if video is None:
        return {"error": "Upload failed (no video returned)."}

    vid = getattr(video, "id", "?")
    log(f"Uploaded video `{vid}`. Starting visual scene index…")

    try:
        length_sec = float(getattr(video, "length", None) or 12.0)
    except (TypeError, ValueError):
        length_sec = 12.0

    # VideoDB requires `time` in extraction_config to be a positive integer (not float).
    # Cover the full clip in one window when possible (good for a single board shot).
    window = max(1, min(int(math.ceil(length_sec)), 600))
    batch_config = {
        "type": "time",
        "value": window,
        "frame_count": int(min(3, max(1, window))),  # sane cap for very short clips
        "select_frames": ["first", "middle", "last"],
    }

    scene_index_id = video.index_visuals(prompt=VLM_PROMPT, batch_config=batch_config)
    if not scene_index_id:
        return {"error": "index_visuals returned no scene_index_id.", "video_id": vid}

    log(f"Scene index `{scene_index_id}` started. Waiting for records…")

    def tick(m: str) -> None:
        log(m)

    records, raw = wait_for_scene_records(
        video, scene_index_id, timeout_s=index_timeout_s, on_tick=tick
    )

    if not raw.strip():
        log("Trying semantic scene search as fallback…")
        try:
            res = video.search(
                "tic tac toe board state nine cells X O empty",
                index_type=IndexType.scene,
            )
            texts = [s.text for s in res.shots if getattr(s, "text", None)]
            raw = "\n".join(texts) or raw
        except Exception as e:
            log(f"Search fallback failed: {e}")

    board = parse_board_line(raw)
    out = {
        "video_id": vid,
        "scene_index_id": scene_index_id,
        "raw_text": raw,
        "board_guess": board,
        "stream_url": getattr(video, "stream_url", None),
        "player_url": getattr(video, "player_url", None),
    }
    if not board:
        out["error"] = "Could not parse BOARD= line from VideoDB output."
    return out
