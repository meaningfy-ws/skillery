"""The record queries (templates/quality/records-*.rq) on rendered copies of the sample project.

Design D-10. Each test seeds rows in a copy; the fixture is never edited.
"""
from pathlib import Path

from tests.test_check_records import append, change, copy_set, read_table, write_table
from tests.test_render_records import BASE, ROOT, graph_of, render

QUERIES = ROOT / "skills/project-setup/assets/templates/quality"
READ = {"read_by": "Maria Ionescu", "read_on": "2026-12-21",
        "confirmation_strength": "checked", "confirmation": "make test-new"}
ADR_FILE = "decisions/adr-0001-record-architecture-decisions.adoc"
UC_FILE = "architecture/use-cases/process-request/spec.md"


def seed(arch: Path, name: str, record: str, status: str = "present", **cells) -> None:
    realised = {"realised_by": "add-rate-limit"} if status == "planned" else {}
    append(arch, name, id=record, title=f"Seeded {record}", status=status, **realised, **READ, **cells)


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
