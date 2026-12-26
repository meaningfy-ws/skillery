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
    "skillery",
    "core",
    "bundle",
    "skill",
    "methodology",
    "practice",
    "policy",
    "template",
    "linter",
    "activity",
}
ENFORCEMENT = {"hook", "lint", "reviewer", "scenario", "navigator"}
SOURCES = {"handbook", "proposed", "assigned", "audit"}
NOTE_SOURCES = {"proposed", "assigned"}
FIELDS = ("id", "family", "statement", "level", "enforcement", "source")
TYPE_FIELDS = ("name", "answers", "loaded", "holds")
TYPE_NAMES = {"Methodology", "Practice", "Policy", "Template"}
MAX_STATEMENT = 160


def _field_errors(entry, rid, errors):
    for field in FIELDS:
        if entry.get(field) in (None, "", []):
            errors.append(f"{rid}: missing {field}")
    if entry.get("family") not in list(FAMILIES):  # a list, so an unhashable value is reported
        errors.append(f"{rid}: family outside the set")
    statement = entry.get("statement") or ""
    if "\n" in statement.strip() or len(statement) > MAX_STATEMENT:
        errors.append(f"{rid}: statement must be one line of at most {MAX_STATEMENT}")
    if entry.get("level") not in list(LEVELS):
        errors.append(f"{rid}: level outside the set")
    enforcement = entry.get("enforcement")
    if not isinstance(enforcement, list) or not set(enforcement) <= ENFORCEMENT:
        errors.append(f"{rid}: enforcement outside the set")
    if entry.get("source") not in list(SOURCES):
        errors.append(f"{rid}: source outside the set")
    if entry.get("source") in list(NOTE_SOURCES) and not str(entry.get("note") or "").strip():
        errors.append(f"{rid}: note required for source {entry.get('source')}")


def validate(data):
    """Return the list of structural errors of a loaded catalogue."""
    errors = []
    data = data or {}  # an empty file loads as None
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
        _field_errors(entry, rid, errors)
    return errors


def _types():
    return [{"name": n, "answers": "a", "loaded": "l", "holds": "h"} for n in sorted(TYPE_NAMES)]


def _entry(**over):
    entry = {
        "id": "SK-1",
        "family": "SK",
        "statement": "One line.",
        "level": "skill",
        "enforcement": ["lint"],
        "source": "handbook",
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


def test_an_empty_file_and_a_list_valued_field_are_reported_not_raised():
    assert any("types" in e for e in validate(None))
    for field in ("family", "level", "source"):
        assert any(
            f"{field} outside" in e for e in validate(_data(_entry(**{field: ["skill"]})))
        ), field


def test_exactly_four_types():
    assert validate(_data(types=_types()[:3]))
    assert validate(_data(types=_types() + [{"name": "Extra"}]))


def test_duplicate_id_fails_create_and_bulk():
    assert any("duplicate" in e for e in validate(_data(_entry(), _entry())))
    rows = [_entry(id=f"SK-{n}") for n in (1, 2, 3)] + [_entry(id="SK-2")]
    assert any("SK-2: duplicate" in e for e in validate(_data(*rows)))


def test_pattern_rejects_near_misses():
    for bad in ("MP-0", "MP-10", "R10", "R0", "SK-", "C", "sk-1", "LI1"):
        assert any("pattern" in e for e in validate(_data(_entry(id=bad)))), bad
    for good in ("MP-4", "R2", "SK-12", "BU-5", "CO-6", "SY-6", "C6", "LI-10"):
        assert not any("pattern" in e for e in validate(_data(_entry(id=good)))), good


def _real():
    data = yaml.safe_load(CATALOGUE.read_text(encoding="utf-8"))
    return {e["id"]: e for e in data["requirements"]}


def test_skill_type_names_equal_catalogue_type_names():
    """skill-types INV-5: `skill_facets.type` in facets.yaml and `types:` here name the same four.
    The catalogue capitalises its names (Methodology); facets.yaml keys are lower case."""
    catalogue = yaml.safe_load(CATALOGUE.read_text(encoding="utf-8"))
    facets = yaml.safe_load((REPO / "facets.yaml").read_text(encoding="utf-8"))
    assert {t["name"].lower() for t in catalogue["types"]} == set(facets["skill_facets"]["type"])


def test_real_meta_principle_and_skillery_rules_are_present():
    entries = _real()
    for rid in ("MP-1", "MP-2", "MP-3", "MP-4", "R1", "R2"):
        assert rid in entries, rid
    assert all(entries[f"MP-{n}"]["source"] == "assigned" for n in range(1, 5))
    assert all(entries[r]["source"] == "handbook" for r in ("R1", "R2"))


def test_real_assigned_notes_use_the_d1_form():
    form = re.compile(r"^assigned by economy-rules DEC-5 \(X-3\): .+")
    for n in range(1, 5):
        assert form.match(_real()[f"MP-{n}"]["note"])


def test_real_r1_statement_names_the_escalated_model_spend():
    statement = _real()["R1"]["statement"].lower()
    assert "model spend" in statement
    assert "escalat" in statement


def test_real_catalogue_holds_exactly_the_d2_id_set():
    expected = (
        {f"MP-{n}" for n in range(1, 5)}
        | {"R1", "R2"}
        | {f"SK-{n}" for n in range(1, 13)}
        | {f"BU-{n}" for n in range(1, 6)}
        | {f"CO-{n}" for n in range(1, 7)}
        | {f"SY-{n}" for n in range(1, 7)}
        | {f"C{n}" for n in range(1, 7)}
        | {f"LI-{n}" for n in range(1, 11)}
    )
    assert set(_real()) == expected
    assert len(_real()) == 51


def test_real_sources_follow_d2():
    entries = _real()
    proposed = {"SK-5", "SK-6", "SK-7", "SK-8"} | {f"BU-{n}" for n in range(1, 6)}
    for rid, entry in entries.items():
        if rid in proposed:
            assert entry["source"] == "proposed", rid
            assert entry["note"].startswith("proposed by the lead from "), rid
        if rid == "SK-12":
            assert entry["source"] == "assigned"
            assert entry["note"].startswith("assigned by economy-rules DEC-5 (X-3): ")
        if entry["source"] == "handbook":
            assert not (entry["family"] in {"SK", "BU"} and rid in proposed)


def test_real_family_matches_id_prefix():
    for rid, entry in _real().items():
        assert re.match(r"^[A-Z]+", rid).group(0) == entry["family"], rid


GUARDRAILS = REPO / "skills/guardrails/SKILL.md"


def _led_ids(text):
    """Ids that lead a bullet, exactly as `- **<id>.**` (D-3)."""
    return set(re.findall(r"^\s*- \*\*((?:MP-\d|R\d+))\.\*\*", text, re.MULTILINE))


def test_anchor_matches_exact_id_only():
    assert _led_ids("- **R1.** x\n  - **MP-2.** y") == {"R1", "MP-2"}
    assert _led_ids("- **R10.** x") == {"R10"}
    assert "R1" not in _led_ids("- **R10.** x")
    assert _led_ids("- R1. not bold\n- text **R2.** mid") == set()


def test_guardrails_leads_each_mp_and_r_bullet_with_its_id():
    led = _led_ids(GUARDRAILS.read_text(encoding="utf-8"))
    for rid in ("MP-1", "MP-2", "MP-3", "MP-4", "R1", "R2"):
        assert rid in led, rid


def test_guardrails_no_four_eyes_checker_text_remains():
    text = GUARDRAILS.read_text(encoding="utf-8")
    assert "Four eyes on the work" not in text
    assert "fresh checker" not in text


def test_session_hygiene_clause_is_gone_from_rule_learner_and_guardrails():
    forbidden = "conflicts with session hygiene"
    for rel in (
        "skills/rule-learner/SKILL.md",
        "skills/rule-learner/references/approval-card.md",
        "skills/guardrails/SKILL.md",
    ):
        assert forbidden not in (REPO / rel).read_text(encoding="utf-8"), rel
    assert "L-10" not in (REPO / "skills/rule-learner/SKILL.md").read_text(encoding="utf-8")
    assert "`rule-learner` flags" not in GUARDRAILS.read_text(encoding="utf-8")


def test_guardrails_idle_bullet_says_reset_point_and_ends_the_turn():
    text = GUARDRAILS.read_text(encoding="utf-8")
    bullet = text[text.index("**A gap past the cache") :].split("\n  - **")[0]
    assert "reset point" in bullet
    assert "ends its turn" in bullet
    assert "`idle_reset_minutes`" in bullet
    assert not re.search(r"\d", bullet)


def test_idle_bullet_names_the_key_and_no_number_of_minutes():
    """Spec subagent-dispatch, scenario "The number is looked for in prose"."""
    text = GUARDRAILS.read_text(encoding="utf-8")
    start = text.index("**A gap past the cache")
    bullet = text[start:].split("\n  - **")[0]
    assert "`idle_reset_minutes`" in bullet
    assert not re.search(r"\d", bullet), "the idle bullet holds a digit"
    assert not re.search(r"minutes?\b", bullet.replace("`idle_reset_minutes`", ""))


DOC = REPO / "docs/modules/ROOT/pages/development/token-economy.adoc"
OWNERSHIP = REPO / "tests/ownership.yaml"
CITED_ID = re.compile(r"\b(?:MP-\d+|R\d+|SK-\d+|BU-\d+|CO-\d+|SY-\d+|C\d+|LI-\d+)\b")


def _unresolved(text, known):
    """Ids the text cites that the catalogue does not hold (INV-1)."""
    return sorted(set(CITED_ID.findall(text)) - set(known))


def test_citation_check_flags_an_id_with_no_entry():
    assert _unresolved("see SK-5 and BU-6", {"SK-5"}) == ["BU-6"]
    assert _unresolved("see SK-5, R1", {"SK-5", "R1"}) == []


def test_token_economy_doc_cites_only_catalogue_ids():
    text = DOC.read_text(encoding="utf-8")
    assert CITED_ID.search(text), "the doc cites no id"
    assert _unresolved(text, _real()) == []


def test_token_economy_doc_holds_none_of_the_guardrails_rule_phrases():
    """INV-2: the doc cites R1, R2 and the meta principle by id; it never restates them."""
    caps = yaml.safe_load(OWNERSHIP.read_text(encoding="utf-8"))["capabilities"]
    patterns = [p for c in caps if c["owner"] == "guardrails" for p in c["claim_patterns"]]
    assert patterns
    text = DOC.read_text(encoding="utf-8")
    for pattern in patterns:
        assert not re.search(pattern, text, re.IGNORECASE), pattern


def test_the_r1_claim_is_caught_as_the_handbook_and_the_catalogue_write_it():
    caps = yaml.safe_load(OWNERSHIP.read_text(encoding="utf-8"))["capabilities"]
    (patterns,) = [c["claim_patterns"] for c in caps if c["tag"] == "decide-by-recommendation"]
    assert any(
        re.search(p, _real()["R1"]["statement"], re.IGNORECASE) for p in patterns if "Decide" in p
    )


def test_note_required_for_proposed_and_assigned():
    for source in NOTE_SOURCES:
        assert any("note required" in e for e in validate(_data(_entry(source=source))))
        assert validate(_data(_entry(source=source, note="basis"))) == []
    assert validate(_data(_entry(source="handbook"))) == []
