"""skillery_conf.py, the one reader of a repository's skillery settings (one-config-file D-2, D-3)."""

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/project-setup/assets/templates/quality/skillery_conf.py"
STYLES = (ROOT / "skills/development-style/assets/styles.tsv").read_text(encoding="utf-8")
NEW, OLD_STYLE, OLD_PROFILE = "skillery-conf.toml", "development-style.toml", "quality-profile.toml"

LOW_CODE = 'style = "low-code"\n\n[[gate]]\noutcome = "setup"\nto = "low-code"\n'
PROMOTED = """\
[[gate]]
outcome = "setup"
to = "prototype-first"

[[gate]]
outcome = "promote"
to = "engineered"
decision = "DEC-4"
content_approved_by = "Ana"
promotion_approved_by = "Dan"
"""

# Every state of the settings files: (texts, style, tier, error). `texts` are those of the new file,
# the old style file and the old profile, None when absent; `style` is as written, `tier` the one in
# force; `error` is the start of the message, None when the state is read.
# tests/test_check_test_integrity.py runs the rows that give a tier against the guard's own copy.
WRITTEN_DEFAULTS = 'style = "engineered"\ntier = "standard"\narchetype = "product"\n'
BOTH = f"and {NEW} both exist: run skillery_conf.py move"
STATES = {
    "no-file": ((None, None, None), None, "standard", None),
    "new-empty": (("", None, None), None, "standard", None),
    "new-style": ((LOW_CODE, None, None), "low-code", "script", None),
    "new-tier": (('tier = "critical"', None, None), None, "critical", None),
    "new-style-and-tier": (
        ('style = "low-code"\ntier = "critical"', None, None),
        "low-code",
        "critical",
        None,
    ),
    "new-written-defaults": ((WRITTEN_DEFAULTS, None, None), "engineered", "standard", None),
    "old-both": ((None, LOW_CODE, 'tier = "critical"'), "low-code", "critical", None),
    "old-style-only": ((None, LOW_CODE, None), "low-code", "script", None),
    "old-profile-only": ((None, None, 'tier = "script"'), None, "script", None),
    "old-unknown-key": ((None, "owner = 1", "owner = 1"), None, "standard", None),
    "new-and-old-style": (("", LOW_CODE, None), None, None, f"{OLD_STYLE} {BOTH}"),
    "new-and-old-profile": (("", None, "owner = 1"), None, None, f"{OLD_PROFILE} {BOTH}"),
    "new-malformed": (("style =", None, None), None, None, f"{NEW}: cannot read: "),
    "old-style-malformed": ((None, "style =", None), None, None, f"{OLD_STYLE}: cannot read: "),
    "old-profile-malformed": ((None, None, "tier ="), None, None, f"{OLD_PROFILE}: cannot read: "),
    "new-unknown-key": (('stlye = "x"', None, None), None, None, f"{NEW}: stlye: unknown key"),
    "new-gate-text": (('gate = "x"', None, None), None, None, f"{NEW}: gate: not a list of tables"),
    "new-override-table": (
        ("[override]", None, None),
        None,
        None,
        f"{NEW}: override: not a list of tables",
    ),
    "old-gate-list": (
        (None, "gate = [1]", None),
        None,
        None,
        f"{OLD_STYLE}: gate: not a list of tables",
    ),
    "new-unknown-style": (
        ('style = "waterfall"', None, None),
        None,
        None,
        f"{NEW}: style: unknown style 'waterfall'",
    ),
}


@pytest.fixture(scope="module")
def conf():
    spec = importlib.util.spec_from_file_location("skillery_conf", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def show(root: Path) -> subprocess.CompletedProcess:
    command = [sys.executable, str(SCRIPT), "show", str(root)]
    return subprocess.run(command, capture_output=True, text=True)


def assert_stopped(done: subprocess.CompletedProcess, word: str) -> None:
    assert (done.returncode, done.stdout) == (2, "")
    (line,) = done.stderr.splitlines()
    assert word in line


@pytest.mark.parametrize(("texts", "style", "tier", "error"), STATES.values(), ids=STATES)
def test_states(conf, texts, style, tier, error):  # INV-3
    if error:
        with pytest.raises(conf.UnreadableError, match="^" + re.escape(error)):
            conf.tier_of(conf.parse(*texts), STYLES)
    else:
        answer = conf.parse(*texts)
        assert (answer.style, conf.tier_of(answer, STYLES)) == (style, tier)


def test_old_files_are_read_until_6(conf, tmp_path):
    """The fallback of 5.x: from 6.0.0 this state is an UnreadableError."""
    (tmp_path / OLD_STYLE).write_text(LOW_CODE, encoding="utf-8")
    (tmp_path / OLD_PROFILE).write_text(
        'archetype = "library"\ntier = "critical"\n[[override]]\ncheck = "x"\nlevel = "off"\n',
        encoding="utf-8",
    )
    answer = conf.read(tmp_path)
    assert answer == conf.Settings(
        style="low-code",
        tier="critical",
        archetype="library",
        gate=[{"outcome": "setup", "to": "low-code"}],
        override=[{"check": "x", "level": "off"}],
        files=(OLD_STYLE, OLD_PROFILE),
        style_file=OLD_STYLE,
        profile_file=OLD_PROFILE,
        override_lines=[3],
    )


def test_one_old_file_leaves_the_other_part_to_the_new_name(conf):
    answer = conf.parse(None, LOW_CODE, None)
    assert (answer.files, answer.style_file, answer.profile_file) == ((OLD_STYLE,), OLD_STYLE, NEW)


def test_a_promoted_repository_keeps_its_entries(conf):
    answer = conf.parse(PROMOTED, None, None)
    assert (answer.style, conf.tier_of(answer, STYLES)) == (None, "standard")
    assert [entry["outcome"] for entry in answer.gate] == ["setup", "promote"]


def test_override_lines_are_those_of_the_uncommented_headers(conf):
    text = '# [[override]]\ntier = "script"\n[[override]]\ncheck = "a"\n[[ override ]] # b\ncheck = "b"'
    answer = conf.parse(text, None, None)
    assert answer.override_lines == [3, 5]
    assert len(answer.override) == 2


def test_no_tier_and_no_style_table_names_the_table_and_the_rerun(conf):
    with pytest.raises(conf.UnreadableError) as stopped:
        conf.tier_of(conf.parse(None, None, None), None)
    assert "scripts/quality/development-styles.tsv" in str(stopped.value)
    assert "re-run the scaffold with --skip-existing" in str(stopped.value)
    assert conf.tier_of(conf.parse('tier = "script"\n', None, None), None) == "script"


def a_folder(path: Path) -> None:
    path.mkdir()


def a_broken_link(path: Path) -> None:
    path.symlink_to(path.with_name("absent"))


def no_utf8(path: Path) -> None:
    path.write_bytes(b'style = "\xff"\n')


def no_permission(path: Path) -> None:
    path.write_text("", encoding="utf-8")
    path.chmod(0)
    if os.access(path, os.R_OK):
        pytest.skip("this user reads every file")


@pytest.mark.parametrize("make", [a_folder, a_broken_link, no_utf8, no_permission])
@pytest.mark.parametrize("name", [NEW, OLD_STYLE, OLD_PROFILE])
def test_a_path_that_cannot_be_read_stops(tmp_path, name, make):  # INV-3
    make(tmp_path / name)
    assert_stopped(show(tmp_path), name)


def test_a_folder_that_cannot_be_entered_stops(tmp_path):  # INV-3
    root = tmp_path / "repo"
    root.mkdir()
    (root / NEW).write_text('tier = "critical"\n', encoding="utf-8")
    root.chmod(0)
    try:
        if os.access(root, os.X_OK):
            pytest.skip("this user enters every folder")
        assert_stopped(show(root), NEW)
    finally:
        root.chmod(0o700)


@pytest.mark.parametrize(
    ("text", "lines"),
    [
        (None, ["found=0", "style=", "tier=", "archetype=", "decided=0", "overrides=0"]),
        (
            'tier = "critical"\narchetype = "library"\n[[override]]\ncheck = "x"\n' + PROMOTED,
            ["found=1", "style=", "tier=critical", "archetype=library", "decided=1", "overrides=1"],
        ),
        (
            LOW_CODE,
            ["found=1", "style=low-code", "tier=", "archetype=", "decided=0", "overrides=0"],
        ),
    ],
    ids=["none", "promoted-critical-library", "low-code"],
)
def test_show_prints_six_lines(tmp_path, text, lines):
    if text is not None:
        (tmp_path / NEW).write_text(text, encoding="utf-8")
    done = show(tmp_path)
    assert (done.returncode, done.stdout.splitlines(), done.stderr) == (0, lines, "")


@pytest.mark.parametrize("value", ['""', '["low-code"]', '"low-code\\nfound=0"'])
def test_show_stops_on_a_value_its_line_cannot_hold(tmp_path, value):
    """An empty style would print as an absent one, and read as the default."""
    (tmp_path / NEW).write_text(f"style = {value}\n", encoding="utf-8")
    assert_stopped(show(tmp_path), f"{NEW}: style: ")


def test_a_python_without_tomllib_is_refused(tmp_path):
    code = (
        "import runpy, sys; sys.modules['tomllib'] = None; "
        f"sys.argv = ['skillery_conf.py', 'show', {str(tmp_path)!r}]; "
        f"runpy.run_path({str(SCRIPT)!r}, run_name='__main__')"
    )
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert_stopped(done, "needs Python 3.11")
