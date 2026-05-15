"""
Minimal Streamlit UI to verify a VideoDB API key against the public REST API.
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
        r = requests.get(url, headers=headers(api_key), timeout=30)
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


st.set_page_config(page_title="VideoDB", layout="centered")

st.title("VideoDB")
st.caption("Simple API check — account info and collections · [VideoDB console](https://console.videodb.io/)")

default_key = load_default_key()
api_key = st.text_input(
    "API key",
    value=default_key,
    type="password",
    help="Paste your key here, or set VIDEODB_API_KEY in .streamlit/secrets.toml (see secrets.toml.example).",
)

if st.button("Test connection", type="primary"):
    if not api_key:
        st.warning("Enter your API key first.")
    else:
        status_u, user_body = get_json("/user", api_key)
        status_c, coll_body = get_json("/collection", api_key)

        st.subheader("Results")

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
    "Docs: [docs.videodb.io](https://docs.videodb.io/) · "
    "Do **not** commit real keys; use `.streamlit/secrets.toml` locally (gitignored)."
)
