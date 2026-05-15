"""
Curated public YouTube VODs (broadcast / observer feed) for Counter-Strike 2 and Valorant.

**Primary list (`CURATED_VODS`)** — single-map professional broadcasts (~35–60 min). These are the
best default demos for this repo: full observer/caster context, kill feed and HUD visible often,
and far cheaper to index than multi-hour omnibus uploads.

**Extended list (`EXTENDED_VODS`)** — full matches or day-long broadcasts (hours). Use only when
you explicitly need that scope; indexing cost and wall-clock time scale with runtime.

**Short list (`SHORT_CLIPS_VODS`)** — official recap / montage uploads (typically under ~5 minutes)
for quick VideoDB smoke tests. Pair with the **highlight clip** indexing profile in the Streamlit app.

Links can change; replace or extend as needed. Not affiliated with Valve, Riot Games, or the
listed teams — for research and VideoDB demos only.
"""

from __future__ import annotations

from typing import List, Literal, TypedDict


class VodEntry(TypedDict):
    title: str
    game: Literal["cs2", "valorant"]
    league_or_event: str
    url: str
    notes: str


# ~35–60 min single-map observer feeds — recommended for VideoDB ingest + index_visuals demos.
CURATED_VODS: List[VodEntry] = [
    {
        "title": "ESL Pro League Season 19 — G2 vs TheMongolz — Map 1 [Ancient]",
        "game": "cs2",
        "league_or_event": "ESL Pro League (ESL Archives)",
        "url": "https://www.youtube.com/watch?v=KslcTrBWN28",
        "notes": "~36 min single map — shortest practical full-map broadcast demo; strong HUD/caster context.",
    },
    {
        "title": "ESL Pro League Season 19 — NAVI vs Complexity — Map 3 [Nuke]",
        "game": "cs2",
        "league_or_event": "ESL Pro League (ESL Archives)",
        "url": "https://www.youtube.com/watch?v=JRtkiETqIVQ",
        "notes": "~42 min single map — typical EPL observer production; good for “execute”, “clutch”, “eco” searches.",
    },
    {
        "title": "ESL Challenger League S47 — Aurora vs PARIVISION — Map 2 [Nuke]",
        "game": "cs2",
        "league_or_event": "ESL Challenger League (ESL Archives)",
        "url": "https://www.youtube.com/watch?v=4CTmXehFccs",
        "notes": "~53 min single map — Challenger-level broadcast, same indexing pattern as tier-1.",
    },
    {
        "title": "VALORANT Champions Paris — PRX vs G2 — Playoffs — Map 3",
        "game": "valorant",
        "league_or_event": "VALORANT Champions Tour",
        "url": "https://www.youtube.com/watch?v=etjzyzCXyv0",
        "notes": "~58 min official Champions single-map VOD — ideal VALORANT broadcast baseline.",
    },
    {
        "title": "VCT Americas — Sentinels vs G2 — Playoffs Day 3 — Map 3",
        "game": "valorant",
        "league_or_event": "VCT Americas (VALORANT Champions Tour Americas)",
        "url": "https://www.youtube.com/watch?v=tz3U6RFEpDU",
        "notes": "~58 min regional league single map — same UI/caster structure as international events.",
    },
]


# Multi-hour uploads — optional; higher VideoDB time and credit use.
# Placed before SHORT_CLIPS_VODS so a truncated copy of this file is less likely to drop this export.
EXTENDED_VODS: List[VodEntry] = [
    {
        "title": "ESL Pro League Season 19 — M80 vs TYLOO (full broadcast)",
        "game": "cs2",
        "league_or_event": "ESL Pro League",
        "url": "https://www.youtube.com/watch?v=bZV_gzh_EPM",
        "notes": "Very long omnibus broadcast — index only if you accept long runs and higher segment count.",
    },
    {
        "title": "ESL Pro League Season 19 — G2 Esports vs M80 (full broadcast)",
        "game": "cs2",
        "league_or_event": "ESL Pro League",
        "url": "https://www.youtube.com/watch?v=rwhkyGY4N8k",
        "notes": "Full multi-map style upload — heavier than single-map demos.",
    },
    {
        "title": "ESL Challenger Melbourne 2024 — sunday school vs Vantage — Map 1 [Ancient]",
        "game": "cs2",
        "league_or_event": "ESL Challenger",
        "url": "https://www.youtube.com/watch?v=CXuAf7RoIpw",
        "notes": "Single map but often ~2h on archives — longer than EPL single-map cuts above.",
    },
    {
        "title": "VALORANT Champions — NRG vs Fnatic — Grand Finals (full VOD)",
        "game": "valorant",
        "league_or_event": "VALORANT Champions",
        "url": "https://www.youtube.com/watch?v=HkJuEcNu_8E",
        "notes": "Marathon finals broadcast — use single-map VODs in the primary list for routine testing.",
    },
    {
        "title": "VALORANT Champions Paris — Playoffs — Day 14 (full day VOD)",
        "game": "valorant",
        "league_or_event": "VALORANT Champions",
        "url": "https://www.youtube.com/watch?v=JyFLLYh1Dt8",
        "notes": "Full-day omnibus — highest cost; not recommended for first-time indexing tests.",
    },
]


# Under ~5 minutes — condensed highlights / story recaps (fast cuts). Use **highlight clip**
# indexing in the workbench; cheaper and faster smoke tests than full-map uploads.
SHORT_CLIPS_VODS: List[VodEntry] = [
    {
        "title": "IEM Melbourne 2025 — Falcons vs Vitality — Grand Final in 3 minutes (ESL recap)",
        "game": "cs2",
        "league_or_event": "ESL Counter-Strike Highlights",
        "url": "https://www.youtube.com/watch?v=PyzWr9Sw34k",
        "notes": "~3 minutes — rapid recap cuts; good for verifying ingest + index on a tiny asset.",
    },
    {
        "title": 'VALORANT Champions 2024 — "Story Of" cinematic recap (VCT)',
        "game": "valorant",
        "league_or_event": "VALORANT Champions Tour",
        "url": "https://www.youtube.com/watch?v=kVTn2CqqvD4",
        "notes": "~4-5 minutes — montage + narration; use highlight-clip mode (not full-round broadcast).",
    },
]


__all__ = [
    "VodEntry",
    "CURATED_VODS",
    "EXTENDED_VODS",
    "SHORT_CLIPS_VODS",
]
