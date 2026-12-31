"""Tests for active window lookup."""

import pytest

from peer.logger import window as window_mod
from peer.logger.window import WindowLogger

pytestmark = pytest.mark.skipif(not window_mod.MACOS_AVAILABLE, reason="macOS only")


def make_logger(monkeypatch, windows, cached):
    monkeypatch.setattr(window_mod, "CGWindowListCopyWindowInfo", lambda *_: windows)
    logger = WindowLogger(on_event=lambda _: None)
    logger._current_window = cached
    return logger


def test_frontmost_window_sees_focus_change_before_next_poll(monkeypatch):
    cached = {"app": "TextEdit", "title": "notes", "url": None}
    windows = [
        {"kCGWindowLayer": 25, "kCGWindowOwnerName": "Dock"},
        {"kCGWindowLayer": 0, "kCGWindowOwnerName": "Keychain Access", "kCGWindowName": "Password"},
    ]
    logger = make_logger(monkeypatch, windows, cached)

    assert logger.get_frontmost_window()["title"] == "Password"


def test_frontmost_window_reuses_cached_poll_when_unchanged(monkeypatch):
    cached = {"app": "Safari", "title": "Docs", "url": "https://example.com"}
    windows = [{"kCGWindowLayer": 0, "kCGWindowOwnerName": "Safari", "kCGWindowName": "Docs"}]
    logger = make_logger(monkeypatch, windows, cached)

    assert logger.get_frontmost_window() is cached
