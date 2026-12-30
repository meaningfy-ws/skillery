"""conformance-and-drift 2.1: the setup manifest is generated, fresh and well-shaped."""

import json
from pathlib import Path

from tools import setup_manifest

ROOT = Path(__file__).resolve().parent.parent


def test_manifest_is_fresh() -> None:  # INV-5
    stored = (ROOT / setup_manifest.MANIFEST).read_bytes()
    assert stored == setup_manifest.render(ROOT), "run `make bundles`"


def test_manifest_keys_and_exclusions() -> None:
    data = json.loads((ROOT / setup_manifest.MANIFEST).read_text(encoding="utf-8"))
    assert set(data) == {
        "version",
        "quality_version",
        "template_version",
        "openspec_version",
        "files",
        "scripts",
    }
    assert data["version"] == (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    assert set(data["files"]) == {"doc-only"} | {
        f"{a}/{t}" for a in ("product", "library") for t in ("script", "standard", "critical")
    }
    for key, paths in data["files"].items():
        assert paths == sorted(paths)
        assert "Makefile" in paths
        settings = {"skillery-conf.toml", "development-style.toml", "quality-profile.toml"}
        assert not settings & set(paths), key
        assert not [p for p in paths if p.split("/")[0] in ("pkg", "tests")]
    assert data["scripts"]
    assert all(p.startswith("scripts/quality/") for p in data["scripts"])
    assert all(len(h) == 64 for h in data["scripts"].values())
    assert "scripts/quality/check_profile.py" in data["scripts"]
