"""Lightweight, keyword-driven coaching copy for broadcast-indexed text (not game telemetry)."""

from __future__ import annotations

from typing import Iterable, List


def _has_any(hay: str, needles: Iterable[str]) -> bool:
    h = hay.lower()
    return any(n in h for n in needles)


def tactical_focus_hint(game: str, scene_blob: str, search_hits: List[str]) -> str:
    """
    Turn indexed broadcast language into a *coaching-style* focus suggestion.

    This is intentionally shallow: it mirrors what a human analyst might say after skimming
    scene captions — not a substitute for real-time game-state models.
    """
    blob = (scene_blob or "").strip()
    hits = "\n".join(search_hits or [])
    ctx = f"{blob}\n{hits}".lower()

    if not ctx.strip():
        return (
            "No indexed text yet. Ingest a VOD, wait for visual indexing to finish, then run a "
            "moment search (for example “clutch”, “post-plant”, or “eco round”)."
        )

    if game == "valorant":
        if _has_any(ctx, ("post-plant", "post plant", "after plant", "spike down")):
            return (
                "Broadcast cues point to **post-plant** pressure. As a viewer drill, re-watch how "
                "attackers sequence utility after the plant and how defenders retake default "
                "angles — then compare timing on the next similar round."
            )
        if _has_any(ctx, ("pistol", "bonus", "eco", "light buy")):
            return (
                "Economy-heavy segment. Focus on **resource trades** (abilities + guns) and who "
                "forces the first pick — pistol/bonus rounds often decide momentum swings."
            )
        if _has_any(ctx, ("overtime", "ot ", " ot")):
            return (
                "**Overtime** patterns: track default pacing (fast vs default) and how teams bank "
                "ultimate windows for multi-site pressure."
            )
        if _has_any(ctx, ("clutch", "1v", "one v")):
            return (
                "**Clutch** study mode: pause after the first kill in the sequence and predict the "
                "anchor’s pathing before watching the resolution — compare to what the observer shows."
            )

    if game == "cs2":
        if _has_any(ctx, ("execute", "default", "slow hit")):
            return (
                "Looks like structured **defaults / executes**. Track utility sequencing and who "
                "takes map control first — then re-watch the same site hit from the other team’s POV."
            )
        if _has_any(ctx, ("eco", "force buy", "save", "low money")):
            return (
                "**Economy** swing round. Watch for aggressive space-taking with light rifles or "
                "SMGs versus disciplined CT spacing — note who gets traded first."
            )
        if _has_any(ctx, ("clutch", "1v", "defuse", "kit")):
            return (
                "**Clutch / defuse** moment. Before the play resolves, predict smoke/flash cadence "
                "and whether the retake uses a kit — then compare to the broadcast outcome."
            )
        if _has_any(ctx, ("plant", "post-plant", "post plant")):
            return (
                "**Post-plant** study: map how attackers play time versus how CTs isolate duels. "
                "Look for late lurks that punish early rotations."
            )

    return (
        "Indexed scenes look mixed or desk-heavy. Try a sharper search query tied to what you "
        "want to study — e.g. “B site execute”, “operator duel”, “pistol round”, or “retake smoke”."
    )
