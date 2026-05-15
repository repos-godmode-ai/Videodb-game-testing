"""VideoDB pipelines tuned for Counter-Strike 2 and Valorant *broadcast* footage."""

from __future__ import annotations

from typing import Callable, Literal, Optional

from gaming_coach.videodb_common import run_visual_index_pipeline, scene_search

Game = Literal["cs2", "valorant"]
ContentStyle = Literal["broadcast", "highlight_clip"]

CS2_BROADCAST_PROMPT = """You are indexing Counter-Strike 2 *broadcast* footage (observer camera, not a player's raw client view).

For each sampled segment, write ONE factual sentence that mentions any of the following you can actually see or hear from casters:
- map identity or site context if visible (A/B, mid, etc.)
- kill feed or trade patterns if visible on HUD
- economy/buy context ONLY if explicitly shown on broadcast UI or said by casters
- bomb plant/defuse or clutch situation if clearly shown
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

CS2_CLIP_PROMPT = """You are indexing a SHORT Counter-Strike 2 esports package (usually under ~5 minutes): recap, “final in X minutes”, or dense highlight montage.

Edits jump quickly between unrelated moments. For each sampled window, write ONE short factual sentence about what is visible *right now* (map fragments, kill feed lines, scorebug, on-screen player tags, gunfights). If the frame is a logo wipe, crowd shot, or desk with no in-game pixels, say "packaging". Treat segments as independent — do not invent a continuous round narrative across cuts."""

VALORANT_CLIP_PROMPT = """You are indexing a SHORT VALORANT esports package (usually under ~5 minutes): hype reel, story recap, or tight highlight montage.

Cuts may be non-chronological. For each sampled window, write ONE short factual sentence about visible gameplay or UI (agent silhouettes, minimap, spike icon, ability FX, kill banner). If the frame is branding, crowd, or desk without in-round gameplay, say "packaging". Stay literal to pixels — montage narration may not match the frame."""

PROMPTS: dict[Game, str] = {
    "cs2": CS2_BROADCAST_PROMPT,
    "valorant": VALORANT_BROADCAST_PROMPT,
}

CLIP_PROMPTS: dict[Game, str] = {
    "cs2": CS2_CLIP_PROMPT,
    "valorant": VALORANT_CLIP_PROMPT,
}


def _prompt_for(game: Game, content_style: ContentStyle) -> str:
    if content_style == "highlight_clip":
        return CLIP_PROMPTS[game]
    return PROMPTS[game]


def _fallback_query(content_style: ContentStyle) -> str:
    if content_style == "highlight_clip":
        return "highlight ace clutch spike plant defuse duel ultimate montage"
    return "highlight round clutch ace defuse plant spike duel"


def index_match_broadcast(
    api_key: str,
    *,
    url: str,
    game: Game,
    content_style: ContentStyle = "broadcast",
    on_status: Optional[Callable[[str], None]] = None,
    index_timeout_s: float = 420.0,
) -> dict:
    """
    Ingest a public match URL, run ``index_visuals`` with an esports prompt, return merged scene
    text plus the live ``video`` handle for follow-up ``search``.

    ``content_style="highlight_clip"`` uses prompts tuned for sub‑5‑minute recap / montage uploads.
    """
    return run_visual_index_pipeline(
        api_key,
        prompt=_prompt_for(game, content_style),
        file_path=None,
        url=url,
        on_status=on_status,
        index_timeout_s=index_timeout_s,
        fallback_search_query=_fallback_query(content_style),
    )


def search_match_moments(
    video,
    query: str,
    *,
    top_k: int = 12,
) -> list[dict]:
    return scene_search(video, query, top_k=top_k)
