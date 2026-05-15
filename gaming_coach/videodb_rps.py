"""Rock–paper–scissors: one-shot visual classification from a clip."""

from __future__ import annotations

from typing import Callable, Optional

from gaming_coach.rps_logic import counter_to_beat, parse_gesture
from gaming_coach.videodb_common import run_visual_index_pipeline

RPS_PROMPT = """You are looking at a short video of rock-paper-scissors hands (or similar icons).
Decide which single gesture is MOST clearly shown for the main player or focal hands.

Reply with EXACTLY one line, one of:
GESTURE=rock
GESTURE=paper
GESTURE=scissors
GESTURE=unknown

Use lowercase after the equals sign. If hands are unclear or off-screen, use GESTURE=unknown.
"""


def analyze_rps_video(
    api_key: str,
    *,
    file_path: Optional[str] = None,
    url: Optional[str] = None,
    on_status: Optional[Callable[[str], None]] = None,
    index_timeout_s: float = 180.0,
) -> dict:
    base = run_visual_index_pipeline(
        api_key,
        prompt=RPS_PROMPT,
        file_path=file_path,
        url=url,
        on_status=on_status,
        index_timeout_s=index_timeout_s,
        fallback_search_query="rock paper scissors hand gesture",
    )
    if base.get("error"):
        base.pop("video", None)
        return base
    base.pop("video", None)
    raw = base.get("raw_text") or ""
    gesture = parse_gesture(raw)
    counter = counter_to_beat(gesture)
    base["gesture"] = gesture
    base["counter_play"] = counter
    base["summary"] = (
        f"Detected **{gesture}**. In a win-against-opponent read, try playing **{counter}** "
        f"(demo heuristic — depends on camera framing)."
    )
    if gesture == "unknown":
        base["summary"] = "Could not confidently detect a gesture — refilm with clearer hands."
    return base
