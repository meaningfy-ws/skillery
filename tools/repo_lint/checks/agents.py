"""SY-2 `agent_frontmatter` (agent-contract D-3): agent frontmatter against the schema plus the cross-field rules."""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

from tools.bundle_gen import gen as bundle_gen
from tools.repo_lint import lint
from tools.repo_lint.contract import CheckResult, Finding

SCHEMA_REL = "skills/guardrails/assets/schemas/agent.schema.yaml"
_DOC = "docs/modules/ROOT/pages/development/agent-template.adoc"
_TOOLS, _NAME, _DESCRIPTION, _OMIT_BINDING = "tools", "name", "description", "omitClaudeMd"
_DELEGATED_TYPE = "delegated"
_EXAMPLE_TAG = "<example>"
_NOT_FOR_DELEGATION = "not for delegation"
_TOOL_SEARCH = "ToolSearch"
_DONE_WHEN = "done when"


def _finding(rel: str, message: str, fix: str) -> Finding:
    return Finding(rel, None, message, fix)


def _schema_errors(schema: dict[str, object], fm: bundle_gen.AgentFrontmatter) -> list[str]:
    from jsonschema import (
        Draft202012Validator,
    )  # inside the check: a missing package is one finding

    errors = Draft202012Validator(schema).iter_errors(fm)
    return sorted(
        f"{'/'.join(str(p) for p in e.absolute_path) or '$'}: {e.message}" for e in errors
    )


def _cross_field(rel: str, stem: str, fm: bundle_gen.AgentFrontmatter) -> list[str]:
    out: list[str] = []
    if _TOOLS not in fm and lint.AGENT_TOOL not in (fm.get("disallowedTools") or []):
        out.append("no 'tools' list and 'disallowedTools' does not deny 'Agent'")
    if fm.get("type") == lint.LEAD_TYPE and not lint._grants_agent(fm):
        out.append("a lead agent's tools must include 'Agent'")
    if _OMIT_BINDING in fm and fm.get("type") != _DELEGATED_TYPE:
        out.append(
            "'omitClaudeMd' is only for delegated agents (a lead keeps the project instructions)"
        )
    if _NAME in fm and fm["name"] != stem:
        out.append(f"name '{fm['name']}' does not match the filename")
    if _DESCRIPTION in fm:
        desc = str(fm["description"]).lower()
        if not re.search(r"\buse when\b", desc):
            out.append("description must say when to use the agent ('Use when …')")
        if _EXAMPLE_TAG in desc:
            out.append(
                f"description carries <example> blocks; examples belong in {lint._AGENT_FEATURES}/{stem}.feature"
            )
        if (
            fm.get("type") in (lint.LEAD_TYPE, lint.SCHEDULED_TYPE)
            and _NOT_FOR_DELEGATION not in desc
        ):
            out.append(f"a {fm['type']} agent's description must say 'Not for delegation'")
    return out


def agent_frontmatter(repo: Path) -> CheckResult:
    result = CheckResult()
    agents_dir = repo / "agents"
    if not agents_dir.exists():
        return result
    try:
        schema = yaml.safe_load((repo / SCHEMA_REL).read_text(encoding="utf-8"))
        if not isinstance(schema, dict):
            raise ValueError("not a mapping")
    except (OSError, yaml.YAMLError, ValueError) as exc:
        result.findings.append(
            _finding(
                SCHEMA_REL,
                f"{SCHEMA_REL} missing or unparseable: {exc}",
                f"restore a parseable JSON Schema at {SCHEMA_REL}",
            )
        )
        return result
    try:
        import jsonschema  # noqa: F401
    except ImportError:
        result.findings.append(
            _finding(
                SCHEMA_REL,
                "the jsonschema package is not installed",
                "pip install jsonschema (requirements-dev.txt)",
            )
        )
        return result
    for p in sorted(agents_dir.glob("*.md")):
        rel = f"agents/{p.name}"
        try:
            fm, _body = bundle_gen.agent_frontmatter(repo, p.stem)
        except ValueError as exc:
            result.findings.append(
                _finding(
                    rel,
                    f"frontmatter is rejected ({exc})",
                    f"fix the frontmatter of {rel} ({_DOC})",
                )
            )
            continue
        for message in _schema_errors(schema, fm):
            result.findings.append(
                _finding(rel, f"frontmatter {message}", f"match {SCHEMA_REL} ({_DOC})")
            )
        for message in _cross_field(rel, p.stem, fm):
            result.findings.append(_finding(rel, message, f"fix the frontmatter of {rel} ({_DOC})"))
    return result


SAFETY_ALLOWLISTS = {
    "lawyer": "read-only Overleaf allowlist; ToolSearch would fetch the write tools",
}


def agent_mcp_deferred(repo: Path) -> CheckResult:
    """BU-5 (agent-contract D-6): an agent listing an MCP tool lists `ToolSearch`, or is a safety allowlist."""
    result = CheckResult()
    agents_dir = repo / "agents"
    if not agents_dir.exists():
        return result
    for p in sorted(agents_dir.glob("*.md")):
        if p.stem in SAFETY_ALLOWLISTS:
            continue
        rel = f"agents/{p.name}"
        try:
            fm, _body = bundle_gen.agent_frontmatter(repo, p.stem)
        except ValueError:
            continue  # agent_frontmatter reports a rejected frontmatter
        tools = fm.get("tools")  # an agent without `tools` inherits: exempt
        if not isinstance(tools, list):
            continue
        names = [str(t) for t in tools]
        if any(t.startswith("mcp__") for t in names) and _TOOL_SEARCH not in names:
            result.findings.append(
                _finding(
                    rel,
                    "lists an MCP tool without 'ToolSearch' (every MCP definition loads at start)",
                    f"add 'ToolSearch' to the tools of {rel}, which keeps the definitions as names ({_DOC})",
                )
            )
    return result


_RANGE = re.compile(r"`([a-z0-9-]+)` to `([a-z0-9-]+)`")
_TICKED = re.compile(r"`([a-z0-9-]+)`")


def _contract_section(body: str) -> str:
    unfenced = lint._FENCED.sub("", body)
    m = re.search(
        r"^## Dispatch contract[ \t]*$(.*?)(?=^## |\Z)", unfenced, re.MULTILINE | re.DOTALL
    )
    return m.group(1) if m else ""


def _label_text(section: str, label: str) -> str | None:
    """The text of one `**Label:**` line and its continuation lines; None when the label is absent."""
    m = re.search(
        rf"^\s*(?:[-*] )?\*\*{label}:\*\*(.*?)(?=^\s*(?:[-*] )?\*\*[A-Za-z ]+:\*\*|\Z)",
        section,
        re.MULTILINE | re.DOTALL,
    )
    return m.group(1) if m else None


def _workflow_phases(repo: Path, fm: bundle_gen.AgentFrontmatter) -> tuple[str, list[str]] | None:
    """(workflow name, phase ids) of the primary skill (first `skills:` entry without ':'); None when none."""
    primary = next((s for s in fm.get("skills") or [] if lint._NAMESPACE_MARK not in str(s)), None)
    if primary is None:
        return None
    for wf in sorted(
        (repo / "skills" / str(primary) / "assets" / "workflows").glob("*.workflow.json")
    ):
        try:
            data = json.loads(wf.read_text(encoding="utf-8"))
            return wf.name.removesuffix(".workflow.json"), [p["id"] for p in data["phases"]]
        except (OSError, ValueError, KeyError, TypeError):
            return None
    return None


def _goal_phase_errors(goal: str, wf_id: str, phases: list[str]) -> list[str]:
    ranges = _RANGE.findall(goal)
    singles = [t for t in _TICKED.findall(_RANGE.sub("", goal)) if t in phases]
    if not any(end in phases for _start, end in ranges) and not singles:
        return [f"goal names no phase of {wf_id}"]
    if any(start == phases[0] and end == phases[-1] for start, end in ranges):
        return [f"goal spans the whole workflow {wf_id}"]
    return []


def agent_iteration_contract(repo: Path) -> CheckResult:
    """C3 (agent-contract D-5): Goal with 'done when' and Stop in every agent; a lead's goal names phases."""
    result = CheckResult()
    agents_dir = repo / "agents"
    if not agents_dir.exists():
        return result
    for p in sorted(agents_dir.glob("*.md")):
        rel = f"agents/{p.name}"
        try:
            fm, body = bundle_gen.agent_frontmatter(repo, p.stem)
        except ValueError:
            continue  # agent_frontmatter reports a rejected frontmatter
        section = _contract_section(body)
        goal = _label_text(section, "Goal")
        messages: list[str] = []
        if goal is None:
            messages.append(
                "dispatch contract has no '**Goal:**' (add a Goal naming what one session covers)"
            )
        elif _DONE_WHEN not in goal.lower():
            messages.append("goal has no 'done when' (say when the goal is reached)")
        if _label_text(section, "Stop") is None:
            messages.append(
                "dispatch contract has no '**Stop:**' (say when the agent stops and returns)"
            )
        if goal is not None and fm.get("type") == lint.LEAD_TYPE:
            workflow = _workflow_phases(repo, fm)  # no workflow file: exempt
            if workflow:
                messages += _goal_phase_errors(goal, *workflow)
        for message in messages:
            result.findings.append(
                _finding(rel, message, f"fix the dispatch contract of {rel} ({_DOC})")
            )
    return result
