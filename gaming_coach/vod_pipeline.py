"""VideoDB pipelines tuned for Counter-Strike 2 and Valorant *broadcast* footage."""

from __future__ import annotations

from typing import Callable, Literal, Optional

from gaming_coach.videodb_common import run_visual_index_pipeline, scene_search

Game = Literal["cs2", "valorant"]

CS2_BROADCAST_PROMPT = """You are indexing Counter-Strike 2 *broadcast* footage (observer camera, not a player's raw client view).

For each sampled segment, write ONE factual sentence that mentions any of the following you can actually see or hear from casters:
- map identity or site context if visible (A/B, mid, etc.)
- kill feed or trade patterns if visible on HUD
- economy/buy context ONLY if explicitly shown on broadcast UI or said by casters
- spike plant/defuse or clutch situation if clearly shown
- notable player names ONLY if visible on kill feed or on-screen graphics

If the frame is a replay, logo stinger, or desk segment with no gameplay, say "non-gameplay segment". Stay conservative — no inventing stats not grounded in the pixels/audio implied by this clip."""

VALORANT_BROADCAST_PROMPT = """You are indexing VALORANT *broadcast* footage (observer/studio feed).

For each sampled segment, write ONE factual sentence covering visible gameplay:
- site or map area if identifiable
- duel outcomes if kill feed or combat is visible
- spike plant/defuse or post-plant if shown
- ultimate or ability moments ONLY if clearly visible on HUD or action
- round state (pistol, eco, bonus, overtime) ONLY if casters or on-screen graphics make it explicit

If the segment is pre-game, ad, or desk with no in-round footage, say "non-gameplay segment". Do not invent player stats beyond what the broadcast shows."""

PROMPTS: dict[Game, str] = {
    "cs2": CS2_BROADCAST_PROMPT,
    "valorant": VALORANT_BROADCAST_PROMPT,
}


def index_match_broadcast(
    api_key: str,
    *,
    url: str,
    game: Game,
    on_status: Optional[Callable[[str], None]] = None,
    index_timeout_s: float = 420.0,
) -> dict:
    """
    Ingest a public match URL, run ``index_visuals`` with an esports-broadcast prompt, return
    merged scene text plus the live ``video`` handle for follow-up ``search``.
    """
    return run_visual_index_pipeline(
        api_key,
        prompt=PROMPTS[game],
        file_path=None,
        url=url,
        on_status=on_status,
        index_timeout_s=index_timeout_s,
        fallback_search_query="highlight round clutch ace defuse plant spike duel",
    )


def search_match_moments(
    video,
    query: str,
    *,
    top_k: int = 12,
) -> list[dict]:
    return scene_search(video, query, top_k=top_k)
