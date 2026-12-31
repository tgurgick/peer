"""Tests for keyboard event aggregation."""

from pynput.keyboard import KeyCode

from peer.logger.keyboard import CommandEvent, KeyboardLogger, TextEvent


class _FakeListener:
    def __init__(self, modifiers=frozenset()):
        self.event_modifiers = modifiers


def make_logger(events, window):
    logger = KeyboardLogger(on_event=events.append, get_active_window=lambda: window)
    logger._running = True
    return logger


def type_text(logger, text):
    for ch in text:
        logger._on_press(KeyCode.from_char(ch))


def test_text_event_keeps_window_from_when_typing_started():
    events, window = [], {"app": "TextEdit", "title": "notes"}
    logger = make_logger(events, window)

    type_text(logger, "hi")
    window = {"app": "Finder", "title": ""}
    logger.get_active_window = lambda: window
    type_text(logger, "yo")
    logger.stop()

    assert [(e.text, e.window["app"]) for e in events] == [("hi", "TextEdit"), ("yo", "Finder")]


def test_command_detected_from_event_flags_without_modifier_press():
    events = []
    logger = make_logger(events, {"app": "TextEdit"})
    logger._listener = _FakeListener(frozenset({"cmd"}))

    logger._on_press(KeyCode.from_char("s"))
    logger._listener = None

    assert len(events) == 1
    assert isinstance(events[0], CommandEvent)
    assert (events[0].key, events[0].modifiers) == ("s", ["cmd"])


def test_tracked_modifier_press_makes_command():
    events = []
    logger = make_logger(events, {"app": "TextEdit"})

    logger._current_modifiers.add("ctrl")
    logger._on_press(KeyCode.from_char("c"))

    assert isinstance(events[0], CommandEvent)
    assert events[0].modifiers == ["ctrl"]
    assert not any(isinstance(e, TextEvent) for e in events)
