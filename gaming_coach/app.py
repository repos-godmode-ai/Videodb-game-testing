"""
Streamlit: VideoDB AI engineering lab — multiple small use cases on one surface.

Run from repo root:
  PYTHONPATH=. python3 -m streamlit run gaming_coach/app.py
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path
from typing import Optional

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from videodb_env import load_dotenv_if_available, resolve_api_key

load_dotenv_if_available()

import streamlit as st

from gaming_coach.ttt_logic import best_move_for_board, board_to_rows
from gaming_coach.videodb_moments import find_visual_moments
from gaming_coach.videodb_quick import quick_stream
from gaming_coach.videodb_rps import analyze_rps_video
from gaming_coach.videodb_ttt import analyze_board_video


def _load_api_key() -> str:
    return resolve_api_key(secrets_get=st.secrets.get)


def _require_key(sidebar_key: str) -> Optional[str]:
    k = resolve_api_key(explicit=sidebar_key, secrets_get=st.secrets.get)
    if not k:
        st.error(
            "No API key. Paste **sk-…** in the sidebar or set **`VIDEO_DB_API_KEY`** "
            "(VideoDB Skills / `videodb.connect()`) or **`VIDEODB_API_KEY`** in env / `.env` / secrets."
        )
        return None
    return k


def _render_board(board: str) -> None:
    if len(board) != 9:
        st.write(board)
        return
    r0, r1, r2 = board_to_rows(board)
    for row in (r0, r1, r2):
        cols = st.columns(3)
        for j, ch in enumerate(row):
            display = "·" if ch == "." else ch
            cols[j].markdown(f"### {display}")


def _write_tmp(uploaded) -> str:
    suf = Path(uploaded.name).suffix or ".mp4"
    fd, path = tempfile.mkstemp(suffix=suf)
    os.write(fd, uploaded.getbuffer().tobytes())
    os.close(fd)
    return path


st.set_page_config(page_title="VideoDB · AI lab", layout="wide")

st.title("VideoDB AI engineering lab")
st.markdown(
    """
Small **end-to-end** demos that match how teams use VideoDB in agent workflows: **ingest → index → retrieve → act**.

Each tab uses the **Python SDK** (`videodb`) against **[console.videodb.io](https://console.videodb.io/)** keys. Optional agent install: `npx skills add video-db/skills` then **`/videodb setup`**.
"""
)

api_key = st.sidebar.text_input(
    "VideoDB API key (optional if `VIDEO_DB_API_KEY` is set)",
    value=_load_api_key(),
    type="password",
    help="Paste sk-… or rely on VIDEO_DB_API_KEY / .env (VideoDB Skills).",
)
st.sidebar.markdown(
    "[Console](https://console.videodb.io/) · [Docs](https://docs.videodb.io/) · [Skills](https://github.com/video-db/skills)"
)

tab_ttt, tab_rps, tab_moments, tab_stream = st.tabs(
    [
        "1 · Tic-tac-toe coach",
        "2 · Rock / paper / scissors",
        "3 · Visual moment search",
        "4 · Quick stream URL",
    ]
)

# --- Tab 1: tic-tac-toe ---
with tab_ttt:
    st.subheader("Discrete board → minimax next move")
    st.markdown(
        "**VideoDB:** `upload` → `index_visuals` (time windows + frames) → `get_scene_index` → parse `BOARD=` → **minimax**."
    )
    t_manual, t_vid = st.tabs(["Manual board (no API)", "Analyze video"])

    with t_manual:
        manual = st.text_input(
            "9 chars row-major: . X O",
            value=".........",
            max_chars=9,
            key="ttt_manual",
        )
        if st.button("Compute best move", key="ttt_manual_go"):
            raw = (manual or ".........")[:9].ljust(9, ".")
            b_list = []
            for c in raw:
                u = c.upper()
                if u == "X":
                    b_list.append("X")
                elif u == "O":
                    b_list.append("O")
                elif c == "?":
                    b_list.append("?")
                else:
                    b_list.append(".")
            b = "".join(b_list)
            _render_board(b)
            res = best_move_for_board(b)
            st.info(res.reason)
            if res.move_index is not None:
                row, col = divmod(res.move_index, 3)
                st.success(f"**{res.player}** → row **{row}**, col **{col}** (index **{res.move_index}**).")

    with t_vid:
        up = st.file_uploader("Video", type=["mp4", "mov", "webm", "mkv"], key="ttt_up")
        url = st.text_input("Or public URL", placeholder="https://youtube.com/…", key="ttt_url")
        if st.button("Run VideoDB pipeline", type="primary", key="ttt_go"):
            key = _require_key(api_key)
            if not key:
                pass
            elif not up and not (url or "").strip():
                st.error("Upload a file or paste a URL.")
            else:
                status, bar = st.empty(), st.progress(0.0)
                tmp_path = None

                def on_status(m: str) -> None:
                    status.write(m)

                try:
                    if up is not None:
                        tmp_path = _write_tmp(up)
                        bar.progress(0.15)
                        result = analyze_board_video(key, file_path=tmp_path, on_status=on_status)
                    else:
                        bar.progress(0.15)
                        result = analyze_board_video(key, url=url.strip(), on_status=on_status)
                    bar.progress(0.85)
                    if result.get("stream_url"):
                        st.video(result["stream_url"])
                    with st.expander("Raw scene text"):
                        st.text(result.get("raw_text") or "")
                    board = result.get("board_guess")
                    if result.get("error") and not board:
                        st.error(result["error"])
                    elif board:
                        _render_board(board)
                        coach = best_move_for_board(board)
                        st.write(coach.reason)
                        if coach.move_index is not None:
                            row, col = divmod(coach.move_index, 3)
                            st.success(f"**{coach.player}** → row **{row}**, col **{col}**.")
                    bar.progress(1.0)
                except Exception as e:
                    st.exception(e)
                finally:
                    if tmp_path and Path(tmp_path).exists():
                        try:
                            Path(tmp_path).unlink()
                        except OSError:
                            pass

# --- Tab 2: RPS ---
with tab_rps:
    st.subheader("Single-label gesture → counter pick")
    st.markdown("**VideoDB:** same **`index_visuals`** path with a stricter **`GESTURE=`** line for rock/paper/scissors.")
    up = st.file_uploader("Video", type=["mp4", "mov", "webm", "mkv"], key="rps_up")
    url = st.text_input("Or public URL", key="rps_url")
    if st.button("Classify + suggest counter", type="primary", key="rps_go"):
        key = _require_key(api_key)
        if not key:
            pass
        elif not up and not (url or "").strip():
            st.error("Upload a file or paste a URL.")
        else:
            status, bar = st.empty(), st.progress(0.0)
            tmp_path = None

            def on_status(m: str) -> None:
                status.write(m)

            try:
                if up is not None:
                    tmp_path = _write_tmp(up)
                    bar.progress(0.15)
                    out = analyze_rps_video(key, file_path=tmp_path, on_status=on_status)
                else:
                    bar.progress(0.15)
                    out = analyze_rps_video(key, url=url.strip(), on_status=on_status)
                bar.progress(0.9)
                if out.get("stream_url"):
                    st.video(out["stream_url"])
                with st.expander("Raw scene text"):
                    st.text(out.get("raw_text") or "")
                if out.get("error"):
                    st.error(out["error"])
                else:
                    st.metric("Detected gesture", out.get("gesture", "?"))
                    st.success(out.get("summary", ""))
                bar.progress(1.0)
            except Exception as e:
                st.exception(e)
            finally:
                if tmp_path and Path(tmp_path).exists():
                    try:
                        Path(tmp_path).unlink()
                    except OSError:
                        pass

# --- Tab 3: moment search ---
with tab_moments:
    st.subheader("Index scenes, then semantic search")
    st.markdown(
        "**VideoDB:** `index_visuals` (general scene sentences) → **`search`** with `index_type=scene` → timestamped hits."
    )
    up = st.file_uploader("Video", type=["mp4", "mov", "webm", "mkv"], key="mom_up")
    url = st.text_input("Or public URL", key="mom_url")
    q = st.text_input(
        "Search query",
        value="person speaking or presenting slides",
        help="Natural language over the visual index.",
        key="mom_q",
    )
    if st.button("Index + search", type="primary", key="mom_go"):
        key = _require_key(api_key)
        if not key:
            pass
        elif not up and not (url or "").strip():
            st.error("Upload a file or paste a URL.")
        else:
            status, bar = st.empty(), st.progress(0.0)
            tmp_path = None

            def on_status(m: str) -> None:
                status.write(m)

            try:
                if up is not None:
                    tmp_path = _write_tmp(up)
                    bar.progress(0.12)
                    out = find_visual_moments(key, search_query=q, file_path=tmp_path, on_status=on_status)
                else:
                    bar.progress(0.12)
                    out = find_visual_moments(key, search_query=q, url=url.strip(), on_status=on_status)
                bar.progress(0.92)
                if out.get("stream_url"):
                    st.video(out["stream_url"])
                if out.get("error"):
                    st.error(out["error"])
                if out.get("search_error"):
                    st.warning(out["search_error"])
                shots = out.get("shots") or []
                st.subheader(f"Top matches ({len(shots)})")
                for i, sh in enumerate(shots, 1):
                    with st.expander(f"#{i}  {sh.get('start', '?')}s – {sh.get('end', '?')}s"):
                        st.write(sh.get("text") or "")
                        st.caption(f"score={sh.get('score')}")
                bar.progress(1.0)
            except Exception as e:
                st.exception(e)
            finally:
                if tmp_path and Path(tmp_path).exists():
                    try:
                        Path(tmp_path).unlink()
                    except OSError:
                        pass

# --- Tab 4: quick stream ---
with tab_stream:
    st.subheader("Ingest only → HLS-style stream")
    st.markdown("**VideoDB:** `upload` → `generate_stream()` — fastest way to prove keys + ingest.")
    up = st.file_uploader("Video", type=["mp4", "mov", "webm", "mkv"], key="qs_up")
    url = st.text_input("Or public URL (YouTube, direct file, …)", key="qs_url")
    if st.button("Get stream URL", type="primary", key="qs_go"):
        key = _require_key(api_key)
        if not key:
            pass
        elif not up and not (url or "").strip():
            st.error("Upload a file or paste a URL.")
        else:
            status = st.empty()
            tmp_path = None

            def on_status(m: str) -> None:
                status.write(m)

            try:
                if up is not None:
                    tmp_path = _write_tmp(up)
                    out = quick_stream(key, file_path=tmp_path, on_status=on_status)
                else:
                    out = quick_stream(key, url=url.strip(), on_status=on_status)
                su = out.get("stream_url")
                if su:
                    st.video(su)
                st.code(su or "(no stream_url)", language=None)
                if out.get("player_url"):
                    st.link_button("Open player URL", out["player_url"])
            except Exception as e:
                st.exception(e)
            finally:
                if tmp_path and Path(tmp_path).exists():
                    try:
                        Path(tmp_path).unlink()
                    except OSError:
                        pass

st.divider()
st.caption(
    "Never commit API keys. For mobile demos use `PORT=8505 STREAMLIT_ENTRY=gaming_coach/app.py ./scripts/start_with_cloudflare_tunnel.sh`."
)
