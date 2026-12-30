"""Foundation checks: the canonical binding, hooks, mods, CLI-agnostic bodies, the binding size, the
activity tools table, orchestration coverage, work-in-progress isolation and procedure preload.
Each check is `(repo: Path) -> list[str]`, [] when clean."""

from __future__ import annotations

import fnmatch
import json
import re
from collections.abc import Iterable
from pathlib import Path
from typing import TypedDict

import yaml

from tools import skill_inventory
from tools.repo_lint.reading import (
    _CLI_ISM,
    HIDE_KEY,
    ROLE_INVENTORY,
    SKILLS_DIR,
    _agent_skill_lists,
    _bundle_list,
    _bundle_membership,
    _frontmatter,
    _own_plugins,
    _read,
    _skill_dirs,
    _skill_md,
    _skill_paths,
)


def wip_isolation(repo: Path) -> list[str]:
    """A skill or agent listed in no bundle is work in progress and never released
    (rebundle-by-activity D-14); nothing released may depend on it."""
    bundles = _bundle_list(repo)
    if bundles is None:
        return []  # reported by bundle_gates
    paths = _skill_paths(repo)
    released = {s for b in bundles for s in b["skills"]}
    wip = set(paths) - released
    out: list[str] = []
    for s in sorted(released & set(paths)):
        deps = skill_inventory._depends_on(paths[s].read_text(encoding="utf-8"), set(paths), s)
        out += [
            f"skills/{s} is released but delegates to WIP skill '{d}' (in no bundle); "
            f"release '{d}' or drop the hand-off"
            for d in deps
            if d in wip
        ]
    for a in sorted({a for b in bundles for a in b["agents"]}):
        fm = (
            _frontmatter(_read(repo, f"agents/{a}.md"))
            if (repo / "agents" / f"{a}.md").exists()
            else None
        )
        skills = (fm or {}).get("skills") or []
        out += [
            f"agents/{a} is released but loads WIP skill '{s}' (in no bundle); release '{s}' or drop it"
            for s in (skills if isinstance(skills, Iterable) else [])
            if isinstance(s, str) and s in wip
        ]
    return out


def _procedures(repo: Path) -> set[str]:
    """The hidden skills: those whose frontmatter has `disable-model-invocation: true` (skill-types D-3)."""
    return {
        n
        for n in _skill_dirs(repo)
        if (_frontmatter(_skill_md(repo, n)) or {}).get(HIDE_KEY) is True
    }


def procedure_preload(repo: Path) -> list[str]:
    """No agent preloads a `procedure` under `skills:`: it is never listed, only typed."""
    procedures = _procedures(repo)
    return [
        f"agent '{agent}' preloads procedure '{s}' under skills:"
        for agent, skills in _agent_skill_lists(repo).items()
        for s in skills
        if s.split(":", 1)[-1] in procedures
    ]


# ------------------------------------------- foundation invariants (DEC-12/13)
VERSION_FILE = "VERSION"
HOOKS_INVENTORY = "hooks.yaml"
_VALID_MECHANISM = {"git", "ci", "agent", "mod"}
_VALID_PHASE = {"quality", "phase-gate"}
# The ONLY skill bodies allowed to carry a CLI-specific (/opsx:, /openspec-* or .claude/) reference.
# Source: the `distribution` spec, requirement "Skill bodies are CLI-agnostic" — any other body fails the guard.
_BODY_AGNOSTIC_ALLOWLIST = {"epic-planning", "spec-stewardship", "guardrails", "project-setup"}
_GITNEXUS_BLOCK_START = "<!-- gitnexus:start -->"
_MOD_MECHANISM = "mod"
_MOD_MODULES = "modules"  # the key of a mod's hooks.json that makes it a guard mod


def agents_canonical_invariant(repo: Path) -> list[str]:
    """DEC-12: AGENTS.md is the canonical root binding, CLAUDE.md a thin pointer, neither a
    symlink to the other. Asserts the crisp structural facts (form, not prose)."""
    out: list[str] = []
    agents, claude = repo / "AGENTS.md", repo / "CLAUDE.md"
    for f in (agents, claude):
        if not f.exists():
            out.append(f"{f.name} is missing")
        elif f.is_symlink():
            out.append(f"{f.name} is a symlink (DEC-12 forbids the AGENTS/CLAUDE symlink)")
    if claude.exists() and not claude.is_symlink():
        if agents.name not in claude.read_text(encoding="utf-8"):
            out.append("CLAUDE.md does not point to AGENTS.md (it must be a thin pointer)")
        if _GITNEXUS_BLOCK_START in claude.read_text(encoding="utf-8"):
            out.append("CLAUDE.md contains a gitnexus block (it lives in AGENTS.md only)")
    return out


def hooks_inventory_shape(repo: Path) -> list[str]:
    """DEC-13: the hook intent inventory is well-formed — every hook has id/intent/provenance and
    at least one binding; every binding's mechanism/phase is valid; the inventory version tracks
    the root VERSION."""
    path = repo / HOOKS_INVENTORY
    if not path.exists():
        return [f"{HOOKS_INVENTORY} is missing"]
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        return [f"{HOOKS_INVENTORY} failed to parse: {exc}"]
    out: list[str] = []
    version = str(data.get("version", "")).strip()
    if (repo / VERSION_FILE).exists():
        root_version = _read(repo, VERSION_FILE).strip()
        if version != root_version:
            out.append(f"inventory version '{version}' != VERSION '{root_version}'")
    seen: set[str] = set()
    for hook in data.get("hooks", []) or []:
        hid = (hook or {}).get("id")
        if not hid:
            out.append("a hook has no 'id'")
            continue
        if hid in seen:
            out.append(f"duplicate hook id '{hid}'")
        seen.add(hid)
        out += _hook_errors(hid, hook)
    return out


class _Hook(TypedDict, total=False):
    """One hook of hooks.yaml, as `_hook_errors` reads it."""

    intent: str
    provenance: str
    bindings: list[dict[str, str] | None]


def _hook_errors(hid: str, hook: _Hook) -> list[str]:
    """The faults of one hook that has an id: its intent, its provenance and each binding."""
    out: list[str] = []
    if not hook.get("intent"):
        out.append(f"hook '{hid}' has no 'intent'")
    if not hook.get("provenance"):
        out.append(f"hook '{hid}' has no 'provenance'")
    bindings = hook.get("bindings") or []
    if not bindings:
        out.append(f"hook '{hid}' has no bindings")
    for b in bindings:
        if (b or {}).get("mechanism") not in _VALID_MECHANISM:
            out.append(f"hook '{hid}': bad mechanism '{(b or {}).get('mechanism')}'")
        if (b or {}).get("phase") not in _VALID_PHASE:
            out.append(f"hook '{hid}': bad phase '{(b or {}).get('phase')}'")
    return out


def mod_bindings_match(repo: Path) -> list[str]:
    """navigator DD-10: the hook ids with a `mod` binding in hooks.yaml are exactly the rule ids
    (`id: '<hook id>'`) declared in mods/*/lib/strict.ts — no intent without its rule, no rule
    without its intent. A plain mod (a mods/ folder whose hooks.json has no `modules`) needs no rule
    but must have a mod intent of its own name, and the other way round. Silent without hooks.yaml."""
    path = repo / HOOKS_INVENTORY
    if not path.exists():
        return []
    try:
        hooks = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("hooks") or []
    except yaml.YAMLError:
        return []  # hooks_inventory_shape reports it
    declared = {
        h.get("id")
        for h in hooks
        if isinstance(h, dict)
        and any((b or {}).get("mechanism") == _MOD_MECHANISM for b in h.get("bindings") or [])
    }
    coded = {
        m
        for f in sorted(repo.glob("mods/*/lib/strict.ts"))
        for m in re.findall(
            r"\bid:\s*'([^']+)'", re.sub(r"//[^\n]*", "", f.read_text(encoding="utf-8"))
        )
    }
    plain = set()
    for f in repo.glob("mods/*/hooks.json"):
        try:
            if _MOD_MODULES not in json.loads(f.read_text(encoding="utf-8")):
                plain.add(f.parent.name)
        except (OSError, ValueError, TypeError):
            pass  # unreadable: bundle_gates reports a malformed hooks.json
    return (
        [
            f"{HOOKS_INVENTORY}: mod hook '{h}' has no rule in mods/*/lib/strict.ts"
            for h in sorted(declared - coded - plain, key=str)
        ]
        + [
            f"mods/*/lib/strict.ts: rule '{h}' has no mod hook in {HOOKS_INVENTORY}"
            for h in sorted(coded - declared)
        ]
        + [
            f"mods/{m}: plain mod has no mod hook '{m}' in {HOOKS_INVENTORY}"
            for m in sorted(plain - declared)
        ]
    )


def body_agnosticism(repo: Path) -> list[str]:
    """Skill bodies are CLI-agnostic except the recorded allowlist (delegated spine / scaffolder /
    per-CLI permission file). Any OTHER SKILL.md body introducing a /opsx:, /openspec-* or .claude/ reference is
    a new Claude-ism and fails — so the recorded cosmetic gaps cannot silently spread."""
    out: list[str] = []
    for name, path in _skill_paths(repo).items():
        if name in _BODY_AGNOSTIC_ALLOWLIST:
            continue
        if _CLI_ISM.search(path.read_text(encoding="utf-8")):
            out.append(
                f"{name}: SKILL.md body has a CLI-specific (/opsx:, /openspec-* or .claude/) reference "
                f"not in the body-agnosticism allowlist"
            )
    return out


_LEAD_AGENT = "team-lead"  # the inventory's `lead` is the lead's agent
_INVENTORY_LEAD = "lead"


def activity_tools_table(repo: Path) -> list[str]:
    """The activity table must never name a tool an agent cannot call: every backticked token of an
    inventory activity's `use` must match (fnmatch, globs included) a `tools:` entry of each agent in
    its `agents`, and every such agent must exist. `fallback` is not checked (G-6). Silent when the
    inventory is absent or unreadable (`role_inventory` reports that)."""
    inventory = repo / ROLE_INVENTORY
    if not inventory.exists():
        return []
    try:
        activities = json.loads(inventory.read_text(encoding="utf-8")).get("activities") or []
    except (ValueError, AttributeError):
        return []
    carried = {
        p.stem: (_frontmatter(p.read_text(encoding="utf-8")) or {}).get("tools") or []
        for p in sorted((repo / "agents").glob("*.md"))
    }
    tools = {
        stem: [str(t) for t in (listed if isinstance(listed, Iterable) else [])]
        for stem, listed in carried.items()
    }
    out: list[str] = []
    for row in (r for r in activities if isinstance(r, dict)):
        label = row.get("activity")
        for name in row.get("agents") or []:
            agent = _LEAD_AGENT if name == _INVENTORY_LEAD else name
            if agent not in tools:
                out.append(f"activity-tools row '{label}': unknown agent '{name}'")
                continue
            out += [
                f"activity-tools row '{label}': agent '{agent}' does not carry tool '{t}'"
                for t in re.findall(r"`([^`]+)`", str(row.get("use") or ""))
                if not any(fnmatch.fnmatchcase(t, e) for e in tools[agent])
            ]
    return out


BINDING_TEMPLATE = "skills/project-setup/assets/templates/agentic/AGENTS.md.tmpl"
_BUDGET_LINE = re.compile(r"<!-- size budget: (\d+) characters -->")


def binding_size(repo: Path) -> list[str]:
    """The binding stays small (delivery-process-and-tools D-13, INV-2): AGENTS.md and its template,
    each measured in characters without a leading budget-comment line, must not exceed the figure in
    that comment on the template's first line. A template without a well-formed comment fails.
    Silent when the template is absent."""
    tmpl = repo / BINDING_TEMPLATE
    if not tmpl.exists():
        return []
    text = tmpl.read_text(encoding="utf-8")
    m = _BUDGET_LINE.fullmatch(text.split("\n", 1)[0].rstrip("\r"))
    if not m:
        return [
            f"{BINDING_TEMPLATE}: first line must be the comment '<!-- size budget: N characters -->'"
        ]
    budget = int(m.group(1))
    out: list[str] = []
    for path in (repo / "AGENTS.md", tmpl):
        if not path.exists():
            continue
        body = path.read_text(encoding="utf-8")
        first, _, rest = body.partition("\n")
        if _BUDGET_LINE.fullmatch(first.rstrip("\r")):
            body = rest
        if len(body) > budget:
            out.append(
                f"{path.relative_to(repo).as_posix()}: {len(body)} characters, over the budget of {budget}; "
                f"cut prose, do not raise the figure"
            )
    return out


_ORCH_SKILL = "skill-orchestration"
_BACKTICKED = re.compile(r"`([^`]+)`")
_BEFORE_COLON = re.compile(r"(?:`[^`]*`|[^`:])*")  # up to the first colon outside backticks


def _orchestration_rows(path: Path) -> list[tuple[int, list[str], list[str]]]:
    """The data rows of a reference table as (row number from 1, column-2 names, column-3 external
    names): the header and `|---|` lines are skipped; column 3 is read before each item's first colon."""
    rows: list[tuple[int, list[str], list[str]]] = []
    in_table = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            in_table = False
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not in_table:  # the header line of a table
            in_table = True
            continue
        if all(re.fullmatch(r":?-+:?", c) for c in cells):
            continue
        cells += [""] * (3 - len(cells))
        external = [
            n
            for item in cells[2].split(";")
            if (before := _BEFORE_COLON.match(item))  # matches every string, the empty one too
            for n in _BACKTICKED.findall(before.group())
        ]
        rows.append((len(rows) + 1, _BACKTICKED.findall(cells[1]), external))
    return rows


def orchestration_coverage(repo: Path) -> list[str]:
    """Every skill and every `bundle` register name is in a row of skills/skill-orchestration, every
    external name in a row is registered, and a `bundle` name sits in its bundle's reference
    (orchestrate-external-skills D-11). A plugin of ours in the register counts as a bundle, and its
    skills may stand in a row. Silent without the skill, or with an invalid bundles.yaml."""
    root = repo / SKILLS_DIR / _ORCH_SKILL
    listed = _bundle_list(repo)
    if not root.is_dir() or listed is None:
        return []
    own = _own_plugins(repo)
    bundles = {b["name"] for b in listed} | set(own)
    entries = []
    path = repo / skill_inventory.DEPENDENCIES_FILE
    if path.exists():
        entries = [
            d for d in yaml.safe_load(path.read_text(encoding="utf-8")) or [] if isinstance(d, dict)
        ]
    registered = {n for d in entries if isinstance(d.get("skills"), list) for n in d["skills"]}
    owner = {
        n: d["bundle"]
        for d in entries
        if d.get("bundle") and isinstance(d.get("skills"), list)
        for n in d["skills"]
    }
    skills = set(_skill_dirs(repo))
    known = skills.union(*own.values())
    prefix, out = _ORCH_SKILL + ":", []
    mine: set[str] = set()
    external: set[str] = set()
    for ref in sorted((root / "references").glob("*.md")):
        rel = f"references/{ref.name}"
        if ref.stem not in bundles:
            out.append(f"{prefix} {rel} is not a bundle")
        for n, names, outside in _orchestration_rows(ref):
            mine.update(names)
            external.update(
                x.rsplit(":", 1)[-1] for x in outside
            )  # `plugin:skill` is the register's `skill`
            out += [
                f"{prefix} {rel} row {n} names '{x}', which is not a skill or agent"
                for x in names
                if x not in known and not (repo / "agents" / f"{x}.md").is_file()
            ]
            for x in outside:
                bare = x.rsplit(":", 1)[-1]
                if bare not in registered:
                    out.append(f"{prefix} {rel} row {n} names '{x}', which is not registered")
                elif bare in owner and owner[bare] != ref.stem:
                    out.append(
                        f"{prefix} {rel} row {n} names '{x}', which belongs to bundle '{owner[bare]}'"
                    )
    home = {s: b for b, members in _bundle_membership(repo).items() for s in members}
    for s in sorted(skills - mine - {_ORCH_SKILL}):
        file = (
            f"; add it to {SKILLS_DIR}/{_ORCH_SKILL}/references/{home[s]}.md" if s in home else ""
        )
        out.append(f"{prefix} skills/{s} is in no row{file}")
    out += [f"{prefix} '{x}' is registered and in no row" for x in sorted(set(owner) - external)]
    return out
