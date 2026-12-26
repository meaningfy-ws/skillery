"""The architecture Make targets (change architecture-as-docs, task 3.2, D-5, DEC-15).

Each test runs the repository's Makefile in a temporary tree holding the copied component, the
schema and the template scripts, so no test writes into the checkout.
"""

import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = "skills/project-setup/assets/templates/quality"
SCHEMA = "quality/architecture-records"
EXAMPLES = "architecture/modules/architecture/examples"
READER = "A Reader"
USE_CASE = """### Requirement: UC-W1 Read a skill
The system SHALL show a skill.

#### Scenario: UC-W1.MS the skill is shown
- **WHEN** a person asks
- **THEN** the skill is shown
"""


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    shutil.copy(ROOT / "Makefile", tmp_path)
    for folder in ("architecture", "openspec/specs", SCHEMA, SCRIPTS):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    (tmp_path / "openspec" / "changes").mkdir(parents=True)
    shutil.copy(ROOT / "openspec" / "architecture-read-back.txt", tmp_path / "openspec")
    # the targets source .venv/bin/activate: a stub putting the interpreter under test first on
    # PATH, so no repository .venv is needed (CI runs pytest before it creates one)
    activate = tmp_path / ".venv" / "bin" / "activate"
    activate.parent.mkdir(parents=True)
    activate.write_text(
        f'PATH={shlex.quote(str(Path(sys.executable).parent))}:"$PATH"\n', encoding="utf-8"
    )
    return tmp_path


def make(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["make", "--no-print-directory", *args], cwd=repo, capture_output=True, text=True
    )


def output(run: subprocess.CompletedProcess) -> str:
    return run.stdout + run.stderr


def edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new), encoding="utf-8")


def add_use_case(repo: Path) -> Path:
    use_case = repo / "architecture" / "use-cases" / "read-a-skill" / "spec.md"
    use_case.parent.mkdir(parents=True)
    use_case.write_text(USE_CASE, encoding="utf-8")
    with (repo / EXAMPLES / "use-cases.csv").open("a", encoding="utf-8") as table:
        table.write("UC-W1,Read a skill,draft,,,,,,architecture/use-cases/read-a-skill/spec.md,\n")
    return use_case


@pytest.mark.parametrize("target", ["check-records", "records-rdf", "check-specs", "specs-project"])
def test_target_passes_on_the_copied_component(repo, target):
    run = make(repo, target)

    assert run.returncode == 0, output(run)


def test_records_rdf_writes_the_turtle_under_build(repo):
    make(repo, "records-rdf")

    assert "ADR-0001" in (repo / "build" / "architecture.ttl").read_text(encoding="utf-8")


def test_page_read_records_a_listed_reader(repo):
    (repo / "architecture" / "readers.txt").write_text(f"{READER}\n", encoding="utf-8")

    run = make(repo, "page-read", f"READER={READER}")

    assert run.returncode == 0, output(run)
    assert READER in (repo / "openspec" / "architecture-read-back.txt").read_text(encoding="utf-8")


def test_check_records_fails_unknown_relation(repo):
    edit(repo / EXAMPLES / "drivers.csv", "ADR-0001", "ADR-9999")

    run = make(repo, "check-records")

    # make reports the script's status 1 as "Error 1"
    assert run.returncode != 0, output(run)
    assert "Error 1" in run.stderr, output(run)
    assert "cites ADR-9999" in run.stdout


def test_present_row_needs_listed_reader(repo):
    with (repo / EXAMPLES / "decisions.csv").open("a", encoding="utf-8") as table:
        table.write("ADR-9999,A row,present,,Nobody,2026-12-24,reviewed,Read it.,L1,,\n")

    run = make(repo, "check-records")

    assert run.returncode != 0, output(run)
    assert "Error 1" in run.stderr, output(run)
    assert "Nobody is not on readers.txt" in run.stdout


def test_check_specs_fails_stale_projection(repo):
    use_case = add_use_case(repo)
    assert make(repo, "specs-project").returncode == 0
    assert make(repo, "check-specs").returncode == 0
    edit(use_case, "show a skill", "list a skill")

    run = make(repo, "check-specs")

    assert run.returncode != 0, output(run)
    assert "Error 1" in run.stderr, output(run)
    assert "stale" in run.stdout


def test_projection_leaves_foreign_specs(repo):
    add_use_case(repo)
    foreign = repo / "openspec" / "specs" / "other" / "spec.md"
    foreign.parent.mkdir(parents=True)
    foreign.write_text("# other\n", encoding="utf-8")

    run = make(repo, "specs-project")

    assert run.returncode == 0, output(run)
    assert foreign.read_text(encoding="utf-8") == "# other\n"


def test_the_check_scripts_have_no_copy():
    """Spec architecture-records, "No copy of the check scripts"."""
    assert not (ROOT / "scripts/quality").exists()
    assert f"{SCRIPTS}/check_records.py" in make(ROOT, "--dry-run", "check-records").stdout


def test_validate_checks_the_records_and_never_records_a_reading():
    run = make(ROOT, "--dry-run", "validate")

    assert "check_records.py" in run.stdout
    assert "--record" not in run.stdout
