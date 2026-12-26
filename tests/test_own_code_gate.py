"""The root `ruff.toml` of this repository (own-code-gate, design D-1 and D-2).

The settings are the rendered scaffold template plus the differences D-1 names; the added keys of
`[lint.per-file-ignores]` are the list of D-2, one tracked file each.
"""

from __future__ import annotations

import configparser
import re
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


# --- stage 2: the adversarial tester's probes ----------------------------------------------------

SCOPE = ("tools/", "skills/", "tests/")
MAGIC = (
    '"""A module."""\n\n\n'
    "def is_adult(age: int) -> bool:\n"
    '    """Say whether the age is adult."""\n'
    "    return age > 18\n"
)


def ruff_as_the_gate(name, text):
    """Ruff as `make check-own-code` runs it, from the root, on text standing at a path."""
    done = subprocess.run(
        [
            "ruff",
            "check",
            "--no-cache",
            "--output-format",
            "concise",
            "--stdin-filename",
            name,
            "-",
        ],
        cwd=ROOT,
        input=text,
        capture_output=True,
        text=True,
        timeout=120,
    )
    return done.returncode, done.stdout


def test_list_values_are_whole_rule_codes():
    """probe of D-2: a key names the codes its file fails, never a prefix, `ALL` or nothing."""
    table = root_settings()["lint"][LIST_TABLE]
    whole = re.compile(r"[A-Z]+\d{3,4}")

    assert [
        key
        for key in added_keys()
        if not table[key]
        or not all(isinstance(code, str) and whole.fullmatch(code) for code in table[key])
    ] == []


def test_list_keys_are_python_files_in_scope():
    """probe of D-2: a key outside the gate's paths or the excluded test data lists nothing."""
    excluded = tuple(f"{folder}/" for folder in ALLOWED["extend-exclude"])

    assert [
        key
        for key in added_keys()
        if not (key.endswith(".py") and key.startswith(SCOPE)) or key.startswith(excluded)
    ] == []


@needs_git
def test_no_other_settings_file_stands_in_scope():
    """probe of INV-1 (F-1, F-2): Ruff takes the nearest settings file, and `.ruff.toml` before
    `ruff.toml`; none is tracked beside the root file or under the gate's paths."""
    listing = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    )
    excluded = tuple(f"{folder}/" for folder in ALLOWED["extend-exclude"])
    nearer = [
        path
        for path in listing.stdout.splitlines()
        if path == ".ruff.toml"
        or path.startswith(SCOPE)
        and not path.startswith(excluded)
        and path.rpartition("/")[2] in ("ruff.toml", ".ruff.toml", "pyproject.toml")
    ]

    assert nearer == []


@needs_ruff
def test_a_new_file_in_scope_with_a_finding_fails():
    """probe of INV-1, create: a file the list does not name fails the gate's own command."""
    name = "tools/zz_not_listed_module.py"
    assert name not in root_settings()["lint"][LIST_TABLE]

    code, output = ruff_as_the_gate(name, MAGIC)

    assert code == 1
    assert f"{name}:6:" in output
    assert "PLR2004" in output


@needs_ruff
def test_a_listed_file_is_held_to_the_rules_it_is_not_listed_for():
    """probe of D-2 (DEC-3): a key silences its own codes for its file and no other rule."""
    table = root_settings()["lint"][LIST_TABLE]
    keys = [key for key in added_keys() if not key.startswith("tests/")]
    listed = [key for key in keys if "PLR2004" in table[key]][:3]
    unlisted = [key for key in keys if "PLR2004" not in table[key]][:3]
    assert listed
    assert unlisted

    assert [key for key in listed if ruff_as_the_gate(key, MAGIC)[0] != 0] == []
    assert [key for key in unlisted if "PLR2004" not in ruff_as_the_gate(key, MAGIC)[1]] == []


# --- the type settings (own-code-repository-tools, design D-11) ----------------------------------

TYPE_SETTINGS = ROOT / "mypy.ini"
TYPE_LIST_PREFIX = "mypy-tools."
TYPE_LIST_KEYS = {"disable_error_code"}
# The two sections D-11 plans, as data; every other section is the type list, one module each.
PLANNED_TYPE_SETTINGS = {
    "mypy": {
        "python_version": "3.10",
        "files": "tools",
        "mypy_path": ".",
        "explicit_package_bases": "True",
        "namespace_packages": "True",
        "strict": "True",
        "warn_unreachable": "True",
        "enable_error_code": "ignore-without-code, redundant-expr, truthy-bool, possibly-undefined",
    },
    "mypy-jsonschema,jsonschema.*,referencing,referencing.*,rpds,rpds.*": {
        "follow_imports": "skip",
        "ignore_missing_imports": "True",
    },
}


def type_settings():
    """{section: {key: value}} of the root type settings."""
    parser = configparser.ConfigParser(interpolation=None)
    parser.read_string(TYPE_SETTINGS.read_text(encoding="utf-8"))
    return {name: dict(parser[name]) for name in parser.sections()}


def lists_a_tracked_module(name, section, tracked):
    """True for `[mypy-tools.<module>]` of a tracked file that holds only the codes it fails."""
    if not name.startswith(TYPE_LIST_PREFIX) or "*" in name or "," in name:
        return False
    path = name.removeprefix("mypy-").replace(".", "/")
    if f"{path}.py" not in tracked and f"{path}/__init__.py" not in tracked:
        return False
    return section.keys() == TYPE_LIST_KEYS and all(
        value.strip() and "*" not in value for value in section.values()
    )


@needs_git
def test_type_settings_are_the_planned_ones():
    listing = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    )
    tracked = set(listing.stdout.splitlines())
    settings = type_settings()

    assert {name: settings.get(name) for name in PLANNED_TYPE_SETTINGS} == PLANNED_TYPE_SETTINGS
    assert [
        name
        for name, section in settings.items()
        if name not in PLANNED_TYPE_SETTINGS and not lists_a_tracked_module(name, section, tracked)
    ] == []
