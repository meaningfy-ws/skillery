"""Bundle checks: bundle requirements, the membership of skills and agents, and the bundle gates.
Each function is `(repo: Path) -> list[str]`, [] when clean."""

from __future__ import annotations

from pathlib import Path

import yaml

from tools import skill_inventory
from tools.bundle_gen import gen as bundle_gen
from tools.repo_lint.reading import (
    _bundle_list,
    _bundle_membership,
    _primary_skill,
    _skill_dirs,
    _skill_md,
)

CORE_BUNDLE = "meaningfy-core"


def bundle_requirements(repo: Path) -> list[str]:
    """Cross-bundle "depends on" edges point into core or a required bundle; core requires
    nothing; required bundles exist; the requirement graph is acyclic (define-catalogue-model D-8).
    Edges come from the inventory's own parser, so there is one reading of the Delegates lines."""
    try:
        bundles = (
            yaml.safe_load((repo / bundle_gen.BUNDLES_FILE).read_text(encoding="utf-8")) or {}
        ).get("bundles", [])
    except (OSError, yaml.YAMLError):
        return []  # bundle_gates reports an unreadable bundles.yaml
    names = {b["name"] for b in bundles}
    requires = {b["name"]: list(b.get("requires") or []) for b in bundles}
    out = _requirement_name_errors(requires, names)
    out += _requirement_cycles(requires, names)
    bundle_of = {s: b["name"] for b in bundles for s in b.get("skills", [])}
    return out + _delegation_errors(repo, bundle_of, requires)


def _requirement_name_errors(requires: dict[str, list[str]], names: set[str]) -> list[str]:
    out: list[str] = []
    for b, reqs in requires.items():
        for req in reqs:
            if req not in names:
                out.append(f"bundle '{b}' requires unknown bundle '{req}'")
            if req == CORE_BUNDLE:
                out.append(f"bundle '{b}' lists '{CORE_BUNDLE}', which is implicit")
    if requires.get(CORE_BUNDLE):
        out.append(f"'{CORE_BUNDLE}' must require nothing")
    return out


_ON_TRAIL, _VISITED = 1, 2  # a bundle's state in the depth-first walk of the requirement graph


def _requirement_cycles(requires: dict[str, list[str]], names: set[str]) -> list[str]:
    """One message per cycle of the requirement graph, found depth-first from each bundle in name order."""
    out: list[str] = []
    state: dict[str, int] = {}

    def visit(node: str, trail: list[str]) -> None:
        if state.get(node) == _ON_TRAIL:
            out.append(
                "bundle requirement cycle: " + " -> ".join(trail[trail.index(node) :] + [node])
            )
            return
        if state.get(node) == _VISITED:
            return
        state[node] = _ON_TRAIL
        for nxt in requires.get(node, []):
            if nxt in names:
                visit(nxt, trail + [node])
        state[node] = _VISITED

    for b in sorted(names):
        visit(b, [])
    return out


def _delegation_errors(
    repo: Path, bundle_of: dict[str, str], requires: dict[str, list[str]]
) -> list[str]:
    """One message per "depends on" edge that leaves its bundle for one it does not require."""
    out: list[str] = []
    skill_names = set(bundle_of)
    for name in _skill_dirs(repo):
        src = bundle_of.get(name)
        if src is None:
            continue
        for dep in skill_inventory._depends_on(_skill_md(repo, name), skill_names, name):
            dst = bundle_of[dep]
            if dst in (src, CORE_BUNDLE):
                continue
            if src == CORE_BUNDLE:
                out.append(
                    f"'{name}' ({CORE_BUNDLE}) delegates to '{dep}' ({dst}); {CORE_BUNDLE} "
                    "requires nothing: reword the hand-off as Related"
                )
            elif dst not in requires.get(src, []):
                out.append(
                    f"'{name}' ({src}) delegates to '{dep}' ({dst}), but '{src}' does not "
                    f"require '{dst}': add it to requires or reword the hand-off as Related"
                )
    return out


def expected_bundle_membership(repo: Path) -> list[str]:
    """Placement check with bundles.yaml as the source of truth: every skill lives in at most
    one bundle (a skill dir in none is work in progress, see `wip_isolation`). Bundle names are not pinned
    (a second bundle definition would drift)."""
    if _bundle_list(repo) is None:
        return []  # reported by bundle_gates
    skill_to_bundles: dict[str, list[str]] = {}
    for bundle, skills in _bundle_membership(repo).items():
        for s in skills:
            skill_to_bundles.setdefault(s, []).append(bundle)
    return [
        f"skill '{s}' is in multiple bundles: {', '.join(bundles)}"
        for s, bundles in sorted(skill_to_bundles.items())
        if len(bundles) > 1
    ]


def agent_bundle_membership(repo: Path) -> list[str]:
    """Every agents/*.md is in at most one bundle of bundles.yaml (none = work in progress,
    rebundle-by-activity D-14), and every listed agent exists
    (single-source-distribution DEC-3), and its one bundle lists its primary skill
    (agent-authoring-standard D-4)."""
    bundles = _bundle_list(repo)
    if bundles is None:
        return []  # reported by bundle_gates
    agent_to_bundles: dict[str, list[str]] = {}
    bundle_skills = {b["name"]: set(b["skills"]) for b in bundles}
    for b in bundles:
        for a in b["agents"]:
            agent_to_bundles.setdefault(a, []).append(b["name"])
    files = (
        {p.stem for p in (repo / "agents").glob("*.md")} if (repo / "agents").exists() else set()
    )
    out: list[str] = []
    for a, homes in sorted(agent_to_bundles.items()):
        if len(homes) > 1:
            out.append(f"agent '{a}' is in multiple bundles: {', '.join(homes)}")
        if a not in files:
            out.append(f"bundles.yaml lists agent '{a}' but agents/{a}.md does not exist")
        elif len(homes) == 1:
            out += _primary_skill_errors(repo, a, homes[0], bundle_skills[homes[0]])
    return out


def _primary_skill_errors(repo: Path, agent: str, bundle: str, skills: set[str]) -> list[str]:
    """agent-authoring-standard D-4: the agent's one bundle lists its primary skill — the first
    `skills:` entry that is neither namespaced nor external. A missing or non-list `skills:` is
    agent_conformance's to report; unparsable frontmatter is bundle_gates'. An agent whose
    `skills:` holds no local skill has no primary skill to place and passes
    (delivery-process-and-tools D-25)."""
    try:
        fm = bundle_gen.agent_frontmatter(repo, agent)[0]
    except ValueError:
        return []
    if not isinstance(fm.get("skills"), list):
        return []
    primary = _primary_skill(fm)
    if primary is not None and primary not in skills:
        return [f"agent '{agent}' is in bundle '{bundle}' but its primary skill '{primary}' is not"]
    return []


def bundle_gates(repo: Path) -> list[str]:
    """Delegate to tools.bundle_gen: bundles.yaml validates, the renderings
    (marketplace.json, bundles/ links) match it, and versions agree."""
    return bundle_gen.gate_errors(repo)
