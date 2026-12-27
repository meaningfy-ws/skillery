"""The present behaviour of external_sources.py on the lines no other test runs (design D-3)."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/project-setup/assets/templates/quality/external_sources.py"


def load_script():
    spec = importlib.util.spec_from_file_location("external_sources", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_download_archive_returns_the_bytes_behind_the_url(tmp_path):
    source = tmp_path / "archive.tar.gz"
    source.write_bytes(b"\x1f\x8b pinned bytes")

    assert load_script().download_archive(source.as_uri()) == b"\x1f\x8b pinned bytes"
