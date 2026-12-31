"""Tests for CLI commands."""

import json

from typer.testing import CliRunner

from peer import config as peer_config
from peer.cli import app


def test_export_defaults_to_last_session_after_stop(tmp_path, monkeypatch):
    monkeypatch.setenv("PEER_DATA_DIR", str(tmp_path))
    monkeypatch.setattr(peer_config, "_config", None)
    runner = CliRunner()

    from peer.cli import get_db

    db = get_db()
    session = db.create_session(mode=1)
    db.end_session(session.id)

    out = tmp_path / "out.json"
    result = runner.invoke(app, ["export", "--output", str(out)])

    assert result.exit_code == 0, result.output
    assert json.loads(out.read_text())["session"]["id"] == session.id


def test_export_without_sessions_fails(tmp_path, monkeypatch):
    monkeypatch.setenv("PEER_DATA_DIR", str(tmp_path))
    monkeypatch.setattr(peer_config, "_config", None)

    result = CliRunner().invoke(app, ["export"])

    assert result.exit_code == 1
