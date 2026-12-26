"""Agent-standard checks: conformance of an agent file, its persona, and the lead and criteria of a
workflow. Each check is `(repo: Path) -> list[str]`, [] when clean."""

from __future__ import annotations

import json
import re
from pathlib import Path

from tools.bundle_gen import gen as bundle_gen
from tools.repo_lint.reading import _CLI_ISM, _primary_skill, _read

# ------------------------- agent authoring standard (docs/modules/ROOT/pages/development/agent-template.adoc)
MAX_AGENT_BODY_LINES = 40
_CONTRACT_LABELS = ("Input", "Output", "Side effects", "Refuses")
_AGENT_FEATURES = "tests/features/agents"
_SKILLS_STEP = "installed with skills"  # the Background step that names an agent's skills
_MODEL_ALIAS_ERROR = "unknown model alias"
AGENT_TOOL = "Agent"
LEAD_TYPE = "lead"
SCHEDULED_TYPE = "scheduled"
HUMAN_SESSION = "human session"  # the **Input** trigger that lets a scheduled agent lead (D-3)
_FENCED = re.compile(r"^```.*?^```[^\n]*$", re.MULTILINE | re.DOTALL)


def _grants_agent(fm: bundle_gen.AgentFrontmatter) -> bool:
    """Whether the agent may spawn subagents (named-workers-and-legal D-2)."""
    if AGENT_TOOL in (fm.get("disallowedTools") or []):
        return False
    tools = fm.get("tools")
    if not isinstance(
        tools, list
    ):  # absent: inherits the session's tools; a non-list fails its own check
        return True
    return any(t == AGENT_TOOL or str(t).startswith(f"{AGENT_TOOL}(") for t in tools)


def _agent_body_errors(rel: str, body: str) -> list[str]:
    out: list[str] = []
    n = len(body.strip("\n").splitlines())
    if n > MAX_AGENT_BODY_LINES:
        out.append(f"{rel}: body is {n} lines (> {MAX_AGENT_BODY_LINES})")
    unfenced = _FENCED.sub("", body)  # a `## ` line inside a fenced block is not a heading
    m = re.search(
        r"^## Dispatch contract[ \t]*$(.*?)(?=^## |\Z)", unfenced, re.MULTILINE | re.DOTALL
    )
    if not m:
        out.append(f"{rel}: no '## Dispatch contract' section")
    else:
        found = [m.group(1).find(f"**{label}:**") for label in _CONTRACT_LABELS]
        out += [
            f"{rel}: dispatch contract has no '**{label}:**'"
            for label, at in zip(_CONTRACT_LABELS, found, strict=False)
            if at < 0
        ]
        if min(found) >= 0 and found != sorted(found):
            out.append(
                f"{rel}: dispatch contract labels are not in the order {', '.join(_CONTRACT_LABELS)}"
            )
    if not re.search(r"^## Report[ \t]*$", unfenced, re.MULTILINE):
        out.append(f"{rel}: no '## Report' section")
    if _CLI_ISM.search(body):
        out.append(f"{rel}: body has a CLI-specific (/opsx:, /openspec-* or .claude/) reference")
    return out


def _agent_feature_errors(repo: Path, rel: str, stem: str, skills: object) -> list[str]:
    feature = f"{_AGENT_FEATURES}/{stem}.feature"
    if not (repo / feature).exists():
        return [f"{rel}: no {feature}"]
    lines = [
        line.strip()
        for line in _read(repo, feature).splitlines()
        if not line.strip().startswith("#")
    ]
    out: list[str] = []
    if not any(line.startswith("Scenario Outline:") for line in lines) or not any(
        line.startswith("Examples:") for line in lines
    ):
        out.append(f"{feature} has no Scenario Outline with Examples")
    start = next((i for i, line in enumerate(lines) if line.startswith("Background:")), len(lines))
    end = next(
        (i for i, line in enumerate(lines) if i > start and line.startswith(("Scenario", "Rule:"))),
        len(lines),
    )
    background = " ".join(line for line in lines[start:end] if _SKILLS_STEP in line)
    out += [
        f"{feature} Background does not name skill '{s}'"
        for s in (skills if isinstance(skills, list) else [])
        if f"`{s}`" not in background
    ]
    return out


def agent_conformance(repo: Path) -> list[str]:
    """Every agents/*.md conforms to docs/modules/ROOT/pages/development/agent-template.adoc: closed frontmatter
    contract, body cap, dispatch contract, CLI-agnostic body, Gherkin feature file (agent-authoring-standard)."""
    agents_dir = repo / "agents"
    if not agents_dir.exists():
        return []
    out: list[str] = []
    for p in sorted(agents_dir.glob("*.md")):
        rel = f"agents/{p.name}"
        try:
            fm, body = bundle_gen.agent_frontmatter(repo, p.stem)
        except ValueError as exc:
            if _MODEL_ALIAS_ERROR not in str(exc):  # the alias error is bundle_gates' to report
                out.append(f"{rel}: frontmatter is rejected ({exc})")
            continue
        out += _agent_body_errors(rel, body)
        out += _agent_feature_errors(repo, rel, p.stem, fm.get("skills"))
    return out


_ROLE_LINE = re.compile(r"You are \*\*(?P<persona>\S+) the (?P<role>[^*]+)\*\*\.")
_PERSONA = re.compile(r"[A-Z][a-z]+")


def agent_persona(repo: Path) -> list[str]:
    """Every agent's role line reads `You are **<Persona> the <role>**.` with an ASCII persona, and its
    description starts with `<Persona> the <role>` (named-workers-and-legal D-1)."""
    out: list[str] = []
    for p in sorted((repo / "agents").glob("*.md")) if (repo / "agents").exists() else []:
        rel = f"agents/{p.name}"
        try:
            fm, body = bundle_gen.agent_frontmatter(repo, p.stem)
        except ValueError:
            continue  # agent_conformance reports a rejected frontmatter
        m = _ROLE_LINE.match(
            body.strip().split("\n", 1)[0]
        )  # the role line is the body's first line
        if not m:
            out.append(
                f"{rel}: role line must read 'You are **<Persona> the <role>**.' "
                f"(docs/modules/ROOT/pages/development/agent-template.adoc)"
            )
            continue
        persona, role = m["persona"], m["role"]
        if not _PERSONA.fullmatch(persona):
            out.append(f"{rel}: persona '{persona}' must be one capitalised ASCII word")
        elif not re.match(
            rf"{re.escape(persona)} the {re.escape(role)}(?=[\s,.;:]|$)",
            str(fm.get("description", "")).strip(),
        ):
            out.append(f"{rel}: description must start with '{persona} the {role}'")
    return out


# The **Input** bullet, up to the next bullet, heading or blank line (a wrapped line is indented).
_INPUT_BULLET = re.compile(r"^- \*\*Input:\*\*(.*?)(?=^- |^#|^\s*$|\Z)", re.MULTILINE | re.DOTALL)


def _lead_workers(repo: Path) -> dict[str, tuple[str, str]]:
    """Agents that can lead a workflow, as {name: (type, primary skill)}: type `lead`, or `scheduled`
    whose **Input** offers a `human session` (named-workers-and-legal D-3)."""
    out: dict[str, tuple[str, str]] = {}
    for p in sorted((repo / "agents").glob("*.md")) if (repo / "agents").exists() else []:
        try:
            fm, body = bundle_gen.agent_frontmatter(repo, p.stem)
        except ValueError:
            continue  # agent_conformance reports a rejected frontmatter
        primary = _primary_skill(fm)
        m = _INPUT_BULLET.search(body)
        human = m is not None and HUMAN_SESSION in " ".join(m.group(1).split())
        if primary and (
            fm.get("type") == LEAD_TYPE or (fm.get("type") == SCHEDULED_TYPE and human)
        ):
            out[p.stem] = (fm["type"], primary)
    return out


def workflow_lead(repo: Path) -> list[str]:
    """Each default workflow has exactly one lead worker, named in its top-level `activate.agents`, and
    every `lead` agent's primary skill hosts a workflow (named-workers-and-legal D-3)."""
    workers = _lead_workers(repo)
    hosts: set[str] = set()
    out: list[str] = []
    for wf in sorted(repo.glob("skills/*/assets/workflows/*.workflow.json")):
        rel = wf.relative_to(repo)
        hosts.add(rel.parts[1])  # skills/<host>/…: an unreadable file still has its host
        try:
            data = json.loads(wf.read_text(encoding="utf-8"))
        except ValueError:
            continue  # navigator's TC-16 reports an unreadable workflow file
        if not isinstance(data, dict):
            continue  # TC-16 reports a workflow that is not an object
        leads = sorted(a for a, (_, primary) in workers.items() if primary == data.get("owner"))
        if len(leads) != 1:
            out.append(
                f"{rel.as_posix()}: has {len(leads)} lead agents ({', '.join(leads)}); exactly one "
                f"is required (docs/modules/ROOT/pages/development/workflows.adoc)"
            )
            continue
        activate = data.get("activate")
        listed = activate.get("agents") if isinstance(activate, dict) else None
        if not isinstance(listed, list) or leads[0] not in listed:
            out.append(
                f"{rel.as_posix()}: lead '{leads[0]}' is not in its top-level activate.agents"
            )
    out += [
        f"agents/{a}.md: a lead agent's primary skill '{primary}' hosts no workflow "
        f"(docs/modules/ROOT/pages/development/agent-template.adoc)"
        for a, (type_, primary) in workers.items()
        if type_ == LEAD_TYPE and primary not in hosts
    ]
    return out


CRITERIA_KEYS = {"succeeds", "fails"}


def _criteria_ok(criteria: object) -> bool:
    return (
        isinstance(criteria, dict)
        and set(criteria) == CRITERIA_KEYS
        and all(isinstance(v, str) and v.strip() for v in criteria.values())
    )


def workflow_criteria(repo: Path) -> list[str]:
    """Every phase of every default workflow carries `criteria`: an object with exactly the keys
    `succeeds` and `fails`, each a non-empty string (test-strategy D-5). Repo override files are the
    navigator's business, not this check's."""
    out: list[str] = []
    for wf in sorted(repo.glob("skills/*/assets/workflows/*.workflow.json")):
        try:
            data = json.loads(wf.read_text(encoding="utf-8"))
        except (ValueError, RecursionError):
            continue  # navigator's TC-16 reports an unreadable workflow file
        phases = data.get("phases") if isinstance(data, dict) else None
        if not isinstance(phases, list):
            continue  # TC-16 reports a workflow of the wrong shape
        out += [
            f"{wf.relative_to(repo).as_posix()}: phase '{p.get('id')}' needs criteria, an object with "
            f"exactly the keys 'succeeds' and 'fails', each a non-empty string"
            for p in phases
            if isinstance(p, dict) and not _criteria_ok(p.get("criteria"))
        ]
    return out
