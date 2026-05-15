"""
Curated public YouTube VODs (broadcast / observer feed) for Counter-Strike 2 and Valorant.

These are third-party YouTube uploads (typically tournament or league channels). Links can
change; replace or extend this list as needed. Not affiliated with Valve, Riot Games, or
the listed teams — for research and VideoDB demos only.
"""

from __future__ import annotations

from typing import List, Literal, TypedDict


class VodEntry(TypedDict):
    title: str
    game: Literal["cs2", "valorant"]
    league_or_event: str
    url: str
    notes: str


CURATED_VODS: List[VodEntry] = [
    {
        "title": "ESL Pro League Season 19 — M80 vs TYLOO (full broadcast)",
        "game": "cs2",
        "league_or_event": "ESL Pro League",
        "url": "https://www.youtube.com/watch?v=bZV_gzh_EPM",
        "notes": "Long ESL broadcast VOD — index then search for e.g. “clutch”, “ace”, “eco round”.",
    },
    {
        "title": "ESL Pro League Season 19 — G2 Esports vs M80 (full broadcast)",
        "game": "cs2",
        "league_or_event": "ESL Pro League",
        "url": "https://www.youtube.com/watch?v=rwhkyGY4N8k",
        "notes": "Full-match style ESL upload — good for multi-map narrative search.",
    },
    {
        "title": "ESL Challenger Melbourne 2024 — sunday school vs Vantage — Map 1 (Ancient)",
        "game": "cs2",
        "league_or_event": "ESL Challenger",
        "url": "https://www.youtube.com/watch?v=CXuAf7RoIpw",
        "notes": "Single-map VOD — faster/cheaper to index than 6h+ marathons.",
    },
    {
        "title": "VALORANT Champions — NRG vs Fnatic — Grand Finals (official VOD)",
        "game": "valorant",
        "league_or_event": "VALORANT Champions",
        "url": "https://www.youtube.com/watch?v=HkJuEcNu_8E",
        "notes": "Major finals broadcast — search for “pistol”, “post-plant”, “overtime”, etc.",
    },
    {
        "title": "VALORANT Champions Paris — Playoffs — Day 14 (official VOD)",
        "game": "valorant",
        "league_or_event": "VALORANT Champions",
        "url": "https://www.youtube.com/watch?v=JyFLLYh1Dt8",
        "notes": "Full day broadcast — use shorter queries or single-map uploads if credits are tight.",
    },
    {
        "title": "VALORANT Champions Paris — PRX vs G2 — Playoffs Map 3",
        "game": "valorant",
        "league_or_event": "VALORANT Champions",
        "url": "https://www.youtube.com/watch?v=etjzyzCXyv0",
        "notes": "Single-map VOD — lighter than full-day omnibus videos.",
    },
]
