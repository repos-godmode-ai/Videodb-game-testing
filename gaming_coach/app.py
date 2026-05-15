"""
Streamlit: Pro FPS VOD Lab — Counter-Strike 2 & Valorant broadcast analysis with VideoDB.

Run from repo root:
  PYTHONPATH=. python3 -m streamlit run gaming_coach/app.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import List, Optional

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from videodb_env import load_dotenv_if_available, resolve_api_key

load_dotenv_if_available()

import streamlit as st

from gaming_coach.coaching_hints import tactical_focus_hint
from gaming_coach.fps_catalog import CURATED_VODS, EXTENDED_VODS, SHORT_CLIPS_VODS, VodEntry
from gaming_coach.videodb_common import ensure_stream_url
from gaming_coach.vod_pipeline import index_match_broadcast, search_match_moments


def _require_key(sidebar_key: str) -> Optional[str]:
    k = resolve_api_key(explicit=sidebar_key, secrets_get=st.secrets.get)
    if not k:
        st.error(
            "No API key. Paste **sk-…** in the sidebar or set **`VIDEO_DB_API_KEY`** "
            "(VideoDB Skills / `videodb.connect()`) or **`VIDEODB_API_KEY`** in env / `.env` / secrets."
        )
        return None
    return k


st.set_page_config(page_title="VideoDB · Pro FPS VOD Lab", layout="wide")

st.title("VideoDB Pro FPS VOD Lab")
st.caption("Counter-Strike 2 & Valorant — professional *broadcast* footage, not game-client memory reads.")

st.markdown(
    """
This app replaces the earlier toy demos with a **realistic esports workflow** on public match VODs:

1. **Ingest** a YouTube URL into VideoDB (`collection.upload(url=…)`).
2. **Index visuals** with a prompt tuned for either **full broadcasts** or **sub‑5‑minute highlight recaps** (`video.index_visuals`).
3. **Search moments** semantically over the scene index (`video.search(..., index_type=scene)`).
4. **Coach-style read** — lightweight tactical focus text inferred from indexed captions (not live telemetry).

Agent tooling (optional): `npx skills add video-db/skills` then `/videodb setup` — same **`VIDEO_DB_API_KEY`** as `videodb.connect()`.
"""
)

api_key = st.sidebar.text_input(
    "VideoDB API key (optional if `VIDEO_DB_API_KEY` is set)",
    value="",
    type="password",
    help="Prefer env / `.streamlit/secrets.toml` in production; paste here for quick demos.",
)

if st.sidebar.button("Clear indexed session"):
    for k in (
        "indexed_video",
        "indexed_game",
        "index_blob",
        "last_search_hits",
        "_hint",
    ):
        st.session_state.pop(k, None)
    st.sidebar.success("Session cleared.")
    st.stop()

st.sidebar.markdown(
    "- [VideoDB Console](https://console.videodb.io/)\n"
    "- [VideoDB Docs](https://docs.videodb.io/)\n"
    "- [VideoDB Skills](https://github.com/video-db/skills)"
)

tab_catalog, tab_workbench, tab_about = st.tabs(
    ("Featured pro VODs", "Index & moment search", "Scope & limitations")
)

def _render_vod_rows(
    rows: List[VodEntry],
    *,
    key_prefix: str,
    preset_clip_profile: bool = False,
) -> None:
    for row in rows:
        badge = "CS2" if row["game"] == "cs2" else "VALORANT"
        with st.expander(f"[{badge}] {row['title']}", expanded=False):
            st.write(f"**Event / league:** {row['league_or_event']}")
            st.write(row["notes"])
            st.code(row["url"], language="text")
            if st.button("Load URL into workbench", key=f"{key_prefix}_{row['url']}"):
                st.session_state["prefill_url"] = row["url"]
                st.session_state["prefill_game"] = row["game"]
                if preset_clip_profile:
                    st.session_state["prefill_short"] = True
                else:
                    st.session_state["prefill_broadcast"] = True
                st.success("URL copied to session — open **Index & moment search**.")
            st.link_button("Open on YouTube", row["url"])


with tab_catalog:
    st.subheader("Recommended demo VODs (~35–60 min, single map)")
    st.markdown(
        "These are **single-map professional broadcasts** — the best trade-off for this project: "
        "real observer/caster feeds without multi-hour omnibus uploads. All links are public YouTube URLs."
    )
    _render_vod_rows(CURATED_VODS, key_prefix="demo")

    st.subheader("Short clips (under ~5 minutes)")
    st.markdown(
        "Official **recap / montage** uploads — fastest way to prove ingest + `index_visuals` + "
        "search. Loading one of these auto-selects the **Short highlight / recap** indexing profile."
    )
    _render_vod_rows(SHORT_CLIPS_VODS, key_prefix="short", preset_clip_profile=True)

    st.subheader("Long-form (optional)")
    st.markdown(
        "Multi-hour uploads below index **many** more time windows and are **not** recommended "
        "for first tests."
    )
    _render_vod_rows(EXTENDED_VODS, key_prefix="ext")

with tab_workbench:
    key = _require_key(api_key)
    if not key:
        st.stop()

    if "indexing_profile_select" not in st.session_state:
        st.session_state["indexing_profile_select"] = "broadcast"
    if st.session_state.pop("prefill_short", False):
        st.session_state["indexing_profile_select"] = "highlight_clip"
    if st.session_state.pop("prefill_broadcast", False):
        st.session_state["indexing_profile_select"] = "broadcast"

    default_url = str(st.session_state.get("prefill_url", "") or "")
    default_game = str(st.session_state.get("prefill_game", "cs2") or "cs2")

    content_style = st.selectbox(
        "Indexing profile",
        options=("broadcast", "highlight_clip"),
        format_func=lambda p: (
            "Full broadcast (single-map / long VOD)"
            if p == "broadcast"
            else "Short highlight / recap (~5 minutes or less)"
        ),
        key="indexing_profile_select",
    )

    col_a, col_b = st.columns((2, 1))
    with col_a:
        vod_url = st.text_input(
            "Public YouTube match URL",
            value=default_url,
            placeholder="https://www.youtube.com/watch?v=…",
        )
    with col_b:
        game = st.selectbox(
            "Broadcast ruleset",
            options=("cs2", "valorant"),
            index=0 if default_game == "cs2" else 1,
            format_func=lambda g: "Counter-Strike 2" if g == "cs2" else "VALORANT",
        )

    status = st.empty()
    log_lines: List[str] = []

    def on_status(msg: str) -> None:
        log_lines.append(msg)
        status.markdown("**Status**\n\n" + "\n\n".join(f"- {m}" for m in log_lines[-12:]))

    if st.button("Ingest + index visuals", type="primary"):
        if not (vod_url or "").strip():
            st.warning("Paste a YouTube URL (or pick one from the catalog tab).")
        else:
            with st.spinner(
                "Calling VideoDB (upload + index_visuals + poll) — short clips usually finish quickly…"
                if content_style == "highlight_clip"
                else "Calling VideoDB (upload + index_visuals + poll) — long VODs can take several minutes…"
            ):
                try:
                    timeout = 180.0 if content_style == "highlight_clip" else 540.0
                    result = index_match_broadcast(
                        key,
                        url=vod_url.strip(),
                        game=game,  # type: ignore[arg-type]
                        content_style=content_style,  # type: ignore[arg-type]
                        on_status=on_status,
                        index_timeout_s=timeout,
                    )
                except Exception as e:
                    st.exception(e)
                    st.stop()

            if result.get("error"):
                st.error(result["error"])
            else:
                st.session_state["indexed_video"] = result["video"]
                st.session_state["indexed_game"] = game
                st.session_state["index_blob"] = result.get("raw_text") or ""
                st.session_state.pop("last_search_hits", None)
                st.success(f"Indexed video `{result.get('video_id')}` — you can search moments below.")

    video = st.session_state.get("indexed_video")
    indexed_game = str(st.session_state.get("indexed_game") or game)
    index_blob = str(st.session_state.get("index_blob") or "")

    if video is not None:
        st.divider()
        st.subheader("Playback")
        stream = ensure_stream_url(video) or getattr(video, "stream_url", None)
        if stream:
            st.video(stream)
        else:
            st.info("No stream URL yet — check the VideoDB console for this asset.")

        st.subheader("Merged scene captions (trimmed)")
        preview = index_blob if len(index_blob) <= 12000 else index_blob[:12000] + "\n…"
        st.text_area("Indexed text preview", preview, height=220, disabled=True)

        st.subheader("Moment search")
        q1, q2, q3 = st.columns(3)
        with q1:
            if st.button("Clutch / late-round"):
                st.session_state["_q"] = "clutch situation late round"
        with q2:
            if st.button("Post-plant / spike"):
                st.session_state["_q"] = "post plant spike defuse retake"
        with q3:
            if st.button("Pistol / eco"):
                st.session_state["_q"] = "pistol round eco buy low money"

        query = st.text_input(
            "Custom search query",
            value=str(st.session_state.pop("_q", "") or ""),
            placeholder="e.g. “B site execute smoke timing”",
        )
        if st.button("Search indexed scenes", key="search_btn"):
            if not query.strip():
                st.warning("Enter a query (or use a quick chip above).")
            else:
                with st.spinner("Searching scene index…"):
                    try:
                        hits = search_match_moments(video, query.strip(), top_k=12)
                    except Exception as e:
                        st.exception(e)
                        hits = []
                st.session_state["last_search_hits"] = hits
                texts = [str(h.get("text") or "") for h in hits]
                st.session_state["_hint"] = tactical_focus_hint(indexed_game, index_blob, texts)

        hits_state = st.session_state.get("last_search_hits")
        if hits_state:
            st.markdown("**Top hits**")
            for h in hits_state:
                t0 = h.get("start")
                t1 = h.get("end")
                st.markdown(
                    f"- **{t0} → {t1}** — score `{h.get('score')}`  \n"
                    f"  {h.get('text') or '—'}"
                )

        hint = st.session_state.get("_hint")
        if hint:
            st.info(hint)

    else:
        st.info("Index a VOD first — the VideoDB `Video` handle stays in this Streamlit session for search.")

with tab_about:
    st.markdown(
        """
### What this is

- A **working VideoDB integration** on real-world **Counter-Strike 2** and **VALORANT** *broadcast* VODs
  (observer/caster feeds uploaded to YouTube by leagues or archives).
- It demonstrates the same production pattern teams use elsewhere: **upload → multimodal index → semantic retrieve**.

### What this is *not*

- **Not** a cheat or memory reader — there is **no** access to private game client state, only pixels/audio
  already present in the uploaded video.
- **Not** guaranteed “next mechanical input” prediction for a pro player — broadcast footage rarely shows
  raw inputs, and VideoDB indexes *descriptions* of scenes, not hidden key presses.
- The **tactical hint** panel is a **deterministic keyword coach** over the indexed text to show how you might
  turn VideoDB retrieval into downstream guidance — swap it for your own model or agent.

### Credits & length

**Short clips (under ~5 minutes)** in the catalog are the cheapest sanity check for **upload + index + search**.
**Single-map broadcasts (~35–60 minutes)** are the best “real match” demos without multi-hour omnibus cost.
Long **day / finals marathon** uploads create many more time windows — use only when you need that scope.

### Trademarks

*Counter-Strike* and *CS2* are trademarks of Valve Corporation. *VALORANT* is a trademark of Riot Games, Inc.
This demo is unofficial community tooling and references only **public** YouTube URLs.
"""
    )
