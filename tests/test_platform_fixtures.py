"""The round-trip fixture client must reach the loopback instances directly, never through a proxy."""

import importlib.util
import urllib.request
from pathlib import Path


def test_client_ignores_the_machine_proxy(monkeypatch):
    for name in ("http_proxy", "https_proxy"):
        monkeypatch.setenv(name, "http://proxy.invalid:3128")
    source = Path(__file__).parent / "platform" / "fixtures.py"
    spec = importlib.util.spec_from_file_location("platform_fixtures", source)
    fixtures = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fixtures)

    handlers = fixtures.Client("a", "nocodb").opener.handlers

    assert not [h for h in handlers if isinstance(h, urllib.request.ProxyHandler) and h.proxies]
