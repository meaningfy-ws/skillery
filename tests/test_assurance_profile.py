"""The assurance-profile data files: the registry (D-1, INV-3) and the five questions (D-9)."""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ASSETS = REPO / "skills" / "assurance-profile" / "assets"
MAKEFILE_TMPL = (
    REPO / "skills" / "project-setup" / "assets" / "templates" / "root" / "Makefile.tmpl"
)

LEVELS = ("off", "advisory", "enforced")
BY = ("make", "tester", "method")
KEBAB = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")


def _rows(path: Path) -> list[list[str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [line.split("\t") for line in lines if line.strip() and not line.startswith("#")]


def test_registry_rows_are_well_formed() -> None:
    rows = _rows(ASSETS / "tiers.tsv")
    assert rows
    ids = [r[0] for r in rows]
    assert len(ids) == len(set(ids))
    for row in rows:
        assert len(row) == 7, row
        id_, by, target, script, standard, critical, concept = row
        assert KEBAB.match(id_), id_
        assert by in BY, row
        assert (target != "-") == (by == "make"), row
        for level in (script, standard, critical):
            assert level in LEVELS, row
        rank = [LEVELS.index(x) for x in (script, standard, critical)]
        assert rank == sorted(rank), f"levels fall: {row}"
        assert concept.strip(), row


def test_every_make_target_is_a_makefile_target() -> None:
    template = MAKEFILE_TMPL.read_text(encoding="utf-8")
    declared = set(re.findall(r"^([A-Za-z][\w-]*):", template, flags=re.MULTILINE))
    targets = {r[2] for r in _rows(ASSETS / "tiers.tsv") if r[1] == "make"}
    assert targets
    assert targets <= declared, sorted(targets - declared)


def _enforced(tier: str) -> list[str]:
    col = {"script": 3, "standard": 4, "critical": 5}[tier]
    return [r[2] for r in _rows(ASSETS / "tiers.tsv") if r[1] == "make" and r[col] == "enforced"]


def test_standard_and_critical_check_lists_hold_check_integrity() -> None:
    assert "check-integrity" in _enforced("standard")
    assert "check-integrity" in _enforced("critical")
    assert "check-integrity" not in _enforced("script")
    template = MAKEFILE_TMPL.read_text(encoding="utf-8")
    assert "python3 scripts/quality/check_test_integrity.py $(BASE)" in template


def test_fit_levels_by_tier() -> None:  # source-changes D-7, DEC-7
    rows = _rows(ASSETS / "tiers.tsv")
    ids = [r[0] for r in rows]
    fit = rows[ids.index("model") + 1]
    assert fit == [
        "fit",
        "make",
        "check-fit",
        "off",
        "advisory",
        "enforced",
        "Fit of a development change to the source",
    ]


def test_model_levels_by_tier() -> None:  # artefact-governance D-3, DEC-5
    rows = _rows(ASSETS / "tiers.tsv")
    ids = [r[0] for r in rows]
    model = rows[ids.index("specs") + 1]
    assert model[:6] == ["model", "make", "check-models", "off", "enforced", "enforced"]


def test_records_targets() -> None:  # source-changes D-7, DEC-5
    template = MAKEFILE_TMPL.read_text(encoding="utf-8")
    declared = set(re.findall(r"^([A-Za-z][\w-]*):", template, flags=re.MULTILINE))
    assert {"check-fit", "records-flip"} <= declared
    assert "python3 scripts/quality/check_fit.py $(BASE) $(CHANGE)\n" in template
    assert (
        'python3 scripts/quality/flip_records.py "$(CHANGE)" architecture/modules/architecture/examples'
        " openspec/changes\n"
    ) in template
    assert "records.yaml openspec/changes\n" in template


def _tier(answers: set[int]) -> str:
    rows = _rows(ASSETS / "questions.tsv")
    given = {r[2] for r in rows if int(r[0]) in answers}
    return "critical" if "critical" in given else "standard" if "standard" in given else "script"


def test_questions_derive_a_tier() -> None:
    rows = _rows(ASSETS / "questions.tsv")
    assert [int(r[0]) for r in rows] == [1, 2, 3, 4, 5]
    assert all(len(r) == 3 and r[1].strip() for r in rows)
    assert {int(r[0]): r[2] for r in rows} == {
        1: "standard",
        2: "standard",
        3: "critical",
        4: "standard",
        5: "critical",
    }
    assert _tier(set()) == "script"
    assert _tier({1}) == "standard"
    assert _tier({5}) == "critical"
    assert _tier({1, 3}) == "critical"
