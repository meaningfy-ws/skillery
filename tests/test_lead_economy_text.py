"""Text invariants of lead-economy (openspec/changes/lead-economy, design.md Invariants, T-1).

INV-1: the compaction number is written only in guardrails' session-thresholds.json. INV-2: the
lead role runs on sonnet, the planner on fable (rule P-0021), and each lead agent's `model:` matches its role.
INV-3: guardrails section 5 owns the lead's model rule; epic-delivery only points to it. The
handover Prompt names the model to start on.
"""

import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
GUARDRAILS = ROOT / "skills" / "guardrails"
THRESHOLDS = GUARDRAILS / "assets" / "session-thresholds.json"
INVENTORY = GUARDRAILS / "assets" / "role-inventory.json"
TEXT_SUFFIXES = {".md", ".json", ".yaml", ".yml", ".py", ".ts", ".mjs"}
NUMBER_PATTERN = re.compile(
    r"100000|100 000|\b100k\b"
)  # lowercase k: "100K clients" is not a token count


def _frontmatter(path: Path) -> dict:
    parts = path.read_text(encoding="utf-8").split("---")
    assert len(parts) >= 3, f"{path}: no YAML frontmatter"
    return yaml.safe_load(parts[1])


def test_threshold_number_lives_in_data():
    data = json.loads(THRESHOLDS.read_text(encoding="utf-8"))
    value = data.get("compact_offer_tokens")
    assert isinstance(value, int), (
        f"{THRESHOLDS}: compact_offer_tokens must be the int 100000, found {value!r}"
    )
    assert value == 100000, (
        f"{THRESHOLDS}: compact_offer_tokens must be the int 100000, found {value!r}"
    )
    hits = []
    for path in sorted((ROOT / "skills").rglob("*")):
        if not path.is_file() or path.suffix not in TEXT_SUFFIXES or path == THRESHOLDS:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if NUMBER_PATTERN.search(text):
            hits.append(str(path.relative_to(ROOT)))
    assert not hits, f"the compaction number is restated outside session-thresholds.json: {hits}"


def test_lead_role_on_sonnet_planner_on_fable():
    roles = json.loads(INVENTORY.read_text(encoding="utf-8"))["roles"]
    assert roles["lead"]["model"] == "sonnet", f"lead role model is {roles['lead'].get('model')!r}"
    assert roles["planner"]["model"] == "fable", (
        f"planner role model is {roles['planner'].get('model')!r}"
    )
    wrong = []
    for name in roles["lead"]["agents"]:
        path = ROOT / "agents" / f"{name}.md"
        if path.is_file() and _frontmatter(path).get("model") != "sonnet":
            wrong.append(name)
    assert not wrong, f"lead agents not on model: sonnet: {wrong}"
    planner = _frontmatter(ROOT / "agents" / "epic-planner.md")
    assert planner.get("model") == "fable", f"epic-planner model is {planner.get('model')!r}"


def test_lead_rule_owned_by_guardrails():
    heading = "**The lead's model follows the appetite.**"
    text = (GUARDRAILS / "SKILL.md").read_text(encoding="utf-8")
    assert heading in text, "guardrails SKILL.md lacks the lead-model bullet"
    bullet = re.split(r"\n\s*- \*\*", text.split(heading, 1)[1], maxsplit=1)[0]
    for words in (
        "hard call",
        "model: opus",
        "**fable** for shaping and planning",
        "strongest model",
    ):
        assert words in bullet, f"the lead-model bullet lacks {words!r}"
    delivery = ROOT / "skills" / "epic-delivery"
    assert "model per appetite is guardrails §5's" in (delivery / "SKILL.md").read_text(
        encoding="utf-8"
    ), "epic-delivery SKILL.md does not point to guardrails §5 for the lead's model"
    restating = [
        str(p.relative_to(ROOT))
        for p in sorted(delivery.rglob("*"))
        if p.is_file()
        and p.suffix in TEXT_SUFFIXES
        and "sonnet leads" in p.read_text(encoding="utf-8")
    ]
    assert not restating, f"epic-delivery restates the lead rule: {restating}"


def test_shaping_workflow_phases_run_on_the_planner_model():
    roles = json.loads(INVENTORY.read_text(encoding="utf-8"))["roles"]
    path = ROOT / "skills" / "epic-planning" / "assets" / "workflows" / "epic-shaping.workflow.json"
    phases = json.loads(path.read_text(encoding="utf-8"))["phases"]
    planned = [p for p in phases if p.get("proponent") == "planner"]
    wrong = [p["id"] for p in planned if p.get("model") != roles["planner"]["model"]]
    assert planned, f"planner phases not on the planner's model: {wrong}"
    assert not wrong, f"planner phases not on the planner's model: {wrong}"


def test_handover_prompt_names_model():
    path = ROOT / "skills" / "epic-delivery" / "assets" / "templates" / "handover.md"
    text = path.read_text(encoding="utf-8")
    assert "## Prompt" in text, f"{path} has no '## Prompt' heading"
    prompt = text.split("## Prompt", 1)[1]
    assert "Start on <sonnet|opus> (guardrails §5)." in prompt, (
        "the handover Prompt does not name the model"
    )
