"""
Streamlit: tic-tac-toe coach using VideoDB visual indexing + minimax.

Run from repo root:
  PYTHONPATH=. python3 -m streamlit run gaming_coach/app.py
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

# Repo root on sys.path (package `gaming_coach`)
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import streamlit as st

from gaming_coach.ttt_logic import best_move_for_board, board_to_rows
from gaming_coach.videodb_ttt import analyze_board_video


def _load_api_key() -> str:
    try:
        v = st.secrets.get("VIDEODB_API_KEY", "")
        if isinstance(v, str) and v.strip():
            return v.strip()
    except Exception:
        pass
    return os.environ.get("VIDEODB_API_KEY", "").strip()


def _render_board(board: str) -> None:
    if len(board) != 9:
        st.write(board)
        return
    r0, r1, r2 = board_to_rows(board)
    for row in (r0, r1, r2):
        cols = st.columns(3)
        for j, ch in enumerate(row):
            display = "·" if ch == "." else ch
            if ch == "?":
                display = "?"
            cols[j].markdown(f"### {display}")


st.set_page_config(page_title="VideoDB · Tic-tac-toe coach", layout="wide")

st.title("VideoDB gaming coach — tic-tac-toe")
st.markdown(
    """
**Why tic-tac-toe?** Moves are fully discrete (nine cells), the board is easy for a vision model to read from a short clip, and **the best next move** is well-defined with **minimax** once the state is known. That matches “capture frames / scenes from video → infer position → predict next move” without hand-labeling thousands of chess positions.

**VideoDB features used**

- **Upload** (file or URL) into your collection  
- **`index_visuals`** — time-based frame sampling + a strict prompt so each segment describes the board  
- **`get_scene_index`** — read back indexed scene text (and optional **semantic search** as fallback)  
- Optional **stream / player** links for the uploaded clip  
"""
)

api_key = st.sidebar.text_input("VideoDB API key", value=_load_api_key(), type="password")
st.sidebar.markdown("[Console](https://console.videodb.io/) · [Docs](https://docs.videodb.io/)")

tab_video, tab_manual = st.tabs(["Analyze video", "Manual board (no VideoDB)"])

with tab_manual:
    st.subheader("Try minimax only")
    manual = st.text_input(
        "9 characters: . X O (row-major from top-left)",
        value=".........",
        max_chars=9,
        help="Example mid-game: X.O...O..",
    )
    if st.button("Compute best move", key="manual_go"):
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
            st.success(f"Play **{res.player}** at row **{row}**, column **{col}** (index **{res.move_index}**).")

with tab_video:
    st.subheader("1 · Record or upload")
    st.markdown(
        "Film the **board only** (steady, good light, whole 3×3 visible). "
        "Keep the clip **short (5–20 s)**. Avoid glare and motion blur."
    )
    up = st.file_uploader("Video file", type=["mp4", "mov", "webm", "mkv"])
    url = st.text_input("Or public video URL (optional)", placeholder="https://…")

    if st.button("2 · Run VideoDB (upload + visual index)", type="primary", key="vd_go"):
        if not api_key.strip():
            st.error("Add your VideoDB API key in the sidebar.")
        elif not up and not url.strip():
            st.error("Upload a file or paste a URL.")
        else:
            status = st.empty()
            bar = st.progress(0.0)

            def on_status(msg: str) -> None:
                status.write(msg)

            tmp_path = None
            try:
                if up is not None:
                    suf = Path(up.name).suffix or ".mp4"
                    fd, tmp_path = tempfile.mkstemp(suffix=suf)
                    os.write(fd, up.getbuffer().tobytes())
                    os.close(fd)
                    bar.progress(0.15)
                    result = analyze_board_video(
                        api_key.strip(),
                        file_path=tmp_path,
                        on_status=on_status,
                    )
                else:
                    bar.progress(0.15)
                    result = analyze_board_video(
                        api_key.strip(),
                        url=url.strip(),
                        on_status=on_status,
                    )
                bar.progress(0.85)

                if result.get("stream_url"):
                    st.video(result["stream_url"])

                with st.expander("Raw VideoDB scene text", expanded=False):
                    st.text(result.get("raw_text") or "")

                board = result.get("board_guess")
                if result.get("error") and not board:
                    st.error(result["error"])
                elif board:
                    st.subheader("3 · Parsed board")
                    _render_board(board)
                    coach = best_move_for_board(board)
                    st.subheader("4 · Best next move (optimal play)")
                    st.write(coach.reason)
                    if coach.move_index is not None:
                        row, col = divmod(coach.move_index, 3)
                        st.success(
                            f"**{coach.player}** should play at row **{row}**, column **{col}** (index **{coach.move_index}**)."
                        )
                    elif "?" in board:
                        st.warning("Model could not read every cell — try a clearer shot or the Manual tab.")
                bar.progress(1.0)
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
    "Keys stay in this Streamlit session / server only — never commit them. "
    "For phone access, use `scripts/start_with_cloudflare_tunnel.sh` from the repo README."
)
