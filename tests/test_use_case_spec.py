"""The use case file against the pinned OpenSpec, run through npx; skipped without it.

Design D-7, D-8. Each test works on a copy of the fixture project and asserts on files, not on
OpenSpec's exit code alone.
"""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tests.config_resolver import environment
from tests.test_use_case_form import (
    FIXTURE,
    TABLE,
    form_violations,
    row_problems,
    scenario_problems,
    white_with_blue,
)
from tests.test_use_case_form import (
    ROW_FILE as USE_CASE,
)

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/project-setup/assets/templates/quality/project_specs.py"
OPENSPEC = f"@fission-ai/openspec@{(ROOT / 'openspec/openspec-version.txt').read_text().strip()}"
COPY = "openspec/specs/process-request/spec.md"

pytestmark = pytest.mark.skipif(shutil.which("npx") is None, reason="npx is absent")


def openspec(root: Path, *args: str) -> subprocess.CompletedProcess:
    env = {**environment(), "DO_NOT_TRACK": "1", "OPENSPEC_TELEMETRY": "0"}
    return subprocess.run(
        ["npx", "--yes", OPENSPEC, *args],
        cwd=root,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def validate(root: Path) -> subprocess.CompletedProcess:
    """Strict validation of the copies; --json carries the reason of a failure."""
    return openspec(root, "validate", "--specs", "--strict", "--json")


def specs(root: Path, *mode: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "architecture", "openspec", *mode],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )


def said(result: subprocess.CompletedProcess) -> str:
    return result.stdout + result.stderr


def edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old, (old, path)  # an empty `old` would insert `new` between all characters
    assert old in text, (old, path)
    path.write_text(text.replace(old, new), encoding="utf-8", newline="\n")


@pytest.fixture
def project(tmp_path) -> Path:
    """The fixture project with an OpenSpec config and fresh copies of its use cases."""
    root = tmp_path / "project"
    shutil.copytree(FIXTURE, root)
    (root / "openspec").mkdir(exist_ok=True)
    (root / "openspec/config.yaml").write_text("schema: spec-driven\n", encoding="utf-8")
    projected = specs(root)
    assert projected.returncode == 0, said(projected)
    return root


def archive(
    root: Path, change: str, deltas: dict[str, str] | None = None, expected: int = 0
) -> None:
    """Archive a change: its proposal and tasks are written here, its deltas unless the fixture holds them."""
    folder = root / "openspec/changes" / change
    for capability, delta in (deltas or {}).items():
        (folder / "specs" / capability).mkdir(parents=True)
        (folder / "specs" / capability / "spec.md").write_text(delta, encoding="utf-8")
    (folder / "proposal.md").write_text(
        "## Why\nThe fixture's use cases need this change to prove the archive.\n\n"
        "## What Changes\n- The use cases, as its spec deltas say.\n",
        encoding="utf-8",
    )
    (folder / "tasks.md").write_text("## 1. Work\n- [x] 1.1 Done\n", encoding="utf-8")
    archived = openspec(root, "archive", change, "-y")
    assert archived.returncode == expected, said(archived)


def absorb(root: Path, change: str, expected: int = 0) -> str:
    absorbed = specs(root, "--absorb", change)
    assert absorbed.returncode == expected, said(absorbed)
    return said(absorbed)


def read(root: Path, path: str = USE_CASE) -> str:
    return (root / path).read_text(encoding="utf-8")


def assert_whole(root: Path, path: str = USE_CASE) -> None:
    """The three checkers are empty on the project and the copies are fresh."""
    assert scenario_problems(read(root, path)) == []
    assert row_problems(root / "architecture") == []
    assert form_violations(read(root, path)) == []
    checked = specs(root, "--check")
    assert checked.returncode == 0, said(checked)


def test_validate_use_case(project):
    as_it_is = validate(project)
    assert as_it_is.returncode == 0, said(as_it_is)
    edit(
        project / COPY,
        "SHALL return an answer to each valid request and SHALL keep",
        "will return an answer to each valid request and will keep",
    )
    without_shall = validate(project)
    assert without_shall.returncode != 0, said(without_shall)
    assert "SHALL" in said(without_shall)


def test_templates_validate(project):
    template = project / "architecture/use-cases/from-template/spec.md"
    template.parent.mkdir()
    template.write_text(white_with_blue(), encoding="utf-8", newline="\n")
    projected = specs(project)
    assert projected.returncode == 0, said(projected)
    assert (project / "openspec/specs/from-template/spec.md").is_file()
    validated = validate(project)
    assert validated.returncode == 0, said(validated)


def test_archive_merges_into_use_case(project):
    archive(project, "add-rate-limit")
    absorb(project, "add-rate-limit")
    edit(project / TABLE, ",planned,add-rate-limit,", ",present,add-rate-limit,")
    assert "#### Scenario: UC-W1.E1a Too many requests" in read(project)
    assert "### Requirement: UC-B1.2 The service counts requests per client" in read(project)
    assert_whole(project)


NEW_USE_CASE = """\
## ADDED Requirements

### Requirement: UC-W2 A client cancels a request
The system SHALL stop working on a cancelled request.
**Level:** White · **Primary actor:** Client · **Scope:** the service

#### Scenario: UC-W2.MS Main success
- **WHEN** 1. the client cancels a request
- **THEN** the system stops working on it
"""
NEW_FILE = "architecture/use-cases/cancel-request/spec.md"


def add_row(root: Path, row: str) -> None:
    table = root / TABLE
    table.write_text(table.read_text(encoding="utf-8") + row + "\n", encoding="utf-8", newline="\n")


def test_archive_creates_new_use_case(project):
    add_row(
        project,
        "UC-W2,A client cancels a request,planned,add-cancel,Maria Ionescu,2026-12-21,"
        f"reviewed,The use case file reads as the client sees it.,{NEW_FILE},",
    )
    archive(project, "add-cancel", {"cancel-request": NEW_USE_CASE})
    absorb(project, "add-cancel")
    edit(project / TABLE, ",planned,add-cancel,", ",present,add-cancel,")

    broken = form_violations(read(project, NEW_FILE))
    assert len(broken) == 1, broken
    assert broken[0].startswith("title:"), broken
    text = read(project, NEW_FILE)
    title = text.split("\n", 1)[0]
    purpose = (
        text.split("## Purpose\n", 1)[1].lstrip("\n").split("\n", 1)[0]
    )  # OpenSpec may leave a blank line
    edit(project / NEW_FILE, title, "# UC-W2 A client cancels a request")
    edit(
        project / NEW_FILE,
        purpose,
        "A client withdraws a request and relies on the work on it to stop.",
    )
    projected = specs(project)
    assert projected.returncode == 0, said(projected)

    assert_whole(project, NEW_FILE)
    validated = validate(project)
    assert validated.returncode == 0, said(validated)


RENAMED = """\
## RENAMED Requirements
- FROM: `### Requirement: UC-W1 A client sends a request and gets an answer`
- TO: `### Requirement: UC-W1 A client asks and is answered`
"""


def test_rename_keeps_ids(project):
    archive(project, "rename-request", {"process-request": RENAMED})
    absorb(project, "rename-request")
    assert "### Requirement: UC-W1 A client asks and is answered" in read(project)
    assert "### Requirement: UC-W1 A client sends a request and gets an answer" not in read(project)
    assert "#### Scenario: UC-W1.E2a Invalid request" in read(project)
    assert scenario_problems(read(project)) == []
    assert row_problems(project / "architecture") == []


REMOVED = """\
## REMOVED Requirements

### Requirement: UC-B1.1 The service validates the request before it answers
**Reason**: The contract check moved to the gateway.
**Migration**: None.
"""


def test_removed_use_case_leaves_file(project):
    archive(project, "drop-validation", {"process-request": REMOVED})
    assert f"{Path(USE_CASE)}: removed UC-B1.1.MS" in absorb(project, "drop-validation")
    assert "UC-B1.1" not in read(project)
    assert scenario_problems(read(project)) == []
    broken = row_problems(project / "architecture")
    assert len(broken) == 1, broken
    assert broken[0][1].startswith("UC-B1.1: present"), broken
    row = next(
        line
        for line in read(project, TABLE).splitlines(keepends=True)
        if line.startswith("UC-B1.1,")
    )
    edit(project / TABLE, row, "")
    assert row_problems(project / "architecture") == []


# hand-written, one requirement; its folder sorts before process-request, so the abort writes nothing (P11)
BILLING = """\
# Billing

## Purpose
Bills are sent to every client once a month, as the contract with the client says.

## Requirements

### Requirement: Bills are sent
The system SHALL send a bill to each client.

#### Scenario: A month ends
- **WHEN** a month ends
- **THEN** each client gets a bill
"""
# OpenSpec refuses to remove a capability's last requirement, so the whole archive aborts
DROP_BILLING = """\
## REMOVED Requirements

### Requirement: Bills are sent
**Reason**: Billing moved away.
**Migration**: None.
"""


def test_aborted_archive_is_refused(project):
    billing = project / "openspec/specs/legacy-billing/spec.md"
    billing.parent.mkdir()
    billing.write_text(BILLING, encoding="utf-8", newline="\n")
    before = read(project)
    white = before[
        before.index("### Requirement: UC-W1") : before.index("### Requirement: UC-B1.1")
    ]
    modified = "## MODIFIED Requirements\n\n" + white.replace(
        "to each valid request", "to every request"
    )

    archive(
        project,
        "drop-billing",
        {"legacy-billing": DROP_BILLING, "process-request": modified},
        expected=1,
    )

    assert (project / "openspec/changes/drop-billing").is_dir()
    assert "drop-billing is not archived" in absorb(project, "drop-billing", expected=1)
    assert read(project) == before
