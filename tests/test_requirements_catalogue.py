"""Structural gate for the requirements catalogue (economy-rules D-1, D-3, INV-1).

The catalogue is `skills/guardrails/assets/requirements.yaml`: four skill
`types:` and the `requirements:` list. The checks below run on the real file
and, through `validate`, on synthetic entries so each failure path is proven.
"""

import re
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
CATALOGUE = REPO / "skills/guardrails/assets/requirements.yaml"

ID_PATTERN = re.compile(r"^(MP-[1-9]|R[12]|SK-\d+|BU-\d+|CO-\d+|SY-\d+|C\d|LI-\d+)$")
FAMILIES = {"MP", "R", "SK", "BU", "CO", "SY", "C", "LI"}
LEVELS = {
    "skillery", "core", "bundle", "skill", "methodology",
    "practice", "policy", "template", "linter", "activity",
}
ENFORCEMENT = {"hook", "lint", "reviewer", "scenario", "navigator"}
SOURCES = {"handbook", "proposed", "assigned", "audit"}
NOTE_SOURCES = {"proposed", "assigned"}
FIELDS = ("id", "family", "statement", "level", "enforcement", "source")
TYPE_FIELDS = ("name", "answers", "loaded", "holds")
TYPE_NAMES = {"Methodology", "Practice", "Policy", "Template"}
MAX_STATEMENT = 160


def validate(data):
    """Return the list of structural errors of a loaded catalogue."""
    errors = []
    types = data.get("types") or []
    if len(types) != 4 or {t.get("name") for t in types} != TYPE_NAMES:
        errors.append("types: exactly the four types Methodology, Practice, Policy, Template")
    for t in types:
        for field in TYPE_FIELDS:
            if not str(t.get(field) or "").strip():
                errors.append(f"type {t.get('name')}: missing {field}")
    seen = set()
    for entry in data.get("requirements") or []:
        rid = entry.get("id")
        if not isinstance(rid, str) or not ID_PATTERN.match(rid):
            errors.append(f"{rid}: id does not match the pattern")
        if rid in seen:
            errors.append(f"{rid}: duplicate id")
        seen.add(rid)
        for field in FIELDS:
            if entry.get(field) in (None, "", []):
                errors.append(f"{rid}: missing {field}")
        if entry.get("family") not in FAMILIES:
            errors.append(f"{rid}: family outside the set")
        statement = entry.get("statement") or ""
        if "\n" in statement.strip() or len(statement) > MAX_STATEMENT:
            errors.append(f"{rid}: statement must be one line of at most {MAX_STATEMENT}")
        if entry.get("level") not in LEVELS:
            errors.append(f"{rid}: level outside the set")
        enforcement = entry.get("enforcement")
        if not isinstance(enforcement, list) or not set(enforcement) <= ENFORCEMENT:
            errors.append(f"{rid}: enforcement outside the set")
        if entry.get("source") not in SOURCES:
            errors.append(f"{rid}: source outside the set")
        if entry.get("source") in NOTE_SOURCES and not str(entry.get("note") or "").strip():
            errors.append(f"{rid}: note required for source {entry.get('source')}")
    return errors


def _types():
    return [
        {"name": n, "answers": "a", "loaded": "l", "holds": "h"}
        for n in sorted(TYPE_NAMES)
    ]


def _entry(**over):
    entry = {
        "id": "SK-1", "family": "SK", "statement": "One line.", "level": "skill",
        "enforcement": ["lint"], "source": "handbook",
    }
    entry.update(over)
    return entry


def _data(*entries, types=None):
    return {"types": _types() if types is None else types, "requirements": list(entries)}


def test_real_catalogue_is_structurally_valid():
    data = yaml.safe_load(CATALOGUE.read_text(encoding="utf-8"))
    assert validate(data) == []


def test_real_catalogue_has_four_types_from_the_handbook():
    data = yaml.safe_load(CATALOGUE.read_text(encoding="utf-8"))
    assert [t["name"] for t in data["types"]] == ["Methodology", "Practice", "Policy", "Template"]


def test_a_valid_entry_passes():
    assert validate(_data(_entry())) == []


def test_missing_field_fails():
    entry = _entry()
    del entry["level"]
    assert any("missing level" in e for e in validate(_data(entry)))


def test_bad_id_pattern_fails():
    assert any("pattern" in e for e in validate(_data(_entry(id="SK-x"))))
    assert any("pattern" in e for e in validate(_data(_entry(id="R3", family="R"))))


def test_statement_must_be_one_short_line():
    assert validate(_data(_entry(statement="a\nb")))
    assert validate(_data(_entry(statement="x" * 161)))
    assert validate(_data(_entry(statement="x" * 160))) == []


def test_level_enforcement_source_sets():
    assert any("level" in e for e in validate(_data(_entry(level="galaxy"))))
    assert any("enforcement" in e for e in validate(_data(_entry(enforcement=["magic"]))))
    assert any("source" in e for e in validate(_data(_entry(source="rumour"))))


def test_exactly_four_types():
    assert validate(_data(types=_types()[:3]))
    assert validate(_data(types=_types() + [{"name": "Extra"}]))


def test_note_required_for_proposed_and_assigned():
    for source in NOTE_SOURCES:
        assert any("note required" in e for e in validate(_data(_entry(source=source))))
        assert validate(_data(_entry(source=source, note="basis"))) == []
    assert validate(_data(_entry(source="handbook"))) == []
