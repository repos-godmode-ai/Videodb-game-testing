"""
Streamlit UI: enter a VideoDB API key in the browser and verify it via REST.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from videodb_env import load_dotenv_if_available, resolve_api_key

load_dotenv_if_available()

import requests
import streamlit as st

API_BASE = "https://api.videodb.io"


def headers(api_key: str) -> dict[str, str]:
    return {"x-access-token": api_key.strip()}


def get_json(path: str, api_key: str) -> tuple[int, dict | list | str]:
    url = f"{API_BASE}{path}"
    try:
        r = requests.get(url, headers=headers(api_key), timeout=45)
    except requests.RequestException as e:
        return 0, {"error": str(e)}
    try:
        body: dict | list = r.json()
    except ValueError:
        body = r.text
    return r.status_code, body


def load_default_key() -> str:
    return resolve_api_key(secrets_get=st.secrets.get)


st.set_page_config(page_title="VideoDB demo", layout="wide", initial_sidebar_state="collapsed")

st.title("VideoDB API check")
st.caption(
    "Paste your key or use **VIDEO_DB_API_KEY** in `.env` / shell (same as "
    "[VideoDB Skills](https://github.com/video-db/skills) and `videodb.connect()`). "
    "[Console](https://console.videodb.io/) · [Docs](https://docs.videodb.io/)"
)

st.info(
    "**Agent setup:** `npx skills add video-db/skills` then `/videodb setup` (Claude Code) or ask your agent to set up VideoDB. "
    "Keys from [console.videodb.io](https://console.videodb.io/) use env name **`VIDEO_DB_API_KEY`**."
)

default_key = load_default_key()

with st.form("videodb_key_form", clear_on_submit=False):
    st.subheader("1 · API key")
    show_key = st.checkbox("Show key while typing (easier on phone)", value=False)
    api_key = st.text_input(
        "VideoDB API key (`sk-…`)",
        value=default_key,
        type="default" if show_key else "password",
        placeholder="sk-…",
        help="Optional if VIDEO_DB_API_KEY or VIDEODB_API_KEY is set in the environment or .streamlit/secrets.toml.",
    )

    submitted = st.form_submit_button("Test connection", type="primary", use_container_width=True)

if submitted:
    key = resolve_api_key(explicit=api_key, secrets_get=st.secrets.get)
    if not key:
        st.warning(
            "Enter your API key above, or set **VIDEO_DB_API_KEY** (recommended) or **VIDEODB_API_KEY** "
            "in your environment / `.env` / `.streamlit/secrets.toml`."
        )
    else:
        with st.spinner("Calling VideoDB…"):
            status_u, user_body = get_json("/user", key)
            status_c, coll_body = get_json("/collection", key)

        st.subheader("2 · Results")

        c1, c2 = st.columns(2)
        with c1:
            st.metric("GET /user", f"HTTP {status_u}")
        with c2:
            st.metric("GET /collection", f"HTTP {status_c}")

        if status_u == 200 and isinstance(user_body, dict) and user_body.get("success"):
            data = user_body.get("data") or {}
            st.success("API key is valid.")
            st.write("**Account**")
            st.json(data)
        elif status_u == 401:
            st.error("Invalid or missing API key (401 on /user).")
            st.json(user_body if isinstance(user_body, (dict, list)) else {"raw": user_body})
        else:
            st.warning("Unexpected /user response — full body below.")
            st.json(user_body if isinstance(user_body, (dict, list)) else {"raw": user_body})

        st.write("**Collections**")
        st.json(coll_body if isinstance(coll_body, (dict, list)) else {"raw": coll_body})

st.divider()
st.markdown(
    "**Docs:** [docs.videodb.io](https://docs.videodb.io/) · "
    "**Skills:** [github.com/video-db/skills](https://github.com/video-db/skills) · "
    "Do **not** commit real keys; use `.streamlit/secrets.toml` locally (gitignored)."
)
