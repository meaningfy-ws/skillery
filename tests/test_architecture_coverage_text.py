"""The prose of architecture-coverage: the skills, the how-to, the CHANGELOG and the spec (D-5 to D-7)."""

import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHITECTURE = ROOT / "skills/architecture"
SKILL = ARCHITECTURE / "SKILL.md"
HOW_TO = ROOT / "docs/modules/ROOT/pages/bundles/meaningfy-building/architecture-records.adoc"

_spec = importlib.util.spec_from_file_location(
    "check_records", ROOT / "skills/project-setup/assets/templates/quality/check_records.py"
)
check_records = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_records)


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _paragraph(path: Path, start: str) -> str:
    return next(line for line in _text(path).splitlines() if line.startswith(start))


def test_skill_names_the_record_kinds_and_the_risk_rule():
    records = _paragraph(SKILL, "**Records.**")
    for kind in (
        "Stakeholders",
        "drivers",
        "decisions",
        "contracts",
        "components",
        "nodes",
        "rules",
        "risks with debts and threats",
    ):
        assert kind in records, kind
    for phrase in (
        "relation cells, not prose",
        "a planned row beside it",
        "A development change does not edit `risks.csv`",
        "`RISK-n`",
        "`RK` row, then its only home",
        "by a follow-up change",
    ):
        assert phrase in records, phrase
    assert "the deployment view is `nodes.csv` and each component's `runs_on`" in _text(SKILL)


def test_references_name_the_new_cells():
    """The references say when the new rows and cells are written."""
    page = " ".join(_text(ARCHITECTURE / "references/architecture-index-page.md").split())
    for phrase in (
        "**Stakeholders**, then **Architecture drivers.**",
        "**Deployment.** Included: the nodes, then the components (`runs_on`).",
        "**Risks, debts and threats.**",
        "`priority`, 1 first",
        "`mitigated_by` or `guarded_by` is a gap",
        "**Cross-cutting rules.**",
        "with which access check (the contract's `guarded_by`",
        "a way past it is a `threat` row",
    ):
        assert phrase in page, phrase
    checklist = _text(ARCHITECTURE / "references/business-requirements-to-architecture.md")
    for phrase in ("(`owned_by`, a `stakeholders.csv` row)", "Drivers prioritised (`priority`)"):
        assert phrase in checklist, phrase


def test_homes_place_standing_risks_in_the_records():
    rows = (
        _text(ROOT / "skills/living-specification/SKILL.md").split("Homes today", 1)[1].splitlines()
    )
    records = next(row for row in rows if "record tables" in row)
    for phrase in (
        "Stakeholders",
        "nodes",
        "standing risks, debts and threats",
        "`make check-records`",
    ):
        assert phrase in records, phrase
    assert not re.search(r"\b(\d+|seven|eight|nine) record tables", records)  # a count goes stale
    assert any(row.startswith("| A change's risks (`RISK-n`) and invariants |") for row in rows)


def test_homes_name_the_owner_of_the_screen_rows():
    """#880: `product-discovery` owns the life of a screen row."""
    rows = (
        _text(ROOT / "skills/living-specification/SKILL.md").split("Homes today", 1)[1].splitlines()
    )
    records = next(row for row in rows if "record tables" in row)
    assert (
        records.strip("| ").split("|")[-1].strip()
        == "`architecture`; screen rows `product-discovery`"
    )


def test_how_to_lists_every_table():
    listed = re.findall(r"^\| `([a-z-]+\.csv)`$", _text(HOW_TO), re.M)
    assert sorted(listed) == sorted(check_records.TABLES)


def test_how_to_orders_the_move():
    """A project with the records layout moves in this order, or the check or the page breaks."""
    move = _text(HOW_TO).split("\n== Move an existing project", 1)[1]
    step = " ".join(move.split("already has the records layout", 1)[1].split())
    step = step.replace("`+", "`").replace("+`", "`")  # AsciiDoc's literal code span
    marks = (
        "`QUALITY_VERSION`",
        "`check_records.py` and `render_records.py`",
        "header-only tables",
        "Unresolved include directive",
        "new columns",
        "four sections",
    )
    at = [step.find(mark) for mark in marks]
    assert -1 not in at, dict(zip(marks, at, strict=False))
    assert at == sorted(at), dict(zip(marks, at, strict=False))


def test_changelog_names_the_new_tables():
    since = _text(ROOT / "CHANGELOG.md").split("## [Unreleased]", 1)[1].split("\n## [4.6.0]", 1)[0]
    line = next((ln for ln in since.splitlines() if "`nodes.csv`" in ln), "")
    for name in ("`stakeholders.csv`", "`risks.csv`", "`rules.csv`"):
        assert name in line, name


def _records_spec() -> str:
    """The living spec and every open change's delta of it (an archive replaces a whole requirement)."""
    spec = "specs/architecture-records/spec.md"
    paths = [ROOT / "openspec" / spec, *sorted((ROOT / "openspec/changes").glob(f"*/{spec}"))]
    return "\n".join(_text(path) for path in paths if path.is_file())


def _unnamed(spec: str) -> list[str]:
    """The tables and relation slots the check knows and the spec text does not name."""
    slots = [slot for relations in check_records.RELATIONS.values() for slot in relations]
    return [name for name in [*check_records.TABLES, *slots] if f"`{name}`" not in spec]


def test_spec_names_every_table():
    assert _unnamed(_records_spec()) == []


def test_a_spec_without_a_table_is_reported():
    assert _unnamed(_records_spec().replace("`nodes.csv`", "")) == ["nodes.csv"]
