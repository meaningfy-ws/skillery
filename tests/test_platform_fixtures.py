"""The round-trip fixture client must reach the loopback instances directly, never through a proxy."""

import importlib.util
import urllib.request
from pathlib import Path

import pytest


def load_fixtures():
    source = Path(__file__).parent / "platform" / "fixtures.py"
    spec = importlib.util.spec_from_file_location("platform_fixtures", source)
    fixtures = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fixtures)
    return fixtures


def test_client_ignores_the_machine_proxy(monkeypatch):
    for name in ("http_proxy", "https_proxy"):
        monkeypatch.setenv(name, "http://proxy.invalid:3128")

    handlers = load_fixtures().Client("a", "nocodb").opener.handlers

    assert not [h for h in handlers if isinstance(h, urllib.request.ProxyHandler) and h.proxies]


def test_the_state_file_is_never_inside_the_repository(monkeypatch):
    monkeypatch.setenv("PLATFORM_STATE", str(Path(__file__).parent / "state.json"))

    with pytest.raises(SystemExit, match="outside the repository"):
        load_fixtures().write_state({})


def test_the_state_file_replaces_what_was_there_with_mode_0600(monkeypatch, tmp_path):
    other = tmp_path / "other"
    other.write_text("kept")
    state = tmp_path / "state.json"
    state.symlink_to(other)
    monkeypatch.setenv("PLATFORM_STATE", str(state))

    load_fixtures().write_state({"a": 1})

    assert not state.is_symlink()
    assert other.read_text() == "kept"
    assert state.stat().st_mode & 0o777 == 0o600


def test_a_short_secret_is_refused(monkeypatch):
    monkeypatch.setenv("PLATFORM_SECRET", "short")

    with pytest.raises(SystemExit, match="16"):
        load_fixtures().password()
