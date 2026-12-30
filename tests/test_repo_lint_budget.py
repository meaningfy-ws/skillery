"""The role inventory check (D-6, D-7, INV-1) and the appetite reader (D-9) of tools/repo_lint."""

import copy
import json
import random
from dataclasses import dataclass
from pathlib import Path

import pytest
import yaml

from tools.repo_lint import lint
from tools.repo_lint.checks import role_inventory

ROOT = Path(__file__).resolve().parents[1]
BUDGETS_ASSET = "skills/clarity-gate/assets/change-budgets.json"
BUDGETS = json.loads((ROOT / BUDGETS_ASSET).read_text(encoding="utf-8"))
INVENTORY_FILE = "skills/guardrails/assets/role-inventory.json"


def _row(model, agents, tools=None, **extra) -> dict:
    row = {
        "model": model,
        "agents": agents,
        "played_by": [],
        "spawn": "named",
        "bypass": [],
        "deny_commands": [],
        **extra,
    }
    if tools is not None:
        row["tools"] = {"allow": tools}
    return row


INVENTORY = {
    "bundles": ["meaningfy-core"],
    "models": {"opus": "claude-opus-9", "sonnet": "claude-sonnet-9"},
    "runs": {"classification": "sonnet"},
    "modes": {"spawn-model": "warn", "sandbox-bypass": "warn"},
    "command_families": {"git-write": ["git add"], "test-run": ["pytest"]},
    "every_subagent": {
        "deny_commands": [
            {"id": "kill-by-pattern", "match": ["pkill -f"], "message": "kill the pid"}
        ]
    },
    "roles": {
        "builder": _row(
            "sonnet",
            ["implementer", "implementer-two"],
            ["Read", "Edit", "mcp__serena__*"],
            effort="medium",
            bypass=["git-write", "test-run"],
        ),
        "lead": _row("opus", ["team-lead"], ["Read", "Agent"]),
        "explorer": _row("sonnet", ["scout"], ["Read"]),
    },
    "activities": [
        {"activity": "Read a file", "agents": ["lead"], "use": "`Read`", "fallback": "none"}
    ],
}


def _inventory(root: Path, inv: dict | None = None, raw: str | None = None) -> None:
    (root / "skills" / "guardrails" / "assets").mkdir(parents=True, exist_ok=True)
    (root / INVENTORY_FILE).write_text(
        raw if raw is not None else json.dumps(INVENTORY if inv is None else inv), encoding="utf-8"
    )


@dataclass(frozen=True)
class _Settings:
    effort: str | None = None
    tools: list | None = None


def _agent(root: Path, name: str, model: str | None, role: object = None, **settings) -> None:
    given = _Settings(**settings)
    fm: dict = {"name": name, "description": "x"}
    if model:
        fm["model"] = model
    if given.effort:
        fm["effort"] = given.effort
    if given.tools is not None:
        fm["tools"] = given.tools
    if role is not None:
        fm["metadata"] = {"role": role}
    (root / "agents").mkdir(exist_ok=True)
    (root / "agents" / f"{name}.md").write_text(
        f"---\n{yaml.safe_dump(fm, sort_keys=False)}---\nbody\n", encoding="utf-8"
    )


def _fleet(root: Path) -> None:
    """One conforming agent per inventory row."""
    _inventory(root)
    _agent(
        root,
        "implementer",
        "sonnet",
        "builder",
        effort="medium",
        tools=["Read", "Edit", "mcp__serena__find_symbol"],
    )
    _agent(
        root,
        "team-lead",
        "opus",
        "lead",
        tools=["Read", "Agent(checker, meaningfy-building:checker)"],
    )
    _agent(root, "scout", "sonnet", "explorer", tools=["Read"])


def _changed(**roles_edit) -> dict:
    inv = copy.deepcopy(INVENTORY)
    for role, edit in roles_edit.items():
        inv["roles"][role].update(edit)
    return inv


def test_agents_matching_the_inventory_pass(tmp_path):
    _fleet(tmp_path)
    assert lint.role_inventory(tmp_path) == []


def test_model_that_differs_from_the_inventory_names_agent_and_role(tmp_path):
    _fleet(tmp_path)
    _agent(tmp_path, "implementer", "opus", "builder", effort="medium", tools=["Read"])
    errors = lint.role_inventory(tmp_path)
    assert len(errors) == 1
    assert "implementer" in errors[0]
    assert "builder" in errors[0]


def test_a_role_on_an_accepted_alias_outside_the_catalogue_models_is_an_error(tmp_path):
    _fleet(tmp_path)
    _inventory(tmp_path, _changed(explorer={"model": "haiku"}))
    _agent(tmp_path, "scout", "haiku", "explorer", tools=["Read"])
    [error] = lint.role_inventory(tmp_path)
    assert "role 'explorer' takes 'haiku', not one of the catalogue's models: opus, sonnet" in error


def test_the_allowed_models_are_the_ones_the_inventory_lists(tmp_path):
    """The list lives in the inventory alone: one more alias there and the same row passes."""
    _fleet(tmp_path)
    inv = _changed(explorer={"model": "haiku"})
    inv["models"]["haiku"] = "claude-haiku-9"
    _inventory(tmp_path, inv)
    _agent(tmp_path, "scout", "haiku", "explorer", tools=["Read"])
    assert lint.role_inventory(tmp_path) == []


def test_unknown_role_is_an_error(tmp_path):
    _fleet(tmp_path)
    _agent(tmp_path, "implementer", "sonnet", "wizard", effort="medium")
    errors = lint.role_inventory(tmp_path)
    assert any("implementer" in e and "wizard" in e for e in errors)


def test_missing_role_is_an_error(tmp_path):
    _fleet(tmp_path)
    _agent(tmp_path, "implementer", "sonnet", None, effort="medium")
    errors = lint.role_inventory(tmp_path)
    assert any("implementer" in e and "metadata.role" in e for e in errors)


def test_the_inventory_check_is_registered_and_the_matrix_check_is_gone():
    assert lint.role_inventory in lint.ALL_CHECKS
    assert not hasattr(lint, "agent_model_matrix")
    assert not hasattr(lint, "agent_model_matrix_report")


def test_role_as_a_list_is_an_error_not_a_crash(tmp_path):
    """probe of D-2: a malformed role must be reported, not raise TypeError (unhashable)."""
    _fleet(tmp_path)
    _agent(tmp_path, "implementer", "sonnet", ["builder"], effort="medium")
    errors = lint.role_inventory(tmp_path)
    assert any("implementer" in e for e in errors)


def test_inventory_file_missing_is_one_error(tmp_path):
    _fleet(tmp_path)
    (tmp_path / INVENTORY_FILE).unlink()
    errors = lint.role_inventory(tmp_path)
    assert len(errors) == 1
    assert "role-inventory.json" in errors[0]


@pytest.mark.parametrize("raw", ["{not json", "[]", '{"roles": []}', '{"roles": "x"}'])
def test_malformed_inventory_is_one_error_not_a_crash(tmp_path, raw):
    """probe of D-2: a broken inventory file fails lint with one message, in both checks."""
    _fleet(tmp_path)
    _inventory(tmp_path, raw=raw)
    errors = lint.role_inventory(tmp_path)
    assert len(errors) == 1
    assert "role-inventory.json" in errors[0]


def test_inventory_without_its_required_keys_names_each(tmp_path):
    _fleet(tmp_path)
    _inventory(tmp_path, raw="{}")
    errors = lint.role_inventory(tmp_path)
    for key in lint._INV_TOP:
        assert any(f"`{key}`" in e for e in errors), key
    assert {"models", "runs", "roles"} <= set(lint._INV_TOP)


def test_inventory_value_that_is_not_an_alias_names_role_and_value(tmp_path):
    """probe of D-2: a model outside modelAliases is an error even when no agent uses the role."""
    _fleet(tmp_path)
    inv = _changed()
    inv["roles"]["attack"] = _row("gpt-5", [], spawn="model")
    _inventory(tmp_path, inv)
    errors = lint.role_inventory(tmp_path)
    assert len(errors) == 1
    assert "attack" in errors[0]
    assert "gpt-5" in errors[0]


def test_a_null_model_is_allowed(tmp_path):
    _fleet(tmp_path)
    inv = _changed()
    inv["roles"]["general"] = _row(None, ["general-purpose"], spawn="model")
    _inventory(tmp_path, inv)
    assert lint.role_inventory(tmp_path) == []


def test_two_agents_may_share_a_role(tmp_path):
    """probe of D-2: sharing is allowed, when the row lists both."""
    _fleet(tmp_path)
    _agent(tmp_path, "implementer-two", "sonnet", "builder", effort="medium", tools=["Read"])
    assert lint.role_inventory(tmp_path) == []


def test_no_agent_reason_string_is_accepted(tmp_path):
    """D-7: a row may carry `no_agent_reason`, a string."""
    _fleet(tmp_path)
    inv = _changed(explorer={"no_agent_reason": "built-in agent"})
    _inventory(tmp_path, inv)
    assert lint.role_inventory(tmp_path) == []


@pytest.mark.parametrize("value", [3, ["x"], None, True])
def test_no_agent_reason_that_is_not_a_string_is_an_error(tmp_path, value):
    _fleet(tmp_path)
    _inventory(tmp_path, _changed(explorer={"no_agent_reason": value}))
    errors = lint.role_inventory(tmp_path)
    assert len(errors) == 1
    assert "explorer" in errors[0]
    assert "no_agent_reason" in errors[0]


def test_shipped_inventory_gives_the_reasons_of_d7_and_of_the_moved_agents():
    rows = json.loads((ROOT / INVENTORY_FILE).read_text(encoding="utf-8"))["roles"]
    reasons = {r: row["no_agent_reason"] for r, row in rows.items() if "no_agent_reason" in row}
    assert set(reasons) == {
        "fixer",
        "reviewer-merged",
        "gap-check",
        "spec-delta",
        "explorer",
        "general",
        "utility",
        "fork",
        "proposal",
        "sales",
    }
    assert reasons["fixer"] == "played by implementer: same card and tools"
    assert reasons["gap-check"] == "run inline by the planner"
    assert all(isinstance(v, str) and v for v in reasons.values())


def test_shipped_inventory_keeps_the_moved_plugins_and_their_agents():
    """Navigator refuses an agent of a plugin or a role that the inventory lacks, and the lint cannot
    see a moved agent: this test is what keeps the two rows."""
    doc = json.loads((ROOT / INVENTORY_FILE).read_text(encoding="utf-8"))
    assert {"meaningfy-sales", "meaningfy-consulting"} <= set(doc["bundles"])
    assert doc["roles"]["proposal"]["agents"] == ["proposal-writer"]
    assert doc["roles"]["sales"]["agents"] == ["sales-agent"]


def test_agent_in_no_row_is_an_error(tmp_path):
    _fleet(tmp_path)
    _agent(tmp_path, "stranger", "sonnet", "builder", effort="medium")
    errors = lint.role_inventory(tmp_path)
    assert len(errors) == 1
    assert "stranger" in errors[0]


# ---------------------------------------------------- schema of the file (T-1 keys)
@pytest.mark.parametrize(
    "edit, needle",
    [
        (lambda i: i.update(surprise=1), "surprise"),
        (lambda i: i["roles"]["lead"].update(surprise=1), "surprise"),
        (lambda i: i["roles"]["lead"].pop("spawn"), "spawn"),
        (lambda i: i["roles"]["lead"].pop("bypass"), "bypass"),
        (lambda i: i["roles"]["lead"].update(effort="turbo"), "turbo"),
        (lambda i: i["roles"]["lead"].update(spawn="whim"), "whim"),
        (lambda i: i["roles"]["lead"].update(bypass=["nuke"]), "nuke"),
        (lambda i: i["roles"]["lead"].update(model="gpt-5"), "gpt-5"),
        (lambda i: i["modes"].update({"spawn-model": "maybe"}), "maybe"),
        (
            lambda i: i["roles"]["lead"].update(
                deny_commands=[{"id": "kill-by-pattern", "match": ["x"], "message": "m"}]
            ),
            "kill-by-pattern",
        ),
        (
            lambda i: i["roles"]["lead"].update(
                deny_commands=[{"id": "a", "match": "x", "message": "m"}]
            ),
            "match",
        ),
        (
            lambda i: i["roles"]["lead"].update(deny_commands=[{"id": "a", "match": ["x"]}]),
            "message",
        ),
        (lambda i: i["activities"][0].pop("fallback"), "fallback"),
        (lambda i: i["bundles"].append("meaningfy-extra"), "meaningfy-extra"),
    ],
)
def test_schema_error_names_the_offending_key_or_value(tmp_path, monkeypatch, edit, needle):
    monkeypatch.setattr(role_inventory, "_bundle_list", lambda repo: [{"name": "meaningfy-core"}])
    _fleet(tmp_path)
    inv = copy.deepcopy(INVENTORY)
    edit(inv)
    _inventory(tmp_path, inv)
    errors = lint.role_inventory(tmp_path)
    assert errors, errors
    assert any(needle in e for e in errors), errors


def test_bundles_missing_from_the_file_are_an_error(tmp_path, monkeypatch):
    monkeypatch.setattr(
        role_inventory,
        "_bundle_list",
        lambda repo: [{"name": "meaningfy-core"}, {"name": "meaningfy-more"}],
    )
    _fleet(tmp_path)
    assert any("meaningfy-more" in e for e in lint.role_inventory(tmp_path))


def test_another_change_adding_a_deny_entry_passes(tmp_path, monkeypatch):
    """spec scenario: a deny entry is data; no lint change is needed."""
    monkeypatch.setattr(role_inventory, "_bundle_list", lambda repo: [{"name": "meaningfy-core"}])
    _fleet(tmp_path)
    inv = _changed()
    inv["every_subagent"]["deny_commands"].append(
        {"id": "no-rm-rf", "match": ["rm -rf"], "message": "do not"}
    )
    inv["roles"]["builder"]["deny_commands"] = [
        {"id": "no-force-push", "match": ["git push --force"], "message": "no"}
    ]
    _inventory(tmp_path, inv)
    assert lint.role_inventory(tmp_path) == []


# ------------------------------------------------------- INV-1 and the row of an agent
def test_name_in_two_agents_lists_is_an_error_naming_both_rows(tmp_path):
    _fleet(tmp_path)
    inv = _changed(lead={"agents": ["team-lead", "implementer"]})
    _inventory(tmp_path, inv)
    errors = [e for e in lint.role_inventory(tmp_path) if "INV-1" in e]
    assert len(errors) == 1
    assert "implementer" in errors[0]
    assert "builder" in errors[0]
    assert "lead" in errors[0]


def test_played_by_does_not_count_for_inv_1(tmp_path):
    _fleet(tmp_path)
    inv = _changed(lead={"played_by": ["implementer"]})
    _inventory(tmp_path, inv)
    assert lint.role_inventory(tmp_path) == []


def _duplicates(inv: dict) -> bool:
    seen: set[str] = set()
    for row in inv["roles"].values():
        for name in row["agents"]:
            if name in seen:
                return True
            seen.add(name)
    return False


def test_inv_1_holds_as_a_property_over_generated_inventories(tmp_path):
    rng = random.Random(20260213)
    names = [f"agent-{i}" for i in range(6)]
    (tmp_path / "agents").mkdir()
    for case in range(200):
        inv = copy.deepcopy(INVENTORY)
        inv["roles"] = {
            f"role-{r}": _row("sonnet", rng.sample(names, rng.randint(0, 3)), played_by=[])
            for r in range(rng.randint(1, 4))
        }
        _inventory(tmp_path, inv)
        flagged = any("INV-1" in e for e in lint.role_inventory(tmp_path))
        assert flagged == _duplicates(inv), (case, inv["roles"])


def test_agent_whose_role_is_not_its_row_names_both(tmp_path):
    _fleet(tmp_path)
    _agent(tmp_path, "implementer", "sonnet", "lead", effort="medium", tools=["Read"])
    errors = lint.role_inventory(tmp_path)
    assert len(errors) == 1
    assert "implementer" in errors[0]
    assert "lead" in errors[0]
    assert "builder" in errors[0]


def test_tool_outside_the_row_names_agent_role_and_tool(tmp_path):
    _fleet(tmp_path)
    inv = _changed()
    inv["roles"]["checker"] = _row(
        "sonnet", ["checker"], ["Read", "Grep", "Glob", "Bash"], effort="low"
    )
    _inventory(tmp_path, inv)
    _agent(tmp_path, "checker", "sonnet", "checker", effort="low", tools=["Read", "Write"])
    errors = lint.role_inventory(tmp_path)
    assert len(errors) == 1
    assert "checker" in errors[0]
    assert "Write" in errors[0]
    assert "role 'checker'" in errors[0]


def test_agent_without_a_tools_list_breaks_the_row_ceiling(tmp_path):
    """D-7: no `tools:` key inherits every session tool, so `tools.allow` would no longer be a ceiling."""
    _fleet(tmp_path)
    inv = _changed()
    inv["roles"]["checker"] = _row(
        "sonnet", ["checker"], ["Read", "Grep", "Glob", "Bash"], effort="low"
    )
    _inventory(tmp_path, inv)
    _agent(tmp_path, "checker", "sonnet", "checker", effort="low")
    errors = lint.role_inventory(tmp_path)
    assert len(errors) == 1
    assert "agents/checker.md" in errors[0]
    assert "'checker'" in errors[0]
    assert "role 'checker'" in errors[0]
    assert "no `tools` list" in errors[0]


def test_glob_and_agent_list_entries_match_their_pattern(tmp_path):
    _fleet(tmp_path)  # mcp__serena__find_symbol vs mcp__serena__*, Agent(...) vs Agent
    assert lint.role_inventory(tmp_path) == []


def test_effort_that_differs_names_agent_and_expected_effort(tmp_path):
    _fleet(tmp_path)
    _agent(tmp_path, "implementer", "sonnet", "builder", effort="low", tools=["Read"])
    errors = lint.role_inventory(tmp_path)
    assert len(errors) == 1
    assert "implementer" in errors[0]
    assert "medium" in errors[0]
    assert "low" in errors[0]


def test_effort_on_the_agent_only_is_a_difference(tmp_path):
    _fleet(tmp_path)
    _agent(tmp_path, "scout", "sonnet", "explorer", effort="high", tools=["Read"])
    errors = lint.role_inventory(tmp_path)
    assert len(errors) == 1
    assert "scout" in errors[0]
    assert "high" in errors[0]


def test_effort_absent_on_both_sides_agrees(tmp_path):
    _fleet(tmp_path)
    assert "effort" not in INVENTORY["roles"]["explorer"]
    assert lint.role_inventory(tmp_path) == []


def test_agents_outside_the_catalogue_are_not_checked(tmp_path):
    _fleet(tmp_path)
    (tmp_path / "skills" / "x" / "agents").mkdir(parents=True)
    (tmp_path / "skills" / "x" / "agents" / "other.md").write_text(
        "---\nname: other\n---\n", encoding="utf-8"
    )
    assert lint.role_inventory(tmp_path) == []


def test_the_real_catalogue_holds_to_the_real_inventory():
    assert lint.role_inventory(ROOT) == []


# ------------------------------------------------------------ appetite parser
NAMES = {**BUDGETS}


def _appetite(text: str):
    return lint._appetite_of(text, NAMES)


@pytest.mark.parametrize(
    "line,expected",
    [
        ("LARGE.", "LARGE"),
        ("`LARGE`", "LARGE"),
        ("**LARGE**", "LARGE"),
        ("VERY LARGE", "VERY LARGE"),
        ("LARGE, in two stages", "LARGE"),
        ("HUGE", "HUGE"),
        ("Large", None),
        ("SMALLER", None),
    ],
)
def test_appetite_line_forms(line, expected):
    """probe of D-9: the appetite line forms the navigator reads."""
    assert _appetite(f"# E\n\n## Appetite\n\n{line}\n\n## Why\n\nx\n") == expected


def test_appetite_names_come_from_the_budget_keys_plus_huge():
    """D-45 W2: the lint holds no list of names; a name only the file knows is read."""
    assert lint._appetite_of("## Appetite\n\nGIANT\n", {"GIANT": 1}) == "GIANT"
    assert lint._appetite_of("## Appetite\n\nLARGE\n", {"GIANT": 1}) is None


def test_appetite_is_the_declared_size_not_a_later_size_word():
    """#469: "Not VERY LARGE" after the declared LARGE must not turn it into VERY LARGE."""
    assert _appetite("## Appetite\n\nLARGE. Not VERY LARGE: the plan stays small.\n") == "LARGE"
    assert _appetite("## Appetite\n\nVERY LARGE, not HUGE.\n") == "VERY LARGE"


def test_appetite_range_takes_a_deterministic_documented_winner():
    """probe of D-9: `MEDIUM to LARGE` resolves by text order (the first size named)."""
    assert _appetite("## Appetite\n\nMEDIUM to LARGE\n") == "MEDIUM"


def test_appetite_structure_cases():
    """probe of D-9: the section, its level, its first paragraph, the next heading and CRLF."""
    assert _appetite("## Appetite\n\n## Why\n\nLARGE appears here\n") is None
    assert _appetite("# E\n\nLARGE\n") is None
    assert _appetite("### Appetite\n\nLARGE\n") is None
    assert _appetite("## Appetite\n\nsee below\n\nLARGE\n") is None
    assert _appetite("## Appetite\nSMALL\n## Why\nLARGE\n") == "SMALL"
    assert _appetite("## Appetite\r\n\r\nLARGE\r\n\r\n## Why\r\n") == "LARGE"
