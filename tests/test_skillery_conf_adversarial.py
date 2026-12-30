"""skillery_conf.py: attempts to lose a gate entry, an override, a style or a tier in a move.

What a file says is read here with tomllib alone, never with the reader under test. The two
properties take their number of examples from the Hypothesis profile (`tester` runs 1000).
"""

import importlib.util
import os
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import pytest
import tomllib
from hypothesis import event, given, settings
from hypothesis import strategies as st

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/project-setup/assets/templates/quality/skillery_conf.py"
STYLES = (ROOT / "skills/development-style/assets/styles.tsv").read_text(encoding="utf-8")
DEFAULT_TIER = {"engineered": "standard", "prototype-first": "script", "low-code": "script"}
NEW, OLD_STYLE, OLD_PROFILE = "skillery-conf.toml", "development-style.toml", "quality-profile.toml"

SETUP = '[[gate]]\noutcome = "setup"\nto = "engineered"\ndate = 2026-01-05\n'
APPROVED = '[[gate]]\noutcome = "adopt"\nto = "low-code"\ndecision = "DEC-7"\napproved_by = "Ana"\n'
LOW_CODE = 'style = "low-code"\n\n' + APPROVED
CRITICAL = 'tier = "critical"\narchetype = "library"\n'
OVERRIDE = '[[override]]\ncheck = "mutation"\nlevel = "advisory"\ndecision = "DEC-2"\n'

spec = importlib.util.spec_from_file_location("skillery_conf_attacked", SCRIPT)
conf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(conf)


def repository(root: Path, new: str | None, style: str | None, profile: str | None) -> Path:
    (root / "scripts/quality").mkdir(parents=True)
    (root / "scripts/quality/development-styles.tsv").write_text(STYLES, encoding="utf-8")
    for name, text in ((NEW, new), (OLD_STYLE, style), (OLD_PROFILE, profile)):
        if text is not None:
            (root / name).write_bytes(text.encode())
    return root


def files(root: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in root.iterdir() if path.is_file()}


def move(root: Path) -> tuple[int, str]:
    """The exit code and the error text; every refusal is one line."""
    out, err = StringIO(), StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = conf.main(["move", str(root)])
    assert (code, len(err.getvalue().splitlines())) in [(0, 0), (2, 1)]
    return code, err.getvalue()


def meaning(style_text: bytes | None, profile_text: bytes | None) -> dict:
    """What the settings say; a lone setup as the default, with only a date, says nothing (DEC-3)."""
    style_table = tomllib.loads((style_text or b"").decode())
    profile_table = tomllib.loads((profile_text or b"").decode())
    style = style_table.get("style", "engineered")
    gate = style_table.get("gate", [])
    if len(gate) == 1 and {k: v for k, v in gate[0].items() if k != "date"} == {
        "outcome": "setup",
        "to": "engineered",
    }:
        gate = []
    return {
        "style": style,
        "tier": profile_table.get("tier", DEFAULT_TIER.get(style)),
        "archetype": profile_table.get("archetype", "product"),
        "gate": gate,
        "override": profile_table.get("override", []),
    }


def meaning_of_old(found: dict[str, bytes]) -> dict:
    return meaning(found.get(OLD_STYLE), found.get(OLD_PROFILE))


def meaning_of_new(found: dict[str, bytes]) -> dict:
    return meaning(found.get(NEW), found.get(NEW))


# --- Generated old files -------------------------------------------------------------------------

TRAPS = ["[[gate]]", "[[override]]", "[gate]", '# tier = "critical"', "=", "é", "Ana # Dan"]
MULTILINE = [
    '"""\n[[gate]]\noutcome = "false"\n"""',
    "'''\n[[override]]\ncheck = \"false\"\n# '''",
    '"""\\\n  [x]\n"""',
    "[\n  [1, 2],\n  [3], # [[gate]]\n]",
]
SPACES = st.sampled_from(["", " ", "  ", "\t"])
STRINGS = st.sampled_from(TRAPS).flatmap(lambda text: st.sampled_from([f'"{text}"', f"'{text}'"]))
VALUES = STRINGS.filter(lambda text: text.count('"') in (0, 2)) | st.sampled_from(
    [*MULTILINE, "1", "true", "2026-01-05", '{ by = "Ana", on = 2026-01-05 }', '["#", "]"]']
)
NOISE = st.sampled_from(
    ["", "# a note", "# [[gate]]", '  # [[override]] check = "x"', '#style = "low-code"', "\t"]
)


def key_line(key: str, value) -> st.SearchStrategy[str]:
    """`key = value` with odd spacing, the key bare or quoted, and at times a comment."""
    keys = st.sampled_from([key, f'"{key}"', f"'{key}'"])
    ends = st.sampled_from(["", " # [[gate]]", "\t#"])
    return st.builds(
        lambda a, k, b, c, v, end: f"{a}{k}{b}={c}{v}{end}",
        SPACES,
        keys,
        SPACES,
        SPACES,
        value,
        ends,
    )


def name_line(key: str, names: list[str]) -> st.SearchStrategy[str]:
    values = [form for name in names for form in (f'"{name}"', f"'{name}'", f'"""{name}"""')]
    escaped = [f'"{name}"'.replace("-", "\\u002d") for name in names]
    return key_line(key, st.sampled_from(values + escaped))


def table(name: str, keys: list[st.SearchStrategy[str]]) -> st.SearchStrategy[str]:
    """One [[name]] table with some of the keys, and at times a table inside it."""
    headers = [
        f"[[{name}]]",
        f"  [[ {name} ]]  # one",
        f'[["{name}"]]',
        f"[['{name}']]",
        f"\t[[{name}]]#",
    ]
    inside = st.sampled_from(
        ["", f'[{name}.meta]\nby = "Ana"', f"[[{name}.step]]\nn = 1", 'proof.by = "Dan"']
    )
    body = st.tuples(*[st.just("") | key for key in keys], NOISE)
    return st.builds(
        lambda head, lines, last: "\n".join([head, *lines, last]),
        st.sampled_from(headers),
        body,
        inside,
    )


GATE = table(
    "gate",
    [
        name_line("outcome", ["setup", "adopt", "promote"]),
        name_line("to", ["engineered", "low-code"]),
        key_line("date", st.just("2026-01-05")),
        key_line("decision", VALUES),
        key_line("content_approved_by", VALUES),
        key_line("promotion_approved_by", VALUES),
    ],
)
LONE_SETUP = st.just(SETUP) | st.just(SETUP + 'decision = "DEC-1"')
OVERRIDE_TABLE = table(
    "override",
    [
        key_line("check", VALUES),
        name_line("level", ["off", "advisory", "enforced"]),
        key_line("decision", VALUES),
    ],
)
UNKNOWN = key_line("owner", VALUES) | st.just('team.lead = "Ana"')


@st.composite
def old_file(draw, names, tables, inline):
    """The text of one old file: keys, notes and unknown keys in any order, then its tables."""
    top = [draw(line) for line in names if draw(st.booleans())]
    top += draw(st.lists(NOISE, max_size=2))
    if draw(st.integers(0, 4)) == 0:
        top.append(draw(UNKNOWN))
    if draw(st.integers(0, 9)) == 0:
        top.append(inline)
        tables = st.just([])
    parts = [*draw(st.permutations(top)), *draw(tables)]
    text = "\n".join(parts) + draw(st.sampled_from(["", "\n", "\n# the end", "\n\n"]))
    return text.replace("\n", "\r\n") if draw(st.booleans()) else text


STYLE_FILES = old_file(
    [name_line("style", list(DEFAULT_TIER))],
    st.lists(GATE, max_size=3) | st.lists(LONE_SETUP, min_size=1, max_size=1),
    'gate = [{ outcome = "adopt", decision = "DEC-1" }]',
)
PROFILES = old_file(
    [
        name_line("tier", ["script", "standard", "critical"]),
        name_line("archetype", ["product", "library"]),
    ],
    st.lists(OVERRIDE_TABLE, max_size=3),
    'override = [{ check = "x", level = "off" }]',
)
PAIRS = st.tuples(st.none() | STYLE_FILES, st.none() | PROFILES).filter(any)


@settings(deadline=None)
@given(PAIRS)
def test_a_move_keeps_every_setting_or_changes_nothing(pair):  # INV-1, INV-2
    with tempfile.TemporaryDirectory() as folder:
        root = repository(Path(folder) / "repo", None, *pair)
        old = files(root)
        code, _ = move(root)
        event(f"exit {code}")
        now = files(root)
        if code == 2:
            assert now == old
        else:
            assert set(now) <= {NEW}
            assert meaning_of_new(now) == meaning_of_old(old)


# --- Interruptions -------------------------------------------------------------------------------


class KilledError(BaseException):
    """The process is gone: no handler of the script catches it."""


class Steps:
    """Calls `at_step` before step number `stop_at` of a move: its sync, rename or a delete."""

    def __init__(self, stop_at, at_step):
        self.stop_at, self.at_step, self.count = stop_at, at_step, 0

    def wrap(self, real):
        def step(*args, **kwargs):
            number, self.count = self.count, self.count + 1
            if number == self.stop_at:
                self.at_step(real.__name__, args)
            return real(*args, **kwargs)

        return step

    def move(self, root: Path) -> tuple[int, str]:
        with (
            patch.object(os, "fsync", self.wrap(os.fsync)),
            patch.object(os, "replace", self.wrap(os.replace)),
            patch.object(Path, "unlink", self.wrap(Path.unlink)),
        ):
            return move(root)


class Kill(Steps):
    """A killed process: half of the text on the disk, and no `finally` after it."""

    def __init__(self, stop_at):
        super().__init__(stop_at, self.die)
        self.dead = False

    def die(self, name, args):
        if name == "fsync":
            os.ftruncate(args[0], os.fstat(args[0]).st_size // 2)
        self.dead = True
        raise KilledError

    def wrap(self, real):
        step = super().wrap(real)

        def alive(*args, **kwargs):
            if self.dead:
                raise KilledError
            return step(*args, **kwargs)

        return alive


@settings(deadline=None)
@given(PAIRS)
def test_a_killed_move_loses_nothing_and_a_rerun_ends_it(pair):  # INV-1, INV-2
    with tempfile.TemporaryDirectory() as folder:
        stop_at, killed = 0, True
        while killed:
            root = repository(Path(folder) / str(stop_at), None, *pair)
            old = files(root)
            kill = Kill(stop_at)
            try:
                code, _ = kill.move(root)
            except KilledError:
                code, _ = move(root)
                assert code == 0
            killed = kill.dead
            now = files(root)
            if code == 2:
                assert now == old
            else:
                assert set(now) <= {NEW}
                assert meaning_of_new(now) == meaning_of_old(old)
            stop_at += 1
        event(f"steps {stop_at - 1}")


@pytest.mark.parametrize("stop_at", range(5))
def test_a_second_move_inside_the_first_loses_nothing(tmp_path, stop_at):
    """Two moves at the same time: the second runs whole before step `stop_at` of the first."""
    root = repository(tmp_path / "repo", None, LOW_CODE, CRITICAL + OVERRIDE)
    old = files(root)
    inner = []
    Steps(stop_at, lambda *_: inner.append(move(root)[0])).move(root)
    assert inner == [0]
    assert set(files(root)) == {NEW}
    assert meaning_of_new(files(root)) == meaning_of_old(old)


@pytest.mark.parametrize("stop_at", [1, 2], ids=["before-rename", "after-rename"])
def test_an_approval_written_during_the_move_is_not_deleted(tmp_path, stop_at):  # INV-1
    """A person or an agent adds a gate entry to the old file after the move has read it."""
    root = repository(tmp_path / "repo", None, LOW_CODE, None)
    later = '\n[[gate]]\noutcome = "promote"\ndecision = "DEC-9"\napproved_by = "Dan"\n'

    def approve(*_):
        with (root / OLD_STYLE).open("a", encoding="utf-8") as file:
            file.write(later)

    Steps(stop_at, approve).move(root)
    assert b"DEC-9" in b"".join(files(root).values())


# --- By hand -------------------------------------------------------------------------------------


def test_old_files_that_are_links_are_moved_and_their_targets_stay(tmp_path):
    root = repository(tmp_path / "repo", None, None, None)
    shared = tmp_path / "shared"
    shared.mkdir()
    for name, text in ((OLD_STYLE, LOW_CODE), (OLD_PROFILE, CRITICAL + OVERRIDE)):
        (shared / name).write_text(text, encoding="utf-8")
        (root / name).symlink_to(shared / name)
    old = files(root)
    assert move(root)[0] == 0
    assert set(files(root)) == {NEW}
    assert not (root / OLD_STYLE).is_symlink()
    assert meaning_of_new(files(root)) == meaning_of_old(old)
    assert files(shared) == old


@pytest.mark.parametrize(
    ("real", "link"), [(NEW, OLD_STYLE), (OLD_STYLE, NEW)], ids=["old-to-new", "new-to-old"]
)
def test_a_link_between_the_two_names_keeps_the_file_it_points_to(tmp_path, real, link):  # INV-1
    """The reader says "both exist: run move"; a delete of the target would leave a dead link."""
    root = repository(tmp_path / "repo", None, None, None)
    (root / real).write_text(LOW_CODE, encoding="utf-8")
    (root / link).symlink_to(real)
    move(root)
    assert LOW_CODE.encode() in files(root).values()


def test_a_new_file_that_differs_in_one_approval_only_stops_the_move(tmp_path):
    root = repository(tmp_path / "repo", LOW_CODE.replace("Ana", "Dan"), LOW_CODE, None)
    old = files(root)
    code, error = move(root)
    assert (code, files(root)) == (2, old)
    assert "gate" in error


def test_a_multi_line_string_that_looks_like_a_header_changes_nothing(tmp_path):
    note = 'note = """\n[[gate]]\ndecision = "never"\n"""\n'
    root = repository(tmp_path / "repo", None, note + LOW_CODE, None)
    old = files(root)
    code, error = move(root)
    assert (code, files(root)) == (2, old)
    assert "nothing moved" in error


@pytest.mark.parametrize("gate", [SETUP, APPROVED], ids=["lone-setup", "approved"])
def test_an_override_in_the_old_style_file_is_not_dropped_silently(tmp_path, gate):  # INV-1
    """No reader has ever read it there; still, the move must refuse it, not delete it."""
    root = repository(tmp_path / "repo", None, gate + OVERRIDE, None)
    move(root)
    assert OVERRIDE.encode() in b"".join(files(root).values())
