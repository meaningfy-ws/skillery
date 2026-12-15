"""SY-2 `agent_frontmatter` (agent-contract D-3): agent frontmatter against the schema plus the cross-field rules."""
from __future__ import annotations

import re
from pathlib import Path

import yaml

from tools.bundle_gen import gen as bundle_gen
from tools.repo_lint import lint
from tools.repo_lint.contract import CheckResult, Finding

SCHEMA_REL = "skills/guardrails/assets/schemas/agent.schema.yaml"
_DOC = "docs/development/agent-template.md"


def _finding(rel: str, message: str, fix: str) -> Finding:
    return Finding(rel, None, message, fix)


def _schema_errors(schema: dict, fm: dict) -> list[str]:
    from jsonschema import Draft202012Validator  # inside the check: a missing package is one finding

    errors = Draft202012Validator(schema).iter_errors(fm)
    return sorted(f"{'/'.join(str(p) for p in e.absolute_path) or '$'}: {e.message}" for e in errors)


def _cross_field(rel: str, stem: str, fm: dict) -> list[str]:
    out: list[str] = []
    if "tools" not in fm and lint.AGENT_TOOL not in (fm.get("disallowedTools") or []):
        out.append("no 'tools' list and 'disallowedTools' does not deny 'Agent'")
    if fm.get("type") == lint.LEAD_TYPE and not lint._grants_agent(fm):
        out.append("a lead agent's tools must include 'Agent'")
    if "name" in fm and fm["name"] != stem:
        out.append(f"name '{fm['name']}' does not match the filename")
    if "description" in fm:
        desc = str(fm["description"]).lower()
        if not re.search(r"\buse when\b", desc):
            out.append("description must say when to use the agent ('Use when …')")
        if "<example>" in desc:
            out.append(f"description carries <example> blocks; examples belong in {lint._AGENT_FEATURES}/{stem}.feature")
        if fm.get("type") in (lint.LEAD_TYPE, lint.SCHEDULED_TYPE) and "not for delegation" not in desc:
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
        result.findings.append(_finding(SCHEMA_REL, f"{SCHEMA_REL} missing or unparseable: {exc}",
                                        f"restore a parseable JSON Schema at {SCHEMA_REL}"))
        return result
    try:
        import jsonschema  # noqa: F401
    except ImportError:
        result.findings.append(_finding(SCHEMA_REL, "the jsonschema package is not installed",
                                        "pip install jsonschema (requirements-dev.txt)"))
        return result
    for p in sorted(agents_dir.glob("*.md")):
        rel = f"agents/{p.name}"
        try:
            fm, _body = bundle_gen.agent_frontmatter(repo, p.stem)
        except ValueError as exc:
            result.findings.append(_finding(rel, f"frontmatter is rejected ({exc})",
                                            f"fix the frontmatter of {rel} ({_DOC})"))
            continue
        for message in _schema_errors(schema, fm):
            result.findings.append(_finding(rel, f"frontmatter {message}", f"match {SCHEMA_REL} ({_DOC})"))
        for message in _cross_field(rel, p.stem, fm):
            result.findings.append(_finding(rel, message, f"fix the frontmatter of {rel} ({_DOC})"))
    return result
