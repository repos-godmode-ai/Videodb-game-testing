"""
Resolve VideoDB API keys the same way as **VideoDB Skills** and the **videodb** Python SDK.

- Skills + SDK default env: ``VIDEO_DB_API_KEY`` (see https://github.com/video-db/skills )
- ``videodb.connect()`` with no args reads ``VIDEO_DB_API_KEY`` only.
- We also accept ``VIDEODB_API_KEY`` for older docs / examples.
"""

from __future__ import annotations

import os
from typing import Any, Callable, Optional

_ENV_NAMES = ("VIDEO_DB_API_KEY", "VIDEODB_API_KEY")


def load_dotenv_if_available() -> None:
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except ImportError:
        pass


def resolve_api_key(
    *,
    explicit: str = "",
    secrets_get: Optional[Callable[[str], Any]] = None,
) -> str:
    """
    Return the first non-empty key from:
    1) ``explicit`` (e.g. sidebar paste)
    2) Streamlit secrets (``VIDEO_DB_API_KEY`` then ``VIDEODB_API_KEY``) if ``secrets_get`` is set
    3) Environment variables in the same order
    """
    if (explicit or "").strip():
        return explicit.strip()

    if secrets_get is not None:
        for name in _ENV_NAMES:
            try:
                v = secrets_get(name)
                if isinstance(v, str) and v.strip():
                    return v.strip()
            except Exception:
                continue

    for name in _ENV_NAMES:
        v = os.environ.get(name, "").strip()
        if v:
            return v
    return ""
