"""project_specs.py (the template, run as a script) on tmp_path projects.

Design D-4 and the state table of its algorithm; tests assert files, exit code and the state word.
"""
import hashlib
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
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def run(root: Path, *mode: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), "architecture", "openspec", *mode],
                          cwd=root, capture_output=True, text=True)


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


def test_check_is_silent_on_a_fresh_copy(tmp_path):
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
