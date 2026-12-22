"""The prose of architecture-coverage: the skills, the how-to, the CHANGELOG and the spec (D-5 to D-7)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHITECTURE = ROOT / "skills/architecture"
SKILL = ARCHITECTURE / "SKILL.md"


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _paragraph(path: Path, start: str) -> str:
    return next(line for line in _text(path).splitlines() if line.startswith(start))


def test_skill_names_the_record_kinds_and_the_risk_rule():
    records = _paragraph(SKILL, "**Records.**")
    for kind in ("Stakeholders", "drivers", "decisions", "contracts", "components", "nodes", "rules",
                 "risks with debts and threats"):
        assert kind in records, kind
    for phrase in ("relation cells, not prose", "a planned row beside it",
                   "A development change does not edit `risks.csv`", "`RISK-n`", "`RK` row, then its only home",
                   "by a follow-up change"):
        assert phrase in records, phrase
    assert "the deployment view is `nodes.csv` and each component's `runs_on`" in _text(SKILL)


def test_references_name_the_new_cells():
    """The references say when the new rows and cells are written."""
    page = " ".join(_text(ARCHITECTURE / "references/architecture-index-page.md").split())
    for phrase in ("**Stakeholders**, then **Architecture drivers.**",
                   "**Deployment.** Included: the nodes, then the components (`runs_on`).",
                   "**Risks, debts and threats.**", "`priority`, 1 first", "`mitigated_by` or `guarded_by` is a gap",
                   "**Cross-cutting rules.**", "with which access check (the contract's `guarded_by`",
                   "a way past it is a `threat` row"):
        assert phrase in page, phrase
    checklist = _text(ARCHITECTURE / "references/business-requirements-to-architecture.md")
    for phrase in ("(`owned_by`, a `stakeholders.csv` row)", "Drivers prioritised (`priority`)"):
        assert phrase in checklist, phrase
