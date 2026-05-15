"""VideoDB pipeline for tic-tac-toe: upload → visual index → parse ``BOARD=`` line."""

from __future__ import annotations

from typing import Callable, Optional

from gaming_coach.ttt_logic import parse_board_line
from gaming_coach.videodb_common import run_visual_index_pipeline

VLM_PROMPT = """You are analyzing a short video of a tic-tac-toe board (3x3 grid).
Cells are row-major: index 0 = top-left, 8 = bottom-right.
Identify X, O, and empty cells. Use only uppercase X and O, and dot (.) for empty.

Reply with EXACTLY one line in this format (no other text before or after):
BOARD=.........
where there are exactly nine characters: only . X or O.

If you cannot see a tic-tac-toe board clearly, reply:
BOARD=?????????
"""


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

    Returns dict (no ``video`` object — JSON-friendly for callers that only need metadata).
    """
    base = run_visual_index_pipeline(
        api_key,
        prompt=VLM_PROMPT,
        file_path=file_path,
        url=url,
        on_status=on_status,
        index_timeout_s=index_timeout_s,
        fallback_search_query="tic tac toe board state nine cells X O empty",
    )
    base.pop("video", None)
    if base.get("error"):
        return {
            "error": base["error"],
            "video_id": base.get("video_id"),
            "scene_index_id": base.get("scene_index_id"),
            "raw_text": base.get("raw_text") or "",
        }
    raw = base.get("raw_text") or ""
    board = parse_board_line(raw)
    out = {
        "video_id": base.get("video_id"),
        "scene_index_id": base.get("scene_index_id"),
        "raw_text": raw,
        "board_guess": board,
        "stream_url": base.get("stream_url"),
        "player_url": base.get("player_url"),
    }
    if base.get("error"):
        out["error"] = base["error"]
    elif not board:
        out["error"] = "Could not parse BOARD= line from VideoDB output."
    return out
