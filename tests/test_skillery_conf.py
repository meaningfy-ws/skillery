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
ABOVE = "move it above the first table"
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
    "new-tier-in-an-override": (
        ('[[override]]\ncheck = "x"\ntier = "critical"', None, None),
        None,
        None,
        f"{NEW}: tier: inside a [[override]] table: {ABOVE}",
    ),
    "new-style-in-the-last-gate": (
        ('tier = "script"\n' + PROMOTED + 'style = "low-code"', None, None),
        None,
        None,
        f"{NEW}: style: inside a [[gate]] table: {ABOVE}",
    ),
    "old-archetype-in-an-override": (
        (None, None, 'tier = "script"\n[[override]]\narchetype = "library"'),
        None,
        None,
        f"{OLD_PROFILE}: archetype: inside a [[override]] table: {ABOVE}",
    ),
    "old-tier-in-a-gate": (
        (None, LOW_CODE + 'tier = "critical"', None),
        None,
        None,
        f"{OLD_STYLE}: tier: inside a [[gate]] table: {ABOVE}",
    ),
    "old-tier-in-a-gate-beside-a-profile": (
        (None, LOW_CODE + 'tier = "script"', 'tier = "critical"'),
        "low-code",
        "critical",
        None,
    ),
    "new-tier-above-and-inside": (
        ('tier = "critical"\n[[gate]]\ntier = "script"', None, None),
        None,
        "critical",
        None,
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


def test_old_files_are_read(conf, tmp_path):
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


def test_no_tier_and_no_style_table_names_the_table_and_its_source(conf):
    with pytest.raises(conf.UnreadableError) as stopped:
        conf.tier_of(conf.parse(None, None, None), None)
    assert "scripts/quality/development-styles.tsv" in str(stopped.value)
    assert "copy assets/styles.tsv of the skill development-style there" in str(stopped.value)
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


@pytest.mark.parametrize(
    "value", ["9" * 5000, "[" * 50_000 + "]" * 50_000], ids=["huge-integer", "deep-nesting"]
)
def test_a_value_the_parser_gives_up_on_stops(tmp_path, value):
    (tmp_path / NEW).write_text(f"tier = {value}\n", encoding="utf-8")
    assert_stopped(show(tmp_path), f"{NEW}: cannot read: ")


SETUP = (
    'style = "engineered"\n\n[[gate]]\noutcome = "setup"\nto = "engineered"\ndate = "2026-01-05"\n'
)
SECOND_ENTRY = """
[[gate]]
outcome = "adopt"
to = "low-code"
decision = "DEC-7"
"""
OVERRIDE = '[[override]]\ncheck = "mutation"\nlevel = "advisory"\ndecision = "DEC-2"\n'
CRITICAL_LIBRARY = 'archetype = "library"\ntier = "critical"\n'
DEFAULT_PROFILE = 'archetype = "product"\ntier = "standard"\n'
# The four repositories of inputs/failure-case.md: (old style file, old profile, keys after the move)
FOUR = {
    "low-code": (LOW_CODE + SECOND_ENTRY, 'archetype = "product"\ntier = "script"\n', "low-code"),
    "critical-library": (SETUP, CRITICAL_LIBRARY + OVERRIDE, None),
    "script-product": (SETUP, 'archetype = "product"\ntier = "script"\n' + OVERRIDE, None),
    "default": (SETUP, DEFAULT_PROFILE, None),
}


def repository(root: Path, *texts: str | None) -> Path:
    """A repository with the style table and the given new file, old style file and old profile."""
    (root / "scripts/quality").mkdir(parents=True)
    (root / "scripts/quality/development-styles.tsv").write_text(STYLES, encoding="utf-8")
    for name, text in zip((NEW, OLD_STYLE, OLD_PROFILE), texts, strict=True):
        if text is not None:
            (root / name).write_bytes(text.encode())
    return root


def settings_files(root: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in root.iterdir() if path.is_file()}


def move(root: Path) -> subprocess.CompletedProcess:
    command = [sys.executable, str(SCRIPT), "move", str(root)]
    return subprocess.run(command, capture_output=True, text=True)


def assert_nothing_changed(root: Path, word: str) -> None:
    before = settings_files(root)
    assert_stopped(move(root), word)
    assert settings_files(root) == before


def test_move_leaves_three_files_where_eight_were(conf, tmp_path):  # INV-1, INV-2
    left = []
    for name, (style, profile, written_style) in FOUR.items():
        root = repository(tmp_path / name, None, style, profile)
        before = conf.read(root)
        done = move(root)
        assert (done.returncode, done.stderr) == (0, "")
        after = conf.read(root)
        assert after.style == written_style
        assert conf.tier_of(after, STYLES) == before.tier
        assert (after.archetype or "product", after.override) == (before.archetype, before.override)
        left += settings_files(root)
    assert left == [NEW] * 3
    low_code = (tmp_path / "low-code" / NEW).read_text(encoding="utf-8")
    assert "tier" not in low_code
    assert low_code.count("[[gate]]") == 2


def test_move_prints_each_file_and_the_line_to_correct(tmp_path):
    root = repository(tmp_path / "repo", None, LOW_CODE, DEFAULT_PROFILE)
    agents = f"# Notes\n- **Development style:** low-code ({OLD_STYLE}): load it.\n"
    (root / "AGENTS.md").write_text(agents, encoding="utf-8")
    done = subprocess.run([sys.executable, str(SCRIPT), "move"], cwd=root, capture_output=True)
    assert done.stdout.decode().splitlines() == [
        f"written: {NEW}",
        f"deleted: {OLD_STYLE}",
        f"deleted: {OLD_PROFILE}",
        f"AGENTS.md:2: name {NEW} here: - **Development style:** low-code ({OLD_STYLE}): load it.",
    ]
    assert (root / "AGENTS.md").read_text(encoding="utf-8") == agents


def test_move_says_why_it_writes_no_file(tmp_path):
    """Two files deleted and none written, with no reason given, read as a loss."""
    root = repository(tmp_path / "repo", None, SETUP, DEFAULT_PROFILE)
    done = move(root)
    assert (done.returncode, done.stdout.splitlines()) == (
        0,
        [
            f"deleted: {OLD_STYLE}",
            f"deleted: {OLD_PROFILE}",
            f"not written: {NEW}: every setting is its default, so none is needed",
        ],
    )
    assert not (root / NEW).exists()


def test_move_names_each_comment_it_leaves_out(tmp_path):
    """Above the first table, beside a key, and below the header of the setup entry it drops."""
    style = "# agreed with Ana\r\n" + SETUP.replace("\n", "\r\n") + "# set up by hand\r\n"
    profile = 'tier = "critical" # the client asks\n\n' + OVERRIDE + "# until May\n"
    root = repository(tmp_path / "repo", None, style, profile)
    done = move(root)
    assert (done.returncode, done.stdout.splitlines()) == (
        0,
        [
            f"written: {NEW}",
            f"deleted: {OLD_STYLE}",
            f"deleted: {OLD_PROFILE}",
            f"{OLD_STYLE}:1: comment not moved: # agreed with Ana",
            f"{OLD_STYLE}:8: comment not moved: # set up by hand",
            f'{OLD_PROFILE}:1: comment not moved: tier = "critical" # the client asks',
        ],
    )
    assert "# until May\n" in (root / NEW).read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("style", "profile", "kept"),
    [
        (SETUP + SECOND_ENTRY, None, SETUP.split("\n\n")[1] + SECOND_ENTRY),
        (SETUP + 'decision = "DEC-1"\n', None, SETUP.split("\n\n")[1] + 'decision = "DEC-1"\n'),
        (SETUP + 'content_approved_by = "Ana"\n', None, 'content_approved_by = "Ana"\n'),
        (PROMOTED, None, PROMOTED),
        (PROMOTED.rstrip("\n"), OVERRIDE.rstrip("\n"), PROMOTED + "\n" + OVERRIDE.rstrip("\n")),
        (
            LOW_CODE.replace("\n", "\r\n"),
            None,
            LOW_CODE.split("\n\n")[1].replace("\n", "\r\n"),
        ),
        (
            None,
            '# a note\ntier = "critical"\n# archetype follows\narchetype = "library"\n'
            '# [[override]] is for exceptions\n[[override]] # one\ncheck = "x"\n# end',
            '\n[[override]] # one\ncheck = "x"\n# end',
        ),
    ],
    ids=["two", "decision", "approval", "promoted", "no-final-newline", "crlf", "comments"],
)
def test_move_keeps_the_table_part_byte_for_byte(conf, tmp_path, style, profile, kept):  # INV-1
    root = repository(tmp_path / "repo", None, style, profile)
    before = conf.read(root)
    assert move(root).returncode == 0
    assert (root / NEW).read_bytes().endswith(kept.encode())
    after = conf.read(root)
    assert (after.gate, after.override) == (before.gate, before.override)
    assert (after.tier, after.archetype) == (before.tier, before.archetype)


def test_move_writes_the_tier_as_it_is_without_a_style_table(tmp_path):
    root = repository(tmp_path / "repo", None, None, DEFAULT_PROFILE)
    (root / "scripts/quality/development-styles.tsv").unlink()
    assert move(root).returncode == 0
    assert 'tier = "standard"\n' in (root / NEW).read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("style", "profile", "word"),
    [
        ('gate = [{outcome = "adopt", to = "engineered"}]\n', None, "write it as [[gate]] tables"),
        (None, 'override = [{check = "x"}]\n', "write it as [[override]] tables"),
        (None, DEFAULT_PROFILE + SECOND_ENTRY, "gate"),
        (LOW_CODE, "[owner]\nname = 1\n", "owner: unknown key"),
        (LOW_CODE, 'tier = ""\n', f"{OLD_PROFILE}: tier"),
        ("style =", None, OLD_STYLE),
        (None, None, "no old settings file"),
    ],
    ids=[
        "gate-array",
        "override-array",
        "gate-in-profile",
        "unknown",
        "empty",
        "malformed",
        "none",
    ],
)
def test_move_refuses_what_it_cannot_carry(tmp_path, style, profile, word):
    assert_nothing_changed(repository(tmp_path / "repo", None, style, profile), word)


@pytest.mark.parametrize(
    ("style", "profile", "word"),
    [
        (SETUP + "\n" + OVERRIDE, None, f"{OLD_STYLE}: override: belongs in {OLD_PROFILE}"),
        (SETUP + "[owner]\nname = 1\n", None, f"{OLD_STYLE}: owner: unknown key"),
        ('approved_by = "Ana"\n' + SETUP, None, f"{OLD_STYLE}: approved_by: unknown key"),
        ('tier = "critical"\n' + SETUP, None, f"{OLD_STYLE}: tier: belongs in {OLD_PROFILE}"),
        (None, "gate = []\n" + DEFAULT_PROFILE, f"{OLD_PROFILE}: gate: belongs in {OLD_STYLE}"),
    ],
    ids=["override", "table", "key", "tier", "gate"],
)
def test_move_refuses_a_key_it_would_drop(tmp_path, style, profile, word):  # INV-1
    assert_nothing_changed(repository(tmp_path / "repo", None, style, profile), word)


def test_move_takes_the_files_of_the_old_templates(conf, tmp_path):
    """The texts the scaffold of 5.5 wrote, every comment line included."""
    style = (
        "# The development style of this repository (rules: the development-style skill).\n"
        "# One [[gate]] entry per gate passed: append, never rewrite. `style` is the last"
        " entry's `to`.\n" + SETUP
    )
    profile = (
        "# Assurance profile: which checks block, report or are off.\n"
        'archetype = "library"\ntier = "critical"\n'
        "# [[override]]   at most three; check is an id of scripts/quality/assurance-tiers.tsv\n"
        '# check = "port-contract-tests"\n# level = "enforced"\n'
    )
    root = repository(tmp_path / "repo", None, style, profile)
    assert move(root).returncode == 0
    answer = conf.read(root)
    assert (answer.tier, answer.archetype, answer.gate) == ("critical", "library", [])


@pytest.mark.parametrize("target", [OLD_STYLE, "elsewhere.toml", "absent"])
def test_move_refuses_a_new_file_that_is_a_link(tmp_path, target):
    root = repository(tmp_path / "repo", None, LOW_CODE, None)
    (root / "elsewhere.toml").write_text(LOW_CODE, encoding="utf-8")
    (root / NEW).symlink_to(target)
    assert_nothing_changed(root, f"{NEW}: is a link: ")
    assert (root / NEW).is_symlink()


@pytest.mark.parametrize("deleted", [0, 1])
def test_an_old_file_edited_during_the_move_is_not_deleted(conf, tmp_path, monkeypatch, deleted):
    """The edit comes just before the first delete, then between the two."""
    root = repository(tmp_path / "repo", None, LOW_CODE, CRITICAL_LIBRARY)
    edited = CRITICAL_LIBRARY + OVERRIDE
    steps = conf.move(root)
    for _ in range(1 + deleted):
        next(steps)
    (root / OLD_PROFILE).write_text(edited, encoding="utf-8")
    with pytest.raises(conf.UnreadableError, match=f"^{OLD_PROFILE}: changed during the move"):
        next(steps)
    assert settings_files(root)[OLD_PROFILE] == edited.encode()
    assert (root / OLD_STYLE).exists() == (deleted == 0)
    assert_nothing_changed(root, "override differs")


def test_move_that_cannot_prove_itself_changes_nothing(conf, tmp_path, monkeypatch, capsys):
    root = repository(tmp_path / "repo", None, LOW_CODE, CRITICAL_LIBRARY)
    before = settings_files(root)
    monkeypatch.setattr(conf, "compose", lambda *_: 'archetype = "library"\n' + LOW_CODE)
    assert conf.main(["move", str(root)]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "tier" in captured.err
    assert settings_files(root) == before


def left_by(root: Path, *gone: str) -> Path:
    """A moved low-code Critical library with the old files back, but for those `gone`."""
    repository(root, None, LOW_CODE, CRITICAL_LIBRARY + OVERRIDE)
    old = {name: text for name, text in settings_files(root).items() if name not in gone}
    assert move(root).returncode == 0
    for name, text in old.items():
        (root / name).write_bytes(text)
    return root


@pytest.mark.parametrize("gone", [(), (OLD_STYLE,), (OLD_PROFILE,)])
def test_move_finishes_an_interrupted_move(tmp_path, gone):
    root = left_by(tmp_path / "repo", *gone)
    new = (root / NEW).read_bytes()
    assert move(root).returncode == 0
    assert settings_files(root) == {NEW: new}


@pytest.mark.parametrize("gone", [(), (OLD_STYLE,), (OLD_PROFILE,)])
def test_a_new_file_that_differs_from_an_old_one_left_stops_the_move(tmp_path, gone):
    root = left_by(tmp_path / "repo", *gone)
    name, was, now, word = (
        (OLD_STYLE, 'to = "low-code"', 'to = "engineered"', "gate")
        if OLD_STYLE not in gone
        else (OLD_PROFILE, '"advisory"', '"off"', "override")
    )
    text = (root / name).read_text(encoding="utf-8")
    (root / name).write_text(text.replace(was, now), encoding="utf-8")
    assert_nothing_changed(root, word)


def test_an_old_profile_left_alone_takes_its_default_tier_from_the_new_style(tmp_path):
    root = repository(tmp_path / "same", LOW_CODE, None, 'tier = "script"\n')
    assert move(root).returncode == 0
    root = repository(tmp_path / "other", LOW_CODE, None, 'tier = "standard"\n')
    assert_nothing_changed(root, "tier")


def move_stopped_at(conf, monkeypatch, root: Path, stop_at: int) -> bool:
    """Run the move and stop it before its sync, rename or delete number `stop_at`, if it has one."""
    left = iter(range(stop_at))

    def stopping(real):
        def step(*args, **kwargs):
            if next(left, None) is None:
                raise KeyboardInterrupt
            return real(*args, **kwargs)

        return step

    with monkeypatch.context() as patched:
        for owner, name in [(conf.os, "fsync"), (conf.os, "replace"), (Path, "unlink")]:
            patched.setattr(owner, name, stopping(getattr(owner, name)))
        try:
            assert conf.main(["move", str(root)]) == 0
        except KeyboardInterrupt:
            return True
    return False


@pytest.mark.parametrize("shape", FOUR)
def test_a_crash_at_any_step_loses_nothing_and_is_finished_by_a_rerun(
    conf, tmp_path, monkeypatch, shape
):  # INV-1, INV-2
    """Stop the move before each sync, rename and delete in turn, until it runs to its end."""
    style, profile, _ = FOUR[shape]
    whole = repository(tmp_path / "whole", None, style, profile)
    old = settings_files(whole)
    assert move(whole).returncode == 0
    moved = settings_files(whole)
    stop_at, stopped = 0, True
    while stopped:
        root = repository(tmp_path / str(stop_at), None, style, profile)
        stopped = move_stopped_at(conf, monkeypatch, root, stop_at)
        now = settings_files(root)
        assert now.get(NEW) in (None, moved.get(NEW))
        assert now.get(NEW) == moved.get(NEW) or old.items() <= now.items()
        if stopped:
            assert move(root).returncode == 0
        assert settings_files(root) == moved
        stop_at += 1
    assert stop_at > len(old)


def test_a_file_that_cannot_be_written_or_deleted_stops_with_one_line(tmp_path):
    root = repository(tmp_path / "repo", None, LOW_CODE, CRITICAL_LIBRARY)
    root.chmod(0o500)
    try:
        if os.access(root, os.W_OK):
            pytest.skip("this user writes every folder")
        assert_nothing_changed(root, f"{NEW}: cannot write")
        root.chmod(0o700)
        (root / OLD_STYLE).write_text(SETUP, encoding="utf-8")
        (root / OLD_PROFILE).write_text(DEFAULT_PROFILE, encoding="utf-8")
        root.chmod(0o500)
        assert_nothing_changed(root, f"{OLD_STYLE}: cannot delete")
    finally:
        root.chmod(0o700)


@pytest.mark.parametrize(
    "script", ["check_style.py", "check_profile.py", "check_setup.py", "check_test_integrity.py"]
)
def test_move_refuses_an_older_check_script(tmp_path, script):
    """The reader is run from the template's folder, never from the repository's."""
    root = repository(tmp_path / "repo", None, LOW_CODE, None)
    text = "import skillery_conf\n" if script == "check_test_integrity.py" else "import tomllib\n"
    (root / "scripts/quality" / script).write_text(text, encoding="utf-8")
    assert_nothing_changed(root, script)
    (root / "scripts/quality" / script).write_text("# skillery_conf settings_of\n")
    assert move(root).returncode == 0


STYLES_FILE = ROOT / "skills/development-style/assets/styles.tsv"


def init(root: Path, *more: str, styles: Path = STYLES_FILE, **given: str):
    """Run `init` with the defaults of a product, but for the `given` values."""
    values = {"style": "engineered", "tier": "standard", "archetype": "product"} | given
    options = [part for key, value in values.items() for part in (f"--{key}", value)]
    options += ["--date", "2026-12-30", "--styles", str(styles), *more]
    command = [sys.executable, str(SCRIPT), "init", str(root), *options]
    return subprocess.run(command, capture_output=True, text=True)


SETUP_LOW_CODE = '[[gate]]\noutcome = "setup"\nto = "low-code"\ndate = "2026-12-30"\n'
SETUP_DECIDED = SETUP_LOW_CODE.replace("low-code", "engineered") + 'decision = "DEC-1"\n'


@pytest.mark.parametrize(
    ("given", "more", "keys"),
    [
        ({}, (), None),
        ({"style": "low-code", "tier": "script"}, (), f'style = "low-code"\n\n{SETUP_LOW_CODE}'),
        (
            {"style": "low-code", "tier": "critical"},
            ("--decision", "DEC-4"),
            f'style = "low-code"\ntier = "critical"\n\n{SETUP_LOW_CODE}decision = "DEC-4"\n',
        ),
        (
            {"tier": "critical", "archetype": "library"},
            (),
            'tier = "critical"\narchetype = "library"\n',
        ),
        ({}, ("--decision", "DEC-1"), f"\n{SETUP_DECIDED}"),
    ],
    ids=["defaults", "low-code", "low-code-critical", "critical-library", "defaults-decided"],
)
def test_init_writes_only_what_differs_from_the_default(conf, tmp_path, given, more, keys):
    done = init(tmp_path, *more, **given)
    printed = f"written: {NEW}\n" if keys else ""
    assert (done.returncode, done.stdout, done.stderr) == (0, printed, "")
    files = {name: text.decode() for name, text in settings_files(tmp_path).items()}
    assert files == ({NEW: conf.HEAD + keys} if keys else {})


def test_show_and_move_read_a_decided_setup_as_the_default_style(tmp_path):  # INV-1
    root = repository(tmp_path / "repo", None, None, None)
    assert init(root, "--decision", "DEC-1").returncode == 0
    written = settings_files(root)
    assert show(root).stdout.splitlines()[:5] == [
        "found=1",
        "style=",
        "tier=",
        "archetype=",
        "decided=1",
    ]
    (root / OLD_STYLE).write_text('style = "engineered"\n' + SETUP_DECIDED, encoding="utf-8")
    assert move(root).returncode == 0
    assert settings_files(root) == written


@pytest.mark.parametrize("name", [NEW, OLD_STYLE, OLD_PROFILE])
def test_init_refuses_an_existing_settings_file(tmp_path, name):  # INV-1
    (tmp_path / name).write_text("", encoding="utf-8")
    assert_stopped(init(tmp_path, tier="critical"), f"{name}: exists")
    assert settings_files(tmp_path) == {name: b""}


@pytest.mark.parametrize(
    ("given", "more", "word"),
    [
        ({"style": "waterfall"}, (), "unknown style 'waterfall'"),
        ({"tier": 'x"\ny'}, (), "--tier: not a name"),
        ({"style": "low-code"}, ("--decision", 'x"'), "--decision: not a name"),
        ({"styles": Path("absent.tsv")}, (), "absent.tsv: no such style table"),
    ],
    ids=["unknown-style", "tier", "decision", "no-style-table"],
)
def test_init_refuses_a_value_it_cannot_write(tmp_path, given, more, word):
    assert_stopped(init(tmp_path, *more, **given), word)
    assert settings_files(tmp_path) == {}


def test_a_python_without_tomllib_is_refused(tmp_path):
    code = (
        "import runpy, sys; sys.modules['tomllib'] = None; "
        f"sys.argv = ['skillery_conf.py', 'show', {str(tmp_path)!r}]; "
        f"runpy.run_path({str(SCRIPT)!r}, run_name='__main__')"
    )
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert_stopped(done, "needs Python 3.11")
