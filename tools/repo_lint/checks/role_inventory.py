"""Role-inventory checks: the shape of the role inventory, its agreement with the agents and the
bundles, and the readers of an agent's appetite. `role_inventory` is `(repo: Path) -> list[str]`,
[] when clean."""

from __future__ import annotations

import fnmatch
import json
import re
from collections.abc import Iterable
from pathlib import Path
from typing import TypedDict

from tools.bundle_gen import gen as bundle_gen
from tools.repo_lint.reading import ROLE_INVENTORY, _bundle_list, _own_plugins, _read

_INV_TOP = (
    "bundles",
    "models",
    "runs",
    "modes",
    "command_families",
    "every_subagent",
    "roles",
    "activities",
)
_INV_ROLE_REQUIRED = ("model", "agents", "spawn", "bypass", "deny_commands")
_INV_ROLE_OPTIONAL = ("effort", "played_by", "activity", "tools", "no_agent_reason")
_INV_ACTIVITY = ("activity", "agents", "use", "fallback")
_INV_DENY = ("id", "match", "message")
_EFFORTS = ("low", "medium", "high", "xhigh", "max")
_SPAWNS = ("named", "model", "reason")
_MODES = ("warn", "deny")
# The inventory keys whose values the schema checks beyond their presence.
_BUNDLES_KEY, _MODES_KEY, _FAMILIES_KEY = "bundles", "modes", "command_families"
_EVERY_KEY, _ROLES_KEY, _ACTIVITIES_KEY = "every_subagent", "roles", "activities"
_MODELS_KEY, _RUNS_KEY = "models", "runs"
_MODEL_KEY, _EFFORT_KEY, _SPAWN_KEY = "model", "effort", "spawn"
_DENY_KEY, _MATCH_KEY, _TOOLS_KEY = "deny_commands", "match", "tools"
_NO_AGENT_KEY = "no_agent_reason"


def _str_list(value: object) -> bool:
    return isinstance(value, list) and all(isinstance(v, str) for v in value)


def _deny_errors(where: str, entries: object, ids: list[str]) -> list[str]:
    if not isinstance(entries, list):
        return [f"{ROLE_INVENTORY}: {where}.deny_commands must be a list"]
    out: list[str] = []
    for e in entries:
        if not isinstance(e, dict):
            out.append(f"{ROLE_INVENTORY}: {where}.deny_commands entry {e!r} must be an object")
            continue
        out += [
            f"{ROLE_INVENTORY}: {where} deny entry has unknown key '{k}'"
            for k in e
            if k not in _INV_DENY
        ]
        out += [
            f"{ROLE_INVENTORY}: {where} deny entry {e.get('id', '?')!r} lacks `{k}`"
            for k in _INV_DENY
            if k not in e
        ]
        if _MATCH_KEY in e and not _str_list(e["match"]):
            out.append(
                f"{ROLE_INVENTORY}: {where} deny entry {e.get('id', '?')!r}: `match` must be a list of strings"
            )
        if isinstance(e.get("id"), str):
            if e["id"] in ids:
                out.append(f"{ROLE_INVENTORY}: deny id '{e['id']}' is not unique ({where})")
            ids.append(e["id"])
    return out


def _str_map(value: object) -> bool:
    return isinstance(value, dict) and all(isinstance(v, str) for v in value.values())


def _model_errors(where: str, model: object, models: object) -> list[str]:
    """`model` is an alias of the inventory's own `models`; without a readable `models` nothing is judged."""
    if not isinstance(models, dict) or (isinstance(model, str) and model in models):
        return []
    return [f"{where} takes '{model}', not one of the catalogue's models: {', '.join(models)}"]


def _models_errors(doc: dict[str, object]) -> list[str]:
    """The `models` key, and `runs`: the work that is no role, each with its model."""
    p = ROLE_INVENTORY
    out: list[str] = []
    models, runs = doc.get("models"), doc.get("runs")
    if _MODELS_KEY in doc and not _str_map(models):
        out.append(f"{p}: `models` must map a model alias to its pinned id")
    if _RUNS_KEY in doc and not _str_map(runs):
        out.append(f"{p}: `runs` must map a kind of work to a model alias")
    for run, model in runs.items() if isinstance(runs, dict) else []:
        out += _model_errors(f"{p}: run '{run}'", model, models)
    return out


def _role_errors(rid: str, row: object, families: object, models: object) -> list[str]:
    if not isinstance(row, dict):
        return [f"{ROLE_INVENTORY}: role '{rid}' must be an object"]
    p = f"{ROLE_INVENTORY}: role '{rid}'"
    out = [
        f"{p} has unknown key '{k}'"
        for k in row
        if k not in _INV_ROLE_REQUIRED + _INV_ROLE_OPTIONAL
    ]
    out += [f"{p} lacks required key `{k}`" for k in _INV_ROLE_REQUIRED if k not in row]
    if row.get(_MODEL_KEY) is not None:
        out += _model_errors(p, row["model"], models)
    if _EFFORT_KEY in row and row["effort"] not in _EFFORTS:
        out.append(f"{p} has effort '{row['effort']}', not one of {', '.join(_EFFORTS)}")
    if _SPAWN_KEY in row and row["spawn"] not in _SPAWNS:
        out.append(f"{p} has spawn '{row['spawn']}', not one of {', '.join(_SPAWNS)}")
    if _NO_AGENT_KEY in row and not isinstance(row["no_agent_reason"], str):
        out.append(f"{p}: `no_agent_reason` must be a string")
    for k in ("agents", "played_by", "bypass"):
        if k in row and not _str_list(row[k]):
            out.append(f"{p}: `{k}` must be a list of strings")
    if _str_list(row.get("bypass")) and isinstance(families, dict):
        out += [
            f"{p} bypasses '{b}', which is not in command_families"
            for b in row["bypass"]
            if b not in families
        ]
    tools = row.get("tools")
    if _TOOLS_KEY in row and not (
        isinstance(tools, dict) and _str_list(tools.get("allow")) and set(tools) == {"allow"}
    ):
        out.append(f"{p}: `tools` must be an object with one key `allow`, a list of strings")
    return out


class _RoleRow(TypedDict, total=False):
    """One role of the inventory, as the checks read it once its schema holds."""

    model: str | None
    agents: list[str]
    effort: str
    tools: dict[str, list[str]]
    no_agent_reason: str


class _Inventory(TypedDict, total=False):
    """The role inventory, as the checks read it once its schema holds."""

    roles: dict[str, _RoleRow]


def _inventory_schema_errors(repo: Path, doc: dict[str, object]) -> list[str]:
    """The T-1 *Keys* table as checks; every message names the key or value at fault."""
    p = ROLE_INVENTORY
    out = [f"{p} has unknown key '{k}'" for k in doc if k not in _INV_TOP]
    out += [f"{p} lacks required key `{k}`" for k in _INV_TOP if k not in doc]
    roles, families = doc.get("roles"), doc.get("command_families")
    if _ROLES_KEY in doc and not isinstance(roles, dict):
        out.append(f"{p}: `roles` must be an object of role id to row")
    if _FAMILIES_KEY in doc and not (
        isinstance(families, dict) and all(map(_str_list, families.values()))
    ):
        out.append(f"{p}: `command_families` must map a family id to a list of patterns")
    out += _models_errors(doc)
    modes = doc.get("modes")
    if _MODES_KEY in doc and not isinstance(modes, dict):
        out.append(f"{p}: `modes` must be an object of rule to mode")
    out += [
        f"{p}: mode '{r}' is '{v}', not one of {', '.join(_MODES)}"
        for r, v in (modes.items() if isinstance(modes, dict) else [])
        if v not in _MODES
    ]
    ids: list[str] = []
    every = doc.get("every_subagent")
    if _EVERY_KEY in doc:
        if isinstance(every, dict) and _DENY_KEY in every:
            out += _deny_errors("every_subagent", every["deny_commands"], ids)
        else:
            out.append(f"{p}: `every_subagent` must be an object with `deny_commands`")
    for rid, row in roles.items() if isinstance(roles, dict) else []:
        out += _role_errors(rid, row, families, doc.get("models"))
        if isinstance(row, dict) and _DENY_KEY in row:
            out += _deny_errors(f"role '{rid}'", row["deny_commands"], ids)
    return out + _activity_errors(doc) + _inventory_bundle_errors(repo, doc)


def _activity_errors(doc: dict[str, object]) -> list[str]:
    """The `activities` key of the inventory: a list of objects with the keys of an activity row."""
    p = ROLE_INVENTORY
    out: list[str] = []
    acts = doc.get("activities")
    if _ACTIVITIES_KEY in doc and not isinstance(acts, list):
        out.append(f"{p}: `activities` must be a list")
    for a in acts if isinstance(acts, list) else []:
        if not isinstance(a, dict):
            out.append(f"{p}: activities entry {a!r} must be an object")
            continue
        label = a.get("activity", "?")
        out += [
            f"{p}: activity {label!r} has unknown key '{k}'" for k in a if k not in _INV_ACTIVITY
        ]
        out += [f"{p}: activity {label!r} lacks `{k}`" for k in _INV_ACTIVITY if k not in a]
    return out


def _inventory_bundle_errors(repo: Path, doc: dict[str, object]) -> list[str]:
    """The `bundles` key of the inventory names every bundle of bundles.yaml, and beyond them only our
    own plugins of the register, whose agents the navigator governs too."""
    p = ROLE_INVENTORY
    names = [b["name"] for b in _bundle_list(repo) or []]
    listed = doc.get(_BUNDLES_KEY)
    if not (isinstance(listed, Iterable) and names):
        return []
    own = _own_plugins(repo)
    found = [n for n in map(str, listed) if n not in own]
    if sorted(found) != sorted(names):
        extra = sorted(set(found) - set(names))
        absent = sorted(set(names) - set(found))
        return [
            f"{p}: `bundles` differs from bundles.yaml (not in bundles.yaml: {extra}; missing: {absent})"
        ]
    return []


def _role_inventory(repo: Path) -> tuple[_Inventory | None, list[str]]:
    """The inventory document and the errors of its schema, or None and one error line when the file is
    missing, is not JSON or is not an object. Never raises."""
    if not (repo / ROLE_INVENTORY).exists():
        return None, [f"{ROLE_INVENTORY} does not exist"]
    try:
        raw = json.loads(_read(repo, ROLE_INVENTORY))
    except ValueError as exc:
        return None, [f"{ROLE_INVENTORY} is not valid JSON ({exc})"]
    doc: _Inventory = raw  # the same object, read as the inventory once the two checks below pass
    if not isinstance(raw, dict):
        return None, [f"{ROLE_INVENTORY}: the top level must be an object"]
    if not isinstance(raw.get("roles", {}), dict):
        return None, [f"{ROLE_INVENTORY}: `roles` must be an object of role id to row"]
    return doc, _inventory_schema_errors(repo, raw)


def _tool_allowed(tool: str, patterns: list[str]) -> bool:
    base = "Agent" if tool.startswith("Agent(") else tool
    return any(fnmatch.fnmatchcase(base, pat) for pat in patterns)


def role_inventory(repo: Path) -> list[str]:
    """Hard check (D-6, D-7, INV-1): the inventory file holds the schema of plan-tables T-1, a name stands in
    one `agents` list only, and every agents/*.md stands in a row whose id is its `metadata.role` and whose
    model, effort and tool patterns it keeps."""
    if not (repo / "agents").exists():
        return []
    doc, errors = _role_inventory(repo)
    if doc is None or errors:
        return errors
    roles = doc["roles"]
    out: list[str] = []
    row_of: dict[str, str] = {}
    for rid, row in roles.items():
        for name in row["agents"]:
            if name in row_of:
                out.append(
                    f"{ROLE_INVENTORY}: agent '{name}' stands in the `agents` of roles '{row_of[name]}' "
                    f"and '{rid}' (INV-1)"
                )
            row_of.setdefault(name, rid)
    for agent in _agent_roles(repo):
        who = agent[0]
        name = Path(who).stem
        own = row_of.get(name)
        if own is None:
            out.append(f"{who}: agent '{name}' stands in no row's `agents` of {ROLE_INVENTORY}")
            continue
        out += _agent_row_errors(agent, own, roles[own])
    return out


_AgentRole = tuple[str, object, str | None, bundle_gen.AgentFrontmatter]


def _agent_row_errors(agent: _AgentRole, rid: str, row: _RoleRow) -> list[str]:
    """One agent of `_agent_roles` against its row: the role id, the model, the effort and the tools."""
    who, role, model, fm = agent
    name = Path(who).stem
    out: list[str] = []
    if not isinstance(role, str):
        out.append(f"{who}: no metadata.role as a string (role '{rid}' is its row)")
    elif role != rid:
        out.append(f"{who}: metadata.role is '{role}', but agent '{name}' stands in role '{rid}'")
    if model != row["model"]:
        out.append(
            f"{who}: role '{rid}' takes model '{row['model']}' in {ROLE_INVENTORY}, "
            f"agent '{name}' declares '{model}'"
        )
    if fm.get("effort") != row.get("effort"):
        out.append(
            f"{who}: role '{rid}' takes effort '{row.get('effort')}' in {ROLE_INVENTORY}, "
            f"agent '{name}' declares '{fm.get('effort')}'"
        )
    allow = (row.get("tools") or {}).get("allow", [])
    tools = fm.get("tools")
    if allow and not isinstance(tools, list):  # no `tools:` key inherits every session tool (D-7)
        out.append(
            f"{who}: agent '{name}' has no `tools` list, so it inherits every tool and "
            f"`tools.allow` is no ceiling for role '{rid}'"
        )
    out += [
        f"{who}: tool '{t}' of agent '{name}' matches no `tools.allow` pattern of role '{rid}'"
        for t in (tools if isinstance(tools, list) else [])
        if not _tool_allowed(str(t), allow)
    ]
    return out


def _agent_roles(repo: Path) -> list[_AgentRole]:
    """(agents/<file>, metadata.role, model, frontmatter) per agent whose frontmatter reads."""
    found: list[_AgentRole] = []
    for p in sorted((repo / "agents").glob("*.md")):
        try:
            fm, _ = bundle_gen.agent_frontmatter(repo, p.stem)
        except ValueError:
            continue  # agent_conformance and bundle_gates report an unreadable frontmatter
        meta = fm.get("metadata")
        found.append(
            (
                f"agents/{p.name}",
                meta.get("role") if isinstance(meta, dict) else None,
                fm.get("model"),
                fm,
            )
        )
    return found


# The appetite readers below serve `change_budget` (tools/repo_lint/checks/plan_shape.py), whose budgets
# live in skills/clarity-gate/assets/change-budgets.json. HUGE has no PLAN, so it has no entry there.
_BEFORE_AND_AFTER = 2  # the parts a split at the heading gives when the heading is there


def _appetite_paragraph(proposal: str) -> str | None:
    """The first paragraph under `## Appetite` (the way the navigator's `appetiteOf` reads it), or None."""
    parts = re.split(
        r"^## Appetite\s*$", proposal.replace("\r\n", "\n"), maxsplit=1, flags=re.MULTILINE
    )
    if len(parts) < _BEFORE_AND_AFTER:
        return None
    return re.split(r"\n\s*\n|^## ", parts[1].strip(), maxsplit=1, flags=re.MULTILINE)[0]


def _appetite_of(proposal: str, budgets: dict[str, int]) -> str | None:
    """The appetite declared in the appetite paragraph: the budget keys plus HUGE, whole words only,
    the earliest in the text (the declared size comes first; "Not VERY LARGE" after it is prose),
    the longest name at the same position."""
    para = _appetite_paragraph(proposal)
    if para is None:
        return None
    names = sorted([*budgets, "HUGE"], key=len, reverse=True)
    found = [
        (m.start(), -len(a), a)
        for a in names
        if (m := re.search(rf"(?<![\w-]){re.escape(a)}(?![\w-])", para))
    ]
    return min(found)[2] if found else None
