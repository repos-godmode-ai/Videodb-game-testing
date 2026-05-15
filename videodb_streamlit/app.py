"""
Streamlit UI: enter a VideoDB API key in the browser and verify it via REST.
"""

from __future__ import annotations

import os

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
    try:
        v = st.secrets.get("VIDEODB_API_KEY", "")
        if isinstance(v, str) and v.strip():
            return v.strip()
    except Exception:
        pass
    return os.environ.get("VIDEODB_API_KEY", "").strip()


st.set_page_config(page_title="VideoDB demo", layout="wide", initial_sidebar_state="collapsed")

st.title("VideoDB API check")
st.caption(
    "Paste your API key below and tap **Test connection**. "
    "[VideoDB console](https://console.videodb.io/)"
)

st.info(
    "**Privacy:** this page runs on whatever machine hosts Streamlit. "
    "Your key is used only to call VideoDB from that host and is not written into this repo."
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
        help="Paste from the console. Optional: set VIDEODB_API_KEY in .streamlit/secrets.toml on the server.",
    )

    submitted = st.form_submit_button("Test connection", type="primary", use_container_width=True)

if submitted:
    key = (api_key or "").strip()
    if not key:
        st.warning("Enter your API key first, then tap **Test connection** again.")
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
    "**Tunnel (phone):** run `scripts/start_with_cloudflare_tunnel.sh` on your computer."
)
