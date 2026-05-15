import os

import pytest

from videodb_env import resolve_api_key


def test_resolve_explicit_wins():
    assert resolve_api_key(explicit=" sk-test ") == "sk-test"


def test_resolve_env_video_db(monkeypatch):
    monkeypatch.delenv("VIDEODB_API_KEY", raising=False)
    monkeypatch.setenv("VIDEO_DB_API_KEY", "sk-from-video-db")
    assert resolve_api_key() == "sk-from-video-db"


def test_resolve_env_legacy(monkeypatch):
    monkeypatch.delenv("VIDEO_DB_API_KEY", raising=False)
    monkeypatch.setenv("VIDEODB_API_KEY", "sk-legacy")
    assert resolve_api_key() == "sk-legacy"


def test_video_db_preferred_over_legacy(monkeypatch):
    monkeypatch.setenv("VIDEO_DB_API_KEY", "sk-a")
    monkeypatch.setenv("VIDEODB_API_KEY", "sk-b")
    assert resolve_api_key() == "sk-a"
