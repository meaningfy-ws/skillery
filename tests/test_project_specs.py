"""project_specs.py (the template, run as a script) on tmp_path projects.

Design D-4 and the state table of its algorithm; tests assert files, exit code and the state word.
"""

import hashlib
import itertools
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/project-setup/assets/templates/quality/project_specs.py"
TABLE = "architecture/modules/architecture/examples/use-cases.csv"

OLD = "# UC-W1 Old\n\n### Requirement: UC-W1 Old\n#### Scenario: UC-W1.MS Main success\n"
NEW = OLD + "#### Scenario: UC-W1.E1a Too many requests\n"
HAND = "# Billing\n\n### Requirement: Bills are sent\n"


def source(name: str) -> str:
    return f"architecture/use-cases/{name}/spec.md"


def copy(name: str) -> str:
    return f"openspec/specs/{name}/spec.md"


def marked(name: str, text: str, generated_from: str | None = None) -> str:
    """A copy holding `text`, its marker carrying the digest of `generated_from` (default: text)."""
    origin = text if generated_from is None else generated_from
    digest = hashlib.sha256(origin.encode()).hexdigest()
    return f"<!-- generated from {source(name)} sha256:{digest}; edit the use case -->\n{text}"


def put(root: Path, path: str, text: str) -> None:
    file = root / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(text, encoding="utf-8", newline="\n")


def name_rows(root: Path, *names: str) -> None:
    rows = [f"UC-W{number},{source(name)}" for number, name in enumerate(names, start=1)]
    put(root, TABLE, "\n".join(["id,file", *rows, ""]))


def snapshot(root: Path) -> dict[str, bytes]:
    return {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


def run(root: Path, *mode: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "architecture", "openspec", *mode],
        cwd=root,
        capture_output=True,
        text=True,
    )


def states(result: subprocess.CompletedProcess) -> list[tuple[str, str]]:
    """Each state line as (copy path, state)."""
    return [tuple(line.split(": ", 2)[:2]) for line in result.stdout.splitlines()]


def assert_refused(root: Path, state: str, name: str = "a") -> None:
    before = snapshot(root)
    result = run(root)
    assert result.returncode == 1, result.stdout + result.stderr
    assert states(result) == [(copy(name), state)]
    assert snapshot(root) == before


def assert_projected(root: Path, text: str, name: str = "a") -> None:
    result = run(root)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout == ""
    assert (root / copy(name)).read_text(encoding="utf-8") == marked(name, text)


def test_fresh_is_left(tmp_path):
    put(tmp_path, source("a"), OLD)
    put(tmp_path, copy("a"), marked("a", OLD))
    before = snapshot(tmp_path)
    assert_projected(tmp_path, OLD)
    assert snapshot(tmp_path) == before


def test_missing_copy_is_written(tmp_path):
    put(tmp_path, source("a"), OLD)
    assert_projected(tmp_path, OLD)


def test_stale_copy_of_an_edited_use_case_is_rewritten(tmp_path):
    put(tmp_path, source("a"), NEW)
    put(tmp_path, copy("a"), marked("a", OLD))
    assert_projected(tmp_path, NEW)


def test_stale_copy_without_marker_and_equal_text_is_rewritten(tmp_path):
    put(tmp_path, source("a"), OLD)
    put(tmp_path, copy("a"), OLD)
    assert_projected(tmp_path, OLD)


def test_orphan_copy_and_its_empty_folder_are_removed(tmp_path):
    put(tmp_path, copy("a"), marked("a", OLD))
    put(tmp_path, copy("b"), marked("b", OLD))
    put(tmp_path, "openspec/specs/b/notes.md", "kept\n")
    result = run(tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert not (tmp_path / "openspec/specs/a").exists()
    assert not (tmp_path / copy("b")).exists()
    assert (tmp_path / "openspec/specs/b/notes.md").is_file()


def test_merged_copy_is_refused(tmp_path):
    put(tmp_path, source("a"), OLD)
    put(tmp_path, copy("a"), marked("a", NEW, generated_from=OLD))
    assert_refused(tmp_path, "merged")


def test_new_spec_that_a_row_names_is_refused(tmp_path):
    name_rows(tmp_path, "a")
    put(tmp_path, copy("a"), NEW)
    assert_refused(tmp_path, "new")


def test_both_sides_changed_is_a_conflict(tmp_path):
    put(tmp_path, source("a"), OLD + "edited here\n")
    put(tmp_path, copy("a"), marked("a", NEW, generated_from=OLD))
    assert_refused(tmp_path, "conflict")


def test_differing_copy_without_marker_is_a_conflict(tmp_path):
    put(tmp_path, source("a"), OLD)
    put(tmp_path, copy("a"), NEW)
    assert_refused(tmp_path, "conflict")


def test_edited_copy_of_a_removed_use_case_is_a_conflict(tmp_path):
    put(tmp_path, copy("a"), marked("a", NEW, generated_from=OLD))
    assert_refused(tmp_path, "conflict")


def test_foreign_spec_is_noted_and_left(tmp_path):
    name_rows(tmp_path, "other")
    put(tmp_path, copy("a"), HAND)
    put(tmp_path, copy("b"), NEW)  # UC- headers, but no row names it
    put(tmp_path, source("other"), OLD)
    before = snapshot(tmp_path)
    result = run(tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert states(result) == [(copy("a"), "foreign"), (copy("b"), "foreign")]
    assert {path: data for path, data in snapshot(tmp_path).items() if path in before} == before


def test_a_conflict_does_not_stop_the_other_folders(tmp_path):
    put(tmp_path, source("a"), OLD)
    put(tmp_path, copy("a"), NEW)
    put(tmp_path, source("b"), OLD)
    result = run(tmp_path)
    assert result.returncode == 1
    assert states(result) == [(copy("a"), "conflict")]
    assert (tmp_path / copy("b")).read_text(encoding="utf-8") == marked("b", OLD)


def test_a_file_that_is_not_utf8_writes_nothing(tmp_path):
    put(tmp_path, source("a"), OLD)
    put(tmp_path, source("b"), OLD)
    (tmp_path / source("b")).write_bytes(b"\xff")
    before = snapshot(tmp_path)
    result = run(tmp_path)
    assert result.returncode == 2
    assert result.stderr == f"project_specs: cannot read {source('b')}\n"
    assert snapshot(tmp_path) == before


# state -> (use case or None, copy or None) of folder `a`, whose rows name it
UNSETTLED = {
    "missing": (OLD, None),
    "stale": (NEW, marked("a", OLD)),
    "orphan": (None, marked("a", OLD)),
    "merged": (OLD, marked("a", NEW, generated_from=OLD)),
    "new": (None, NEW),
    "conflict": (OLD, NEW),
}


def lay(root: Path, use_case: str | None, spec: str | None, name: str = "a") -> None:
    if use_case is not None:
        put(root, source(name), use_case)
    if spec is not None:
        put(root, copy(name), spec)


def status_rows(root: Path, *rows: tuple[str, str, str]) -> None:
    """A use-cases.csv of these (id, status, folder) rows."""
    lines = [f"{uc},{status},{source(name)}" for uc, status, name in rows]
    put(root, TABLE, "\n".join(["id,status,file", *lines, ""]))


ROW = ("UC-W1", "present", "a")
# case -> (use case text of folder `a`, rows, the problem)
FORM_BREAKS = {
    "file no row names": (OLD, [], "no use-cases.csv row names it"),
    "scenario without an id": (OLD + "#### Scenario: Extra\n", [ROW], "Extra: no scenario id"),
    "scenario of another use case": (
        OLD + "#### Scenario: UC-W2.MS Extra\n",
        [ROW],
        "UC-W2.MS: under UC-W1",
    ),
    "scenario twice": (OLD + "#### Scenario: UC-W1.MS Again\n", [ROW], "UC-W1.MS: twice"),
    "requirement no row names": (
        OLD + "### Requirement: UC-B1.1 Blue\n",
        [ROW],
        "UC-B1.1: no row names this file",
    ),
    "present row not in its file": (
        OLD,
        [ROW, ("UC-B1.2", "present", "a")],
        "UC-B1.2: present, but not in this file",
    ),
}


@pytest.mark.parametrize("case", FORM_BREAKS)
def test_check_reports_form(tmp_path, case):
    text, rows, problem = FORM_BREAKS[case]
    status_rows(tmp_path, *rows)
    lay(tmp_path, text, marked("a", text))
    before = snapshot(tmp_path)
    result = run(tmp_path, "--check")
    assert (result.returncode, result.stdout) == (1, f"{source('a')}: form: {problem}\n"), (
        result.stderr
    )
    assert snapshot(tmp_path) == before


def test_missing_file_is_left_to_records(tmp_path):
    status_rows(tmp_path, ("UC-W1", "present", "gone"))
    result = run(tmp_path, "--check")
    assert (result.returncode, result.stdout) == (0, ""), result.stderr


def test_check_is_silent_on_a_fresh_copy(tmp_path):
    name_rows(tmp_path, "a")
    lay(tmp_path, OLD, marked("a", OLD))
    result = run(tmp_path, "--check")
    assert (result.returncode, result.stdout) == (0, "")


@pytest.mark.parametrize("state", UNSETTLED)
def test_check_reports_each_unsettled_state_and_writes_nothing(tmp_path, state):
    name_rows(tmp_path, "a")
    lay(tmp_path, *UNSETTLED[state])
    before = snapshot(tmp_path)
    result = run(tmp_path, "--check")
    assert result.returncode == 1, result.stdout + result.stderr
    assert states(result) == [(copy("a"), state)]
    assert snapshot(tmp_path) == before


def test_check_notes_a_foreign_spec_and_passes(tmp_path):
    lay(tmp_path, None, HAND)
    before = snapshot(tmp_path)
    result = run(tmp_path, "--check")
    assert result.returncode == 0
    assert states(result) == [(copy("a"), "foreign")]
    assert snapshot(tmp_path) == before


def archived(root: Path, change: str, *names: str) -> None:
    for name in names:
        put(
            root,
            f"openspec/changes/archive/2026-01-02-{change}/specs/{name}/spec.md",
            "## ADDED Requirements\n",
        )


def text_of(root: Path, path: str) -> str:
    return (root / path).read_text(encoding="utf-8")


def test_absorb_brings_merged_and_new_into_the_use_case_folder(tmp_path):
    name_rows(tmp_path, "a", "b")
    texts = {
        "a": NEW,
        "b": NEW.replace("UC-W1", "UC-W2"),
    }  # each folder holds the use case its row names
    lay(tmp_path, *UNSETTLED["merged"], name="a")
    lay(tmp_path, None, texts["b"], name="b")
    archived(tmp_path, "c", "a", "b")
    result = run(tmp_path, "--absorb", "c")
    assert (result.returncode, result.stdout) == (0, ""), result.stderr
    for name, text in texts.items():
        assert text_of(tmp_path, source(name)) == text
        assert text_of(tmp_path, copy(name)) == marked(name, text)
    assert run(tmp_path, "--check").returncode == 0


def test_absorb_names_each_scenario_id_the_use_case_loses(tmp_path):
    lay(tmp_path, NEW, marked("a", OLD, generated_from=NEW))
    archived(tmp_path, "c", "a")
    result = run(tmp_path, "--absorb", "c")
    assert result.returncode == 0, result.stderr
    assert result.stdout == f"{source('a')}: removed UC-W1.E1a\n"
    assert text_of(tmp_path, source("a")) == OLD


@pytest.mark.parametrize("change, code", [("open", 1), ("unknown", 1), ("", 2)])
def test_absorb_of_a_change_that_is_not_archived_writes_nothing(tmp_path, change, code):
    lay(tmp_path, *UNSETTLED["merged"])
    archived(tmp_path, "open", "a")
    put(tmp_path, "openspec/changes/open/proposal.md", "still open\n")
    before = snapshot(tmp_path)
    result = run(tmp_path, "--absorb", change)
    assert result.returncode == code
    expected = (
        f"specs-absorb: {change} is not archived; nothing written\n"
        if change
        else "specs-absorb: give CHANGE=<change id>\n"
    )
    assert result.stderr == expected
    assert snapshot(tmp_path) == before


def test_absorb_leaves_a_merged_copy_outside_the_change(tmp_path):
    lay(tmp_path, *UNSETTLED["merged"])
    archived(tmp_path, "c", "other")
    before = snapshot(tmp_path)
    result = run(tmp_path, "--absorb", "c")
    assert result.returncode == 1
    assert states(result) == [(copy("a"), "merged")]
    assert snapshot(tmp_path) == before


def test_absorb_refuses_a_use_case_spec_that_no_row_names(tmp_path):
    lay(tmp_path, None, NEW)
    archived(tmp_path, "c", "a")
    before = snapshot(tmp_path)
    result = run(tmp_path, "--absorb", "c")
    assert result.returncode == 1
    assert states(result) == [(copy("a"), "foreign")]
    assert snapshot(tmp_path) == before


def test_absorb_refuses_a_conflict_inside_the_change(tmp_path):
    name_rows(tmp_path, "a")
    lay(tmp_path, *UNSETTLED["conflict"])
    archived(tmp_path, "c", "a")
    before = snapshot(tmp_path)
    result = run(tmp_path, "--absorb", "c")
    assert result.returncode == 1
    assert states(result) == [(copy("a"), "conflict")]
    assert snapshot(tmp_path) == before


def test_absorb_notes_a_use_case_spec_outside_the_change_and_passes(tmp_path):
    lay(tmp_path, None, NEW)
    archived(tmp_path, "c", "other")
    before = snapshot(tmp_path)
    result = run(tmp_path, "--absorb", "c")
    assert result.returncode == 0, result.stdout + result.stderr
    assert states(result) == [(copy("a"), "foreign")]
    assert snapshot(tmp_path) == before


# state -> what its line must tell the reader to do
TO_DO = {
    "missing": ["make specs-project"],
    "stale": ["make specs-project"],
    "orphan": ["make specs-project"],
    "merged": ["make specs-absorb CHANGE=<id>", "make specs-project"],
    "new": ["make specs-absorb CHANGE=<id>", "architecture/use-cases/a/"],
    "conflict": ["delete the copy", "make specs-project"],
}


@pytest.mark.parametrize("state", UNSETTLED)
def test_each_state_line_says_what_to_do(tmp_path, state):
    name_rows(tmp_path, "a")
    lay(tmp_path, *UNSETTLED[state])
    advice = run(tmp_path, "--check").stdout.split(": ", 2)[2]
    assert [part for part in TO_DO[state] if part not in advice] == [], advice


@pytest.mark.parametrize("state", ["stale", "missing", "orphan"])
def test_absorb_leaves_every_use_case_as_it_was(tmp_path, state):
    name_rows(tmp_path, "a")
    lay(tmp_path, *UNSETTLED[state])
    archived(tmp_path, "c", "a")
    before = snapshot(tmp_path)
    result = run(tmp_path, "--absorb", "c")
    assert result.returncode == 0, result.stdout + result.stderr
    after = snapshot(tmp_path)
    assert after.get(source("a")) == before.get(source("a"))
    assert run(tmp_path, "--check").returncode == 0


USE_CASES = [None, OLD, NEW]
# (text, the text its marker was generated from) or None for no copy; a False origin is no marker
COPIES = [
    None,
    (OLD, False),
    (NEW, False),
    (HAND, False),
    (OLD, OLD),
    (NEW, NEW),
    (NEW, OLD),
    (OLD, NEW),
]
MODES = {
    "project": (),
    "check": ("--check",),
    "absorb": ("--absorb", "c"),
    "absorb-another": ("--absorb", "other"),
    "absorb-open": ("--absorb", "open"),
}


CASES = list(itertools.product(USE_CASES, COPIES, [True, False]))


def lay_case(root: Path, name: str, use_case: str | None, spec: tuple | None) -> None:
    body, origin = spec or (None, False)
    lay(
        root,
        use_case,
        body if spec is None or origin is False else marked(name, body, origin),
        name,
    )


def assert_nothing_lost(before: dict, after: dict, name: str, case: tuple, absorbing: bool) -> None:
    """INV-3 for one folder; `absorbing` says this run absorbs a change that names it."""
    use_case, spec, row = case
    body, origin = spec or (None, False)
    absorbable = (
        absorbing
        and body is not None
        and body != use_case
        and (origin == use_case if use_case is not None else origin is False and row)
    )
    if after.get(source(name)) != before.get(source(name)):
        assert absorbable, (name, case)
        assert after[source(name)] == body.encode(), (name, case)
    accounted = body == use_case or body == origin
    if body is not None and not accounted and after.get(copy(name)) != before[copy(name)]:
        assert after.get(source(name)) == body.encode(), (name, case)


def run_over(root: Path, mode: str) -> tuple[dict, dict]:
    """The project before and after one run of this mode, which must not end in a setup error."""
    put(root, "openspec/changes/open/proposal.md", "still open\n")
    before = snapshot(root)
    result = run(root, *MODES[mode])
    assert result.returncode in (0, 1), result.stderr
    after = snapshot(root)
    if mode in ("check", "absorb-open"):
        assert after == before
    return before, after


@pytest.mark.parametrize("mode", MODES)
def test_no_command_loses_text(tmp_path, mode):
    """INV-3 over every use case, copy and row, one folder in the project."""
    for number, case in enumerate(CASES):
        root = tmp_path / str(number)
        use_case, spec, row = case
        lay_case(root, "a", use_case, spec)
        name_rows(root, "a" if row else "elsewhere")
        archived(root, "c", "a")
        archived(root, "other", "b")
        before, after = run_over(root, mode)
        assert_nothing_lost(before, after, "a", case, mode == "absorb")


@pytest.mark.parametrize("mode", MODES)
def test_no_command_loses_text_across_folders(tmp_path, mode):
    """INV-3's bulk path: every case is a folder of one project, inside and outside the change."""
    folders = {
        f"{side}-{number}": case for side in ("in", "out") for number, case in enumerate(CASES)
    }
    for name, (use_case, spec, _) in folders.items():
        lay_case(tmp_path, name, use_case, spec)
    name_rows(tmp_path, *(name for name, (_, _, row) in folders.items() if row))
    archived(tmp_path, "c", *(name for name in folders if name.startswith("in-")))
    archived(tmp_path, "other", "b")
    before, after = run_over(tmp_path, mode)
    for name, case in folders.items():
        assert_nothing_lost(before, after, name, case, mode == "absorb" and name.startswith("in-"))
