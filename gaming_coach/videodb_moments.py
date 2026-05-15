"""Semantic search over visually indexed video (VideoDB ``index_visuals`` + ``search``)."""

from __future__ import annotations

from typing import Callable, Optional

from gaming_coach.videodb_common import run_visual_index_pipeline, scene_search

SCENE_INDEX_PROMPT = """You are indexing a video for later semantic search.
For each sampled segment, write ONE concise sentence describing:
- visible people, objects, and environment
- any readable on-screen text or slides
- the apparent activity (tutorial, gameplay, meeting, etc.)

Stay factual; avoid speculation beyond pixels."""

DEFAULT_QUERY = "person speaking or presenting"


def find_visual_moments(
    api_key: str,
    *,
    search_query: str,
    file_path: Optional[str] = None,
    url: Optional[str] = None,
    on_status: Optional[Callable[[str], None]] = None,
    index_timeout_s: float = 180.0,
    top_k: int = 8,
) -> dict:
    base = run_visual_index_pipeline(
        api_key,
        prompt=SCENE_INDEX_PROMPT,
        file_path=file_path,
        url=url,
        on_status=on_status,
        index_timeout_s=index_timeout_s,
        fallback_search_query=None,
    )
    if base.get("error"):
        base.pop("video", None)
        base["shots"] = []
        return base
    video = base.pop("video", None)
    if video is None:
        base["shots"] = []
        return base
    q = (search_query or "").strip() or DEFAULT_QUERY
    try:
        shots = scene_search(video, q, top_k=top_k)
    except Exception as e:
        base["shots"] = []
        base["search_error"] = str(e)
        return base
    base["shots"] = shots
    base["search_query"] = q
    return base
