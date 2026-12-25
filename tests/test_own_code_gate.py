"""The root `ruff.toml` of this repository (own-code-gate, design D-1 and D-2).

The settings are the rendered scaffold template plus the differences D-1 names; the added keys of
`[lint.per-file-ignores]` are the list of D-2, one tracked file each.
"""

from __future__ import annotations

import shutil
import subprocess

import pytest
import tomllib

from tests.test_quality import ROOT, RUFF_TMPL, needs_ruff, render_placeholders

SETTINGS = ROOT / "ruff.toml"
LIST_TABLE = "per-file-ignores"
# The differences D-1 allows besides the list: top-level keys and their one value.
ALLOWED = {
    "target-version": "py310",
    "extend-exclude": ["tests/fixtures", "tests/scenarios"],
}

needs_git = pytest.mark.skipif(shutil.which("git") is None, reason="git not on PATH")


def template_settings():
    return tomllib.loads(render_placeholders(RUFF_TMPL.read_text(encoding="utf-8")))


def root_settings():
    return tomllib.loads(SETTINGS.read_text(encoding="utf-8"))


def differences(expected, actual, prefix=""):
    """The dotted keys whose value differs between two parsed TOML tables."""
    found = []
    for key in sorted(expected.keys() | actual.keys()):
        name = f"{prefix}{key}"
        left, right = expected.get(key), actual.get(key)
        if isinstance(left, dict) and isinstance(right, dict):
            found += differences(left, right, f"{name}.")
        elif left != right:
            found.append(name)
    return found


def added_keys():
    """The keys of the list: those the root file has and the template has not."""
    template = template_settings()["lint"][LIST_TABLE]
    return [key for key in root_settings()["lint"][LIST_TABLE] if key not in template]


def test_settings_are_the_template():
    expected, actual = template_settings(), root_settings()
    expected.update(ALLOWED)
    for key in added_keys():
        del actual["lint"][LIST_TABLE][key]

    assert differences(expected, actual) == []


def ruff_check(path):
    """Ruff with the root settings on one file: (exit code, one line per finding)."""
    done = subprocess.run(
        [
            "ruff",
            "check",
            "--config",
            str(SETTINGS),
            "--no-cache",
            "--output-format",
            "concise",
            str(path),
        ],
        capture_output=True,
        text=True,
        timeout=120,
    )
    return done.returncode, done.stdout


@needs_ruff
def test_an_unlisted_finding_fails(tmp_path):
    clean = (
        '"""A module."""\n\n\n'
        "def is_adult(age: int) -> bool:\n"
        '    """Say whether the age is adult."""\n'
        "    return age > 0\n"
    )
    target = tmp_path / "clean_module.py"
    target.write_text(clean, encoding="utf-8")
    assert ruff_check(target) == (0, "All checks passed!\n")

    target.write_text(clean.replace("age > 0", "age > 18"), encoding="utf-8")
    code, output = ruff_check(target)

    assert code == 1
    assert f"{target.name}:6:" in output
    assert "PLR2004" in output


@needs_git
def test_list_keys_are_tracked_files():
    listing = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    )
    tracked = set(listing.stdout.splitlines())

    assert [key for key in added_keys() if "*" in key or key not in tracked] == []
