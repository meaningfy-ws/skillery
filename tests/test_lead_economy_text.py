"""Text invariants of lead-economy (openspec/changes/lead-economy, design.md Invariants, T-1).

INV-1: the compaction number is written only in guardrails' session-thresholds.json. INV-2: the
planner role runs above the lead role, and each agent of the two matches its role (rule P-0022).
INV-3: guardrails section 5 owns the lead's model rule; epic-delivery only points to it. The
handover Prompt names the role whose model to start on; no workflow phase names a model.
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


def test_the_planner_runs_above_the_lead_and_each_agent_on_its_role_model():
    roles = json.loads(INVENTORY.read_text(encoding="utf-8"))["roles"]
    rank = json.loads(THRESHOLDS.read_text(encoding="utf-8"))["model_rank"]
    assert rank.index(roles["planner"]["model"]) > rank.index(roles["lead"]["model"])
    wrong = [
        name
        for role in ("lead", "planner")
        for name in roles[role]["agents"]
        if (path := ROOT / "agents" / f"{name}.md").is_file()
        and _frontmatter(path).get("model") != roles[role]["model"]
    ]
    assert not wrong, f"agents not on their role's model: {wrong}"


def test_lead_rule_owned_by_guardrails():
    heading = "**The lead's model follows the appetite.**"
    text = (GUARDRAILS / "SKILL.md").read_text(encoding="utf-8")
    assert heading in text, "guardrails SKILL.md lacks the lead-model bullet"
    bullet = re.split(r"\n\s*- \*\*", text.split(heading, 1)[1], maxsplit=1)[0]
    for words in (
        "`hard-call`",
        "`planner` for shaping and planning",
        "`lead` for delivery",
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


def test_no_default_workflow_phase_names_a_model():
    """The phase's `proponent` is its role, and the role inventory gives the role's model."""
    files = sorted((ROOT / "skills").glob("*/assets/workflows/*.workflow.json"))
    named = [
        f"{path.name}:{phase['id']}"
        for path in files
        for phase in json.loads(path.read_text(encoding="utf-8"))["phases"]
        if "model" in phase
    ]
    assert files
    assert not named, f"phases that name a model: {named}"


def test_handover_prompt_names_model():
    path = ROOT / "skills" / "epic-delivery" / "assets" / "templates" / "handover.md"
    text = path.read_text(encoding="utf-8")
    assert "## Prompt" in text, f"{path} has no '## Prompt' heading"
    prompt = text.split("## Prompt", 1)[1]
    assert "Start on the model of role <lead|planner> (guardrails §5)." in prompt, (
        "the handover Prompt does not name the role whose model to start on"
    )
