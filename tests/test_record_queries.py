"""The record queries (templates/quality/records-*.rq) on rendered copies of the sample project.

Design D-10. Each test seeds rows in a copy; the fixture is never edited.
"""

import re
import shlex
import shutil
import subprocess
from pathlib import Path

from tests.test_check_records import (
    FIXTURE,
    append,
    change,
    copy_set,
    read_table,
    write_table,
)
from tests.test_derive_importlinter import shop  # noqa: F401  (fixture: a product scaffold, stub uv)
from tests.test_render_records import BASE, ROOT, graph_of, render

QUERIES = ROOT / "skills/project-setup/assets/templates/quality"
READ = {
    "read_by": "Maria Ionescu",
    "read_on": "2026-12-21",
    "confirmation_strength": "checked",
    "confirmation": "make test-new",
}
ADR_FILE = "decisions/adr-0001-record-architecture-decisions.adoc"
UC_FILE = "architecture/use-cases/process-request/spec.md"


def seed(arch: Path, name: str, record: str, status: str = "present", **cells) -> None:
    realised = {"realised_by": "add-rate-limit"} if status == "planned" else {}
    append(
        arch, name, id=record, title=f"Seeded {record}", status=status, **realised, **READ, **cells
    )


def answer(arch: Path, name: str) -> list[tuple[str, ...]]:
    out = arch.parent / "records.ttl"
    result = render(arch, out)
    assert (result.stderr, result.returncode) == ("", 0), result.stderr
    rows = graph_of(out).query((QUERIES / name).read_text(encoding="utf-8"))
    return [tuple(str(cell).removeprefix(BASE) for cell in row) for row in rows]


def test_unshaped_decisions(tmp_path):
    arch = copy_set(tmp_path)
    seed(arch, "decisions.csv", "ADR-0002", file=ADR_FILE)
    name = "records-unshaped-decisions.rq"
    assert answer(arch, name) == [("ADR-0002",)]
    seed(arch, "drivers.csv", "DR-8", status="draft", shapes="ADR-0002", source="Audit")
    assert answer(arch, name) == [("ADR-0002",)]
    seed(arch, "drivers.csv", "DR-9", status="planned", shapes="ADR-0002", source="Audit")
    assert answer(arch, name) == []


def test_unrefined_use_cases(tmp_path):
    arch = copy_set(tmp_path)
    seed(arch, "use-cases.csv", "UC-W2", file=UC_FILE)
    name = "records-unrefined-use-cases.rq"
    assert answer(arch, name) == [("UC-W2",)]
    seed(arch, "use-cases.csv", "UC-B2.1", status="draft", file=UC_FILE, refines="UC-W2")
    assert answer(arch, name) == [("UC-W2",)]
    seed(arch, "use-cases.csv", "UC-B2.2", status="planned", file=UC_FILE, refines="UC-W2")
    assert answer(arch, name) == []


def test_dependent_components(tmp_path):
    arch = copy_set(tmp_path)
    seed(arch, "components.csv", "C-3", depends_on="C-2")
    name = "records-dependent-components.rq"
    pairs = [("C-1", "C-2"), ("C-1", "C-3"), ("C-2", "C-3")]
    assert answer(arch, name) == pairs
    seed(arch, "components.csv", "C-4", status="draft", depends_on="C-3")
    seed(arch, "components.csv", "C-5", status="planned", depends_on="C-3")
    assert answer(arch, name) == pairs


def test_dependent_components_stop_at_a_component_that_is_not_present(tmp_path):
    arch = copy_set(tmp_path)
    for middle, status, dependent in (("C-3", "draft", "C-4"), ("C-5", "planned", "C-6")):
        seed(arch, "components.csv", middle, status=status, depends_on="C-1")
        seed(arch, "components.csv", dependent, depends_on=middle)
    name = "records-dependent-components.rq"
    pairs = [("C-1", "C-2")]
    assert answer(arch, name) == pairs
    seed(arch, "components.csv", "C-7", depends_on="C-2")
    seed(arch, "components.csv", "C-8", depends_on="C-7")
    assert answer(arch, name) == [
        *pairs,
        ("C-1", "C-7"),
        ("C-1", "C-8"),
        ("C-2", "C-7"),
        ("C-2", "C-8"),
        ("C-7", "C-8"),
    ]


def test_superseded_decisions(tmp_path):
    arch = copy_set(tmp_path)
    seed(arch, "decisions.csv", "ADR-0002", file=ADR_FILE, supersedes="ADR-0001")
    name = "records-superseded-decisions.rq"
    assert answer(arch, name) == [("ADR-0001",)]
    seed(arch, "decisions.csv", "ADR-0003", status="draft", file=ADR_FILE, supersedes="ADR-0002")
    seed(arch, "decisions.csv", "ADR-0004", status="planned", file=ADR_FILE, supersedes="ADR-0002")
    assert answer(arch, name) == [("ADR-0001",)]


def test_unguarded_contracts(tmp_path):
    arch = copy_set(tmp_path)
    name = "records-unguarded-contracts.rq"
    change(arch, "contracts.csv", "CT-1", guarded_by="")
    assert answer(arch, name) == [("CT-1",)]
    seed(arch, "rules.csv", "XC-2", status="draft")
    change(arch, "contracts.csv", "CT-1", guarded_by="XC-2")
    assert answer(arch, name) == [("CT-1",)]
    seed(arch, "rules.csv", "XC-3", status="planned")
    change(arch, "contracts.csv", "CT-1", guarded_by="XC-3")
    assert answer(arch, name) == []


def test_unmitigated_threats(tmp_path):
    arch = copy_set(tmp_path)
    for record, kind in (("RK-2", "threat"), ("RK-3", "debt"), ("RK-4", "risk")):
        seed(arch, "risks.csv", record, kind=kind, priority="1", measure="Watched", concerns="C-1")
    name = "records-unmitigated-threats.rq"
    assert answer(arch, name) == [("RK-2",)]
    seed(arch, "rules.csv", "XC-2", status="draft")
    change(arch, "risks.csv", "RK-2", mitigated_by="XC-2")
    assert answer(arch, name) == [("RK-2",)]
    seed(arch, "rules.csv", "XC-3", status="planned")
    change(arch, "risks.csv", "RK-2", mitigated_by="XC-3")
    assert answer(arch, name) == []


def test_unserved_use_cases(tmp_path):
    arch = copy_set(tmp_path)
    header, _ = read_table(arch, "screens.csv")
    write_table(arch, "screens.csv", header, [])
    seed(arch, "screens.csv", "SC-1", status="planned", serves="UC-B1.1")
    seed(arch, "use-cases.csv", "UC-W2", file=UC_FILE)
    name = "records-unserved-use-cases.rq"
    assert answer(arch, name) == [("UC-W2",)]
    seed(arch, "screens.csv", "SC-2", status="draft", serves="UC-W2")
    assert answer(arch, name) == [("UC-W2",)]
    seed(arch, "screens.csv", "SC-3", status="planned", serves="UC-W2")
    assert answer(arch, name) == []


def test_installed_query_runs(shop, tmp_path):  # noqa: F811
    template, env = shop
    repo = tmp_path / "repo"
    shutil.copytree(template, repo)
    # over the scaffold's architecture/, so its page stays: check-records wants one, read
    for folder in ("architecture", "contracts", "openspec"):
        shutil.copytree(FIXTURE.parent / folder, repo / folder, dirs_exist_ok=True)
    seed(repo / "architecture", "decisions.csv", "ADR-0002", file=ADR_FILE)
    shutil.copytree(ROOT / "quality", repo / ".quality")
    version = re.search(
        r"^QUALITY_VERSION\s*=\s*(\S+)",
        (repo / "Makefile").read_text(encoding="utf-8"),
        re.MULTILINE,
    )
    (repo / ".quality/.version").write_text(f"{version.group(1)}\n", encoding="utf-8")

    def run(command: list[str]) -> str:
        result = subprocess.run(
            command, cwd=repo, env=env, capture_output=True, text=True, check=False
        )
        assert result.returncode == 0, result.stdout + result.stderr
        return result.stdout

    run(["make", "page-read", "READER=Maria Ionescu"])
    run(["make", "records-rdf"])
    queries = sorted((repo / "scripts/quality").glob("records-*.rq"))
    answers = {
        q.name: run(shlex.split(q.read_text(encoding="utf-8").splitlines()[1].split("then ", 1)[1]))
        for q in queries
    }
    assert len(answers) == 7
    assert "architecture/ADR-0002" in answers["records-unshaped-decisions.rq"]
    assert "ADR-0001" not in answers["records-unshaped-decisions.rq"]
