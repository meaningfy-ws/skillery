"""Repository self-consistency guardrail.

The repo embodies its own cosmic-python thesis: a thin read layer (bundles.yaml
via tools.bundle_gen + skill files) feeds pure check functions; ``main`` is the
entrypoint. Each public ``*_errors``/``*_gaps``/``*_mismatch`` function returns
a list of human-readable problems ([] == clean) so checks compose and test
trivially.
"""

from __future__ import annotations

import csv
import fnmatch
import json
import os
import re
import subprocess
import sys
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import TypedDict
from urllib.parse import unquote

import yaml

from tools import skill_inventory
from tools.bundle_gen import gen as bundle_gen
from tools.repo_lint import contract
from tools.repo_lint.contract import CheckResult, Finding
from tools.roadmap import derive as roadmap_derive
from tools.skill_inventory import USE_CASE_STATUSES, USE_CASES_DIR

SKILLS_DIR = "skills"
README = "README.md"
# Hard ceiling that flags genuinely bloated files; ~500 stays the soft target
# in CONTRIBUTING. The established `architecture` skill is ~618 lines and fine.
MAX_SKILL_LINES = 650
# The Agent Skills specification's top-level frontmatter keys (agentskills.io/specification), and
# the Claude-only keys skillery accepts on top of them.
SPEC_SKILL_KEYS = ("name", "description", "license", "compatibility", "metadata", "allowed-tools")
CLAUDE_ONLY_SKILL_KEYS = ("argument-hint", "disable-model-invocation")
MAX_DESCRIPTION_CHARS = 1024  # the specification's hard limit
HIDE_KEY = "disable-model-invocation"
# The lean standard (docs/modules/ROOT/pages/development/creating-skills.adoc#the-lean-standard):
# body plus references at most 24 KB (failing), body target 6 KB (advisory).
PROSE_BUDGET = 24576
LEAN_BODY_TARGET = 6144
SKILL_BUDGET_FILE = "skill-budget.yaml"

# gherkin-writer: a DEC-7 backlog candidate
# (docs/modules/ROOT/pages/development/agent-template.adoc), not a retired name
ALL_AGENT_NAMES = {
    "implementer",
    "code-reviewer",
    "epic-planner",
    "system-architect",
    "conceptual-modeller",
    "proposal-writer",
    "sales-agent",
    "team-lead",
    "release-manager",
    "technical-writer",
    "lawyer",
}
# Non-namespaced skills that legitimately live in OTHER plugins (so an agent may load them
# without a local skills/<name>/ dir). Namespaced skills (e.g. `superpowers:tdd`) are external by form.
EXTERNAL_SKILLS = {"stream-coding"}
_NAMESPACE_MARK = ":"  # `plugin:skill`: a skill of another plugin
_PYCACHE = "__pycache__"
_DOCS_DIR = "docs"
_ADOC_SUFFIX, _TEMPLATE_SUFFIX = ".adoc", ".template"
# Files/dirs whose content must never be edited (frozen) — excluded from prose checks.
# `docs/practice/ai-coding/` was the only entry and is no longer frozen as of the
# `define-meaningfy-lifecycle` change: its premise ("content must never be edited") became
# false the moment that change rewrote `build-lifecycle.md` in place. Left empty (not deleted)
# so the mechanism stays available for a future freeze without speculative re-engineering.
FROZEN_GLOBS: tuple[str, ...] = ()

_FRONTMATTER = re.compile(r"^---\n(.*?)\n---", re.DOTALL)
# A link target may hold one level of balanced parentheses (filenames like
# "Handbook (2026).pdf"); targets are percent-decoded before the existence check.
_MD_LINK = re.compile(r"\[[^\]]*\]\(((?:[^()]|\([^()]*\))+)\)")
# A line that points to the owner rather than restating it — used by the ownership
# tripwire to skip legitimate delegation/pointers (not re-specifications).
_DELEGATES = re.compile(
    r"→\s*follow|\bfollow\b|\bsee\b|\bowned by\b|\bdelegate|\bdefer|\bvia\b|\bper\b\s+`?\w",
    re.IGNORECASE,
)
# `.claude/` is agent/tool working-state — planning docs (EPIC/PLAN/RESEARCH) and
# tool-installed skills (e.g. GitNexus's own) — not the published catalogue, so prose
# checks skip it. (`.claude-plugin/` is a distinct part and is NOT skipped.)
# `bundles/` holds symlinks into skills/ and agents/ (rendered from bundles.yaml); walking it
# would report every skill twice. Prose/link checks skip it.
_SKIP_DIRS = {
    ".git",
    ".venv",
    "node_modules",
    ".idea",
    "__pycache__",
    ".claude",
    "bundles",
    ".worktrees",
}
# Under docs/ the name `bundles` is a documentation folder, not the rendered one.
_DOCS_SKIP_DIRS = _SKIP_DIRS - {"bundles"}


# ---------------------------------------------------------------- read layer
def _read(repo: Path, rel: str) -> str:
    return (repo / rel).read_text(encoding="utf-8")


def _bundle_list(repo: Path) -> list[bundle_gen.Bundle] | None:
    """bundles.yaml via its one validator; None when it is invalid. The membership checks then
    skip, and `bundle_gates` reports the validation error once."""
    try:
        return bundle_gen.load(repo)["bundles"]
    except ValueError:
        return None


def _marketplace_skills(repo: Path) -> list[str]:
    return [s for b in _bundle_list(repo) or [] for s in b["skills"]]


def _skill_paths(repo: Path) -> dict[str, Path]:
    """Map skill-name → its SKILL.md, tolerating BOTH the flat layout
    (``skills/<name>/SKILL.md``) and the phase-nested layout
    (``skills/<phase>/<name>/SKILL.md``). The skill name is always the basename
    of the directory holding SKILL.md — independent of the phase folder."""
    root = repo / SKILLS_DIR
    out: dict[str, Path] = {}
    if not root.exists():
        return out
    for p in sorted(root.iterdir()):
        if not p.is_dir():
            continue
        if (p / "SKILL.md").exists():  # flat: skills/<name>/
            out[p.name] = p / "SKILL.md"
            continue
        for q in sorted(p.iterdir()):  # nested: skills/<phase>/<name>/
            if q.is_dir() and (q / "SKILL.md").exists():
                out[q.name] = q / "SKILL.md"
    return out


def _skill_dirs(repo: Path) -> list[str]:
    return sorted(_skill_paths(repo))


def _skill_md(repo: Path, name: str) -> str:
    return _skill_paths(repo)[name].read_text(encoding="utf-8")


def _frontmatter(text: str) -> dict[str, object] | None:
    """Parse the YAML frontmatter tolerantly — the platform's loader is lenient
    (e.g. unquoted colons in descriptions), so the validator must not be stricter."""
    m = _FRONTMATTER.match(text)
    if not m:
        return None
    block = m.group(1)
    try:
        data = yaml.safe_load(block)
        if isinstance(data, dict):
            return data
    except yaml.YAMLError:
        pass
    out: dict[str, object] = {}
    for line in block.splitlines():
        mm = re.match(r"^([A-Za-z][\w-]*):\s?(.*)$", line)
        if mm:
            out.setdefault(mm.group(1), mm.group(2).strip())
    return out


# Archived OpenSpec changes are a frozen historical record (e.g. the migrated
# `.claude/` planning docs) — preserved as-is, not held to live-link standards.
_ARCHIVE_PREFIX = "openspec/changes/archive/"


_PAGES_DIR = "docs/modules/ROOT/pages"


def _iter_text_files(repo: Path) -> Iterator[Path]:
    for path in repo.rglob("*"):
        if path.suffix not in (".md", ".adoc", ".template"):
            continue
        if any(part in _SKIP_DIRS for part in path.relative_to(repo).parts):
            continue
        if str(path.relative_to(repo)).startswith(_ARCHIVE_PREFIX):
            continue
        yield path


def _is_frozen(repo: Path, path: Path) -> bool:
    rel = str(path.relative_to(repo))
    return any(rel.startswith(g) for g in FROZEN_GLOBS)


# ------------------------------------------------------------------- checks
def missing_skill_dirs(repo: Path) -> list[str]:
    if _bundle_list(repo) is None:
        return []  # reported by bundle_gates
    dirs = set(_skill_dirs(repo))
    return [
        f"bundles.yaml lists '{s}' but skills/{s}/SKILL.md is missing"
        for s in _marketplace_skills(repo)
        if s not in dirs
    ]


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


def frontmatter_present_errors(repo: Path) -> list[str]:
    errs: list[str] = []
    for name in _skill_dirs(repo):
        if _frontmatter(_skill_md(repo, name)) is None:
            errs.append(f"{name}: SKILL.md has no top-of-file YAML frontmatter")
    return errs


def frontmatter_errors(repo: Path) -> list[str]:
    errs: list[str] = []
    for name in _skill_dirs(repo):
        fm = _frontmatter(_skill_md(repo, name))
        if fm is None:
            errs.append(f"{name}: no frontmatter")
            continue
        for field in ("name", "description"):
            if not fm.get(field):
                errs.append(f"{name}: missing '{field}'")
    return errs


def frontmatter_keys(repo: Path) -> list[str]:
    """Skill frontmatter uses only the specification's keys plus the recorded Claude-only ones,
    and `metadata` is a map of strings (the specification's extension point)."""
    allowed = SPEC_SKILL_KEYS + CLAUDE_ONLY_SKILL_KEYS
    out: list[str] = []
    for name in _skill_dirs(repo):
        fm = _frontmatter(_skill_md(repo, name)) or {}
        for key in fm:
            if key not in allowed:
                out.append(
                    f"{name}: frontmatter key '{key}' is not in the Agent Skills specification "
                    f"({', '.join(SPEC_SKILL_KEYS)}) nor Claude-only ({', '.join(CLAUDE_ONLY_SKILL_KEYS)})"
                )
        meta = fm.get("metadata")
        if meta is not None and not (
            isinstance(meta, dict) and all(isinstance(v, str) for v in meta.values())
        ):
            out.append(f"{name}: 'metadata' must map keys to string values")
    return out


def description_too_long(repo: Path, limit: int = MAX_DESCRIPTION_CHARS) -> list[str]:
    out: list[str] = []
    for name in _skill_dirs(repo):
        desc = str((_frontmatter(_skill_md(repo, name)) or {}).get("description", ""))
        if len(desc) > limit:
            out.append(f"{name}: description is {len(desc)} characters (> {limit})")
    return out


_ANGLE_BRACKETS = ("<", ">")


def description_angle_brackets(repo: Path) -> list[str]:
    """Claude Desktop rejects a skill description that contains `<` or `>` (it reads them as XML tags)."""
    out: list[str] = []
    for name in _skill_dirs(repo):
        desc = str((_frontmatter(_skill_md(repo, name)) or {}).get("description", ""))
        if any(bracket in desc for bracket in _ANGLE_BRACKETS):
            out.append(
                f"{name}: description contains '<' or '>'; Claude Desktop drops it as an XML tag"
            )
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


def skill_size_report(repo: Path) -> list[str]:
    """Advisory: SKILL.md bodies above the lean body target."""
    out: list[str] = []
    for name in _skill_dirs(repo):
        n = len(_body(_skill_md(repo, name)).encode())
        if n > LEAN_BODY_TARGET:
            out.append(f"{name}: SKILL.md body is {n} bytes (lean body target {LEAN_BODY_TARGET})")
    return out


FACETS_FILE = "facets.yaml"
CORE_BUNDLE = "meaningfy-core"
_REGISTER_FILE = "docs/modules/ROOT/pages/development/index.adoc"
_REGISTER_SECTION = "== 8. Where things live"
# A row of the register table starts after a blank line; its first cell is `path` or `+folder/**+`.
_REGISTER_VIEW = re.compile(r"^\n\|\s*`\+?([^`]+?)\+?`", re.MULTILINE)


def facets_declared(repo: Path) -> list[str]:
    """Every skill and agent declares one allowed value per facet of facets.yaml under `metadata`
    (define-catalogue-model DEC-1, D-2). Silent where the repo has no facets.yaml."""
    path = repo / FACETS_FILE
    if not path.exists():
        return []
    vocab = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("facets", {})
    files = [(n, p) for n, p in _skill_paths(repo).items()]
    if (repo / "agents").exists():
        files += [(f"agents/{p.stem}", p) for p in sorted((repo / "agents").glob("*.md"))]
    out: list[str] = []
    for label, p in files:
        meta = (_frontmatter(p.read_text(encoding="utf-8")) or {}).get("metadata") or {}
        for facet, values in vocab.items():
            v = meta.get(facet) if isinstance(meta, dict) else None
            if v is None:
                out.append(f"{label}: missing facet 'metadata.{facet}'")
            elif not isinstance(v, str) or v not in values:
                out.append(f"{label}: facet '{facet}' is {v!r}; allowed: {', '.join(values)}")
    return out


# The bold-labelled blocks of spec.md (architecture-as-docs D-8).
USE_CASE_SECTIONS = (
    "Brief Description",
    "Stakeholders and Interests",
    "Out of Scope",
    "Artefacts",
    "Evidence",
    "Feedback Loop",
    "Slices",
    "Open Points",
)
# Each fact has one home: spec.md (by the pattern the generator reads it with) or catalogue.yaml (D-6).
_UC_SPEC_FIELDS = skill_inventory._UC_BODY
_SERVED_BY = "served_by"
_UC_CATALOGUE_FIELDS = ("area", _SERVED_BY, "status")
_UC_THEN, _UC_AND = "\n- **THEN** ", "\n- **AND** "  # an extension's outcome and its guarantee
# The sections the form carries as parts of its scenarios.
_UC_SCENARIO_PARTS = {
    "Preconditions (GIVEN)": r"^- \*\*GIVEN\*\* ",
    "Main Success Scenario (.MS)": r"^#### Scenario: \S+\.MS ",
    "Extensions (.E)": r"^#### Scenario: \S+\.E\d",
}


def _use_case_folders(repo: Path) -> list[Path]:
    root = repo / USE_CASES_DIR
    return sorted(d for d in root.iterdir() if d.is_dir()) if root.exists() else []


def _use_case_facts(folder: Path) -> dict[str, object] | None:
    """catalogue.yaml as a mapping; None where it is absent or not one."""
    path = folder / "catalogue.yaml"
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else None
    except yaml.YAMLError:
        return None
    return data if isinstance(data, dict) else None


def _use_case_body(rel: str, text: str) -> list[str]:
    """spec.md's share of the rule: its fields and every section of the form."""
    out = [
        f"{rel}: missing '{k}'"
        for k, pattern in _UC_SPEC_FIELDS.items()
        if not pattern.search(text)
    ]
    out += [
        f"{rel}: no '**{h}:**' block"
        for h in USE_CASE_SECTIONS
        if not re.search(rf"^\*\*{re.escape(h)}:\*\*", text, re.MULTILINE)
    ]
    out += [
        f"{rel}: no {part}"
        for part, pattern in _UC_SCENARIO_PARTS.items()
        if not re.search(pattern, text, re.MULTILINE)
    ]
    extensions = [
        b
        for b in re.split(r"^#### Scenario: ", text, flags=re.MULTILINE)
        if re.match(r"\S+\.E\d", b)
    ]
    return out + [
        f"{rel}: no Minimal Guarantees (AND under an extension's THEN) in {b.split()[0]}"
        for b in extensions
        if _UC_AND not in b.partition(_UC_THEN)[2]
    ]


def _use_case_title_errors(repo: Path, folder: Path, text: str, seen: dict[str, str]) -> list[str]:
    """spec.md's title line: the id, once in the catalogue, and the folder named after the title."""
    rel = f"{USE_CASES_DIR}/{folder.name}/spec.md"
    title = skill_inventory._UC_TITLE.match(text)
    if not title:
        return [f"{rel}: missing 'id'", f"{rel}: missing 'title'"]
    out: list[str] = []
    uid, name = title["id"], title["title"].strip()
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if folder.name not in (slug, f"{slug}-use-case"):  # D-7
        out.append(f"{rel}: folder does not match the title '{name}'")
    elif folder.name != slug and not (repo / "openspec/specs" / slug).is_dir():
        out.append(f"{rel}: suffix '-use-case' without a capability 'openspec/specs/{slug}'")
    if uid in seen:
        out.append(f"{rel}: duplicate id '{uid}' (also {seen[uid]})")
    seen.setdefault(uid, rel)
    return out


def _use_case_fact_errors(rel: str, fm: dict[str, object], areas: dict[str, object]) -> list[str]:
    """catalogue.yaml's keys: none of spec.md's, each of its own, a known area and status."""
    out = [
        f"{rel}: '{k}' belongs in spec.md only"
        for k in ("id", "title", *_UC_SPEC_FIELDS)
        if k in fm
    ]
    out += [
        f"{rel}: missing '{k}'"
        for k in _UC_CATALOGUE_FIELDS
        if (k not in fm if k == _SERVED_BY else not fm.get(k))
    ]
    if fm.get("area") and fm["area"] not in areas:
        out.append(f"{rel}: area '{fm['area']}' is not in {FACETS_FILE}")
    if fm.get("status") and fm["status"] not in USE_CASE_STATUSES:
        out.append(f"{rel}: status '{fm['status']}'; allowed: {', '.join(USE_CASE_STATUSES)}")
    return out


def _served_by_errors(
    rel: str, fm: dict[str, object], agents: set[str], skills: set[str]
) -> list[str]:
    out: list[str] = []
    served = fm.get(_SERVED_BY) or {}
    if not isinstance(served, dict):
        out.append(f"{rel}: served_by must be {{agents: [...], skills: [...]}}")
        served = {}
    out += [
        f"{rel}: served_by agent '{a}' is not in agents/"
        for a in served.get("agents") or []
        if a not in agents
    ]
    out += [
        f"{rel}: served_by skill '{s}' is not in skills/"
        for s in served.get("skills") or []
        if s not in skills
    ]
    return out


def use_case_catalogue(repo: Path) -> list[str]:
    """Every `architecture/use-cases/<name>/` holds a White use case: spec.md in the use case form and
    catalogue.yaml with its catalogue facts (architecture-as-docs D-6 to D-8). Silent where the repo
    has no architecture/use-cases/."""
    vocab = (
        (yaml.safe_load((repo / FACETS_FILE).read_text(encoding="utf-8")) or {}).get("facets", {})
        if (repo / FACETS_FILE).exists()
        else {}
    )
    areas = vocab.get("area", {})
    skills = set(_skill_paths(repo))
    agents = (
        {p.stem for p in (repo / "agents").glob("*.md")} if (repo / "agents").exists() else set()
    )
    seen: dict[str, str] = {}
    out: list[str] = []
    for folder in _use_case_folders(repo):
        home = f"{USE_CASES_DIR}/{folder.name}"
        absent = [
            f"{home}: no {n}" for n in ("spec.md", "catalogue.yaml") if not (folder / n).exists()
        ]
        if absent:
            out += absent
            continue
        rel = f"{home}/spec.md"
        text = (folder / "spec.md").read_text(encoding="utf-8")
        out += _use_case_title_errors(repo, folder, text, seen)
        out += _use_case_body(rel, text)

        rel = f"{home}/catalogue.yaml"
        fm = _use_case_facts(folder)
        if fm is None:
            out.append(f"{rel}: not a YAML mapping")
            continue
        out += _use_case_fact_errors(rel, fm, areas)
        out += _served_by_errors(rel, fm, agents, skills)
    return out


def use_case_coverage(repo: Path) -> list[str]:
    """Every skill and agent appears in the served_by of at least one use case (rebundle-by-activity
    D-2). Silent where the repo has no architecture/use-cases/."""
    if not (repo / USE_CASES_DIR).exists():
        return []
    served: set[str] = set()
    for folder in _use_case_folders(repo):
        by = (_use_case_facts(folder) or {}).get("served_by") or {}
        if isinstance(by, dict):
            served |= {f"agents/{a}" for a in by.get("agents") or []}
            served |= {f"skills/{s}" for s in by.get("skills") or []}
    agents = (
        sorted(p.stem for p in (repo / "agents").glob("*.md")) if (repo / "agents").exists() else []
    )
    return [
        f"{item}: serves no use case (add it to a use case's served_by)"
        for item in [f"skills/{s}" for s in sorted(_skill_paths(repo))]
        + [f"agents/{a}" for a in agents]
        if item not in served
    ]


_DEP_REQUIRED = ("name", "kind", "source", "pin", "provenance", "used_by", "claude_install")
_DEP_OPTIONAL = (
    "summary",
    "transport",
    "notes",
    "why",
    "hosting",
    "skills",
    "bundle",
    "optional",
    "per_project",
)
_KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
_SKILLS_CLI = "skills-cli"  # the entry whose pin the install commands repeat
_MCP_SERVER_KIND, _SKILL_KIND = "mcp-server", "skill"
_DEP_BUNDLE, _DEP_SKILLS = "bundle", "skills"  # the optional keys of an entry


def dependencies_register(repo: Path) -> list[str]:
    """dependencies.yaml entries carry the D-7 fields (rebundle-by-activity): known keys, a known
    kind and the required fields."""
    path = repo / skill_inventory.DEPENDENCIES_FILE
    if not path.exists():
        return []
    entries = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    if not isinstance(entries, list):
        return [f"{path.name}: must be a list of entries"]
    out: list[str] = []
    owners: dict[str, str] = {}
    listed = _bundle_list(
        repo
    )  # None: invalid file, `bundle_gates` reports it and membership skips
    bundle_names = None if listed is None else {b["name"] for b in listed}
    cli_pin = next(
        (
            str(d.get("pin"))
            for d in entries
            if isinstance(d, dict) and d.get("name") == _SKILLS_CLI
        ),
        None,
    )
    for d in entries:
        if not isinstance(d, dict):
            out.append(f"{path.name}: entry {d!r} is not a mapping")
            continue
        who = f"{path.name}: '{d.get('name', '?')}'"
        out += [f"{who} unknown key '{k}'" for k in d if k not in _DEP_REQUIRED + _DEP_OPTIONAL]
        out += [f"{who} missing '{k}'" for k in _DEP_REQUIRED if not d.get(k)]
        out += [
            f"{who} '{k}' must be true or false"
            for k in ("optional", "per_project")
            if not isinstance(d.get(k, False), bool)
        ]
        if d.get("kind") and d["kind"] not in skill_inventory.DEPENDENCY_KINDS:
            out.append(
                f"{who} kind '{d['kind']}'; allowed: {', '.join(skill_inventory.DEPENDENCY_KINDS)}"
            )
        if d.get("kind") == _MCP_SERVER_KIND and not d.get("transport"):
            out.append(f"{who} missing 'transport' (required for an mcp-server)")
        out += _dep_skills(repo, d, who, owners)
        out += _dep_bundle(d, who, bundle_names, cli_pin)
    # The navigator's TC-16 reads `skills:` with a line reader: only the inline `[a, b]` form, bare
    # names, at entry level (DD-28, DD-38); text inside a block string is deeper and never matches.
    out += [
        f"{path.name}: line {i}: 'skills:' must be an inline list of bare names, `skills: [a, b]`"
        for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if re.match(r"^(- |  )skills:", line)
        and not re.match(r"^(- |  )skills:\s*\[[^\]'\"]*\]\s*(#.*)?$", line)
    ]
    return out


_COMMIT = re.compile(r"[0-9a-f]{40}(?![0-9a-f])")


def _dep_bundle(
    d: dict[str, object], who: str, bundle_names: set[str] | None, cli_pin: str | None
) -> list[str]:
    """The optional `bundle:` key (orchestrate-external-skills D-8, D-17, D-18): a bundle of
    bundles.yaml (skipped when that file is invalid), on a `skill` entry that lists its skills,
    whose pin, install commands and skill list agree."""
    if _DEP_BUNDLE not in d:
        return []
    out: list[str] = []
    if not isinstance(d["bundle"], str):
        out.append(f"{who} 'bundle' must be a bundle name")
    elif bundle_names is not None and d["bundle"] not in bundle_names:
        out.append(f"{who} bundle '{d['bundle']}' is not a bundle of bundles.yaml")
    if d.get("kind") != _SKILL_KIND:
        out.append(f"{who} 'bundle' needs kind 'skill'")
    skills = d.get("skills")
    if not (isinstance(skills, list) and skills):
        out.append(f"{who} 'bundle' needs a non-empty 'skills' list")
        skills = None
    return out + _dep_commands(d, who, skills, cli_pin)


def _dep_commands(
    d: dict[str, object], who: str, skills: list[object] | None, cli_pin: str | None
) -> list[str]:
    """D-18: the pin starts with a 40-character commit, and each install command carries it,
    names exactly `skills` after `--skill`, and runs the `skills-cli` pin."""
    commit = _COMMIT.match(str(d.get("pin") or ""))
    out = [] if commit else [f"{who} 'pin' must start with a 40-character commit"]
    field = "claude_install"
    cmd = str(d.get(field) or "")
    if commit and f"#{commit.group(0)}" not in cmd:
        out.append(f"{who} '{field}' must carry '#{commit.group(0)}'")
    named = re.search(r"--skill (.*?) --", cmd)
    if skills and named and named.group(1).split() != skills:
        out.append(
            f"{who} '{field}' names skills '{named.group(1)}', not '{' '.join(map(str, skills))}'"
        )
    version = re.search(r"skills@(\S+)", cmd)
    if cli_pin and version and version.group(1) != cli_pin:
        out.append(
            f"{who} '{field}' uses skills@{version.group(1)}, not the skills-cli pin {cli_pin}"
        )
    return out


def _dep_skills(repo: Path, d: dict[str, object], who: str, owners: dict[str, str]) -> list[str]:
    """The optional `skills:` list (navigator DD-28): kebab names, each in one entry, none shadowing
    a `skills/` directory."""
    if _DEP_SKILLS not in d:
        return []
    names = d["skills"]
    if not isinstance(names, list):
        return [f"{who} 'skills' must be a list"]
    out: list[str] = []
    for n in names:
        if not isinstance(n, str) or not _KEBAB.match(n):
            out.append(f"{who} skill name {n!r} is not kebab-case")
        elif n in owners:
            out.append(f"{who} skill '{n}' is already listed by '{owners[n]}'")
        elif (repo / "skills" / n).is_dir():
            out.append(f"{who} skill '{n}' is a skills/ directory of this catalogue")
        else:
            owners[n] = str(d.get("name", "?"))
    return out


ROADMAP = roadmap_derive.ROADMAP_FILE


def _roadmap_ids(path: Path) -> set[str]:
    """The ids of the roadmap's EPICs and issues; `make roadmap` owns the file's shape."""
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    entries = [e for i in doc.get("initiatives") or [] for e in i.get("epics") or []]
    return {e.get("id") for e in entries + (doc.get("issues") or [])}


def use_case_changes_registered(repo: Path) -> list[str]:
    """A partial or missing use case names a change that the roadmap lists
    (architecture-as-docs DEC-4). Silent without architecture/use-cases/ or without the roadmap."""
    roadmap = repo / ROADMAP
    if not roadmap.exists():
        return []
    listed = _roadmap_ids(roadmap)
    out: list[str] = []
    for folder in _use_case_folders(repo):
        fm = _use_case_facts(folder) or {}
        status, change = fm.get("status"), str(fm.get("change") or "")
        if status not in ("partial", "missing"):
            continue
        rel = f"{USE_CASES_DIR}/{folder.name}/catalogue.yaml"
        if not change:
            out.append(f"{rel}: status '{status}' needs a change listed in {ROADMAP}")
        elif change not in listed:
            out.append(f"{rel}: change '{change}' is not in {ROADMAP}")
    return out


TOP_LEVEL_FOLDERS = (
    "skills",
    "agents",
    "mods",
    "openspec",
    "docs",
    "tools",
    "tests",
    "quality",
    "architecture",
    ".github",
    ".claude-plugin",
)
_GENERATED_FOLDERS = (
    "bundles",
    "build",
)  # make bundles (committed symlinks), make records-rdf (ignored)
_INSTALLED_FOLDERS = ("node_modules",)  # npm ci (make install), git-ignored like .venv


def top_level_folders(repo: Path) -> list[str]:
    """Only the allowed folders sit at the top level (rebundle-by-activity D-13); other hidden
    folders (.git, .venv, a CLI's own) and generated ones are not the repo's structure."""
    return [
        f"{d.name}/: not an allowed top-level folder (allowed: {', '.join(TOP_LEVEL_FOLDERS)})"
        for d in sorted(repo.iterdir())
        if d.is_dir()
        and not d.name.startswith(".")
        and d.name not in TOP_LEVEL_FOLDERS
        and d.name not in _GENERATED_FOLDERS
        and d.name not in _INSTALLED_FOLDERS
    ]


_QUALITY_DIR = "quality"
_YML_SUFFIX, _FIXTURE_SUFFIX = ".yml", ".py"
_QUALITY_RULE_SUFFIXES = (".yaml", _YML_SUFFIX, ".json", ".ini")


def quality_files(repo: Path) -> list[str]:
    """A Quality check is an executable rule or configuration and carries no prose
    (harden-checks-and-tests D-1): under quality/ only the root README.md, rule and configuration
    files, and a `.py` Semgrep fixture beside a rule `.yaml` of the same stem. Semgrep rules are
    `.yaml` only (the fixture check reads that suffix). The README names every rule and
    configuration file by its exact path under quality/ in backticks."""
    root = repo / _QUALITY_DIR
    if not root.is_dir():
        return []
    readme, out = root / "README.md", []
    try:
        readme_text = readme.read_text(encoding="utf-8") if readme.exists() else ""
    except (OSError, UnicodeDecodeError) as error:
        out.append(f"{_QUALITY_DIR}/README.md: cannot be read ({type(error).__name__})")
        readme_text = None  # one finding for the README; the named check cannot run
    for p in sorted(f for f in root.rglob("*") if f.is_file() and _PYCACHE not in f.parts):
        out += _quality_file_errors(p, p.relative_to(root).as_posix(), readme_text)
    return out


def _quality_file_errors(p: Path, rel: str, readme_text: str | None) -> list[str]:
    """The one message of a file under quality/ that is no check; `rel` is its path under quality/."""
    shown, out = f"{_QUALITY_DIR}/{rel}", []
    if p.name == README:
        if rel != README:
            out.append(f"{shown}: a nested README.md is prose; only quality/README.md is allowed")
    elif p.suffix == _FIXTURE_SUFFIX:
        if not p.with_suffix(".yaml").exists():
            out.append(
                f"{shown}: a .py is allowed only as the fixture of a rule .yaml of the same name"
            )
    elif p.suffix not in _QUALITY_RULE_SUFFIXES:
        out.append(
            f"{shown}: not a check; allowed are {', '.join(_QUALITY_RULE_SUFFIXES)}, "
            "a Semgrep fixture .py and the root README.md"
        )
    elif p.suffix == _YML_SUFFIX and rel.startswith("semgrep/"):
        out.append(f"{shown}: a Semgrep rule is a .yaml file")
    elif readme_text is not None and f"`{rel}`" not in readme_text:
        out.append(f"{shown}: not named in quality/README.md (write `{rel}` in backticks)")
    return out


def cross_skill_paths(repo: Path) -> list[str]:
    """No link from a skill's files resolves outside that skill's folder (restructure D-15,
    widened by rebundle-by-activity D-13): an installed skill has only its own folder, so it names
    another skill and states any other fact itself."""
    dirs = {p.parent.resolve(): name for name, p in _skill_paths(repo).items()}
    out: list[str] = []
    for src_dir in dirs:
        for f in sorted(src_dir.rglob("*.md")):
            for target in _MD_LINK.findall(f.read_text(encoding="utf-8")):
                target = unquote(target.split("#")[0].strip())
                if not target or re.match(r"^[a-z]+:", target):
                    continue
                resolved = (f.parent / target).resolve()
                if resolved.is_relative_to(src_dir):
                    continue
                rel = f.relative_to(repo.resolve()).as_posix()
                owner = next((n for d, n in dirs.items() if resolved.is_relative_to(d)), None)
                out.append(
                    f"{rel}: links into skill '{owner}' ({target}); name the skill instead"
                    if owner
                    else f"{rel}: links outside its skill folder ({target}); "
                    f"state the fact or name the owning skill"
                )
    return out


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


def _register_views(repo: Path) -> list[str] | None:
    path = repo / _REGISTER_FILE
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8")
    start = text.find(_REGISTER_SECTION)
    if start < 0:
        return []
    end = text.find("\n== ", start + 1)
    return _REGISTER_VIEW.findall(text[start : end if end > 0 else len(text)])


def doc_register_complete(repo: Path) -> list[str]:
    """Every documentation file matches a row of the register in the method's section 8: an exact
    path, or a `folder/**` prefix covering every file below it (define-catalogue-model D-8, D-10)."""
    views = _register_views(repo)
    if views is None:
        return []
    exact = {v for v in views if not v.endswith("/**")}
    prefixes = tuple(v[:-2] for v in views if v.endswith("/**"))
    found = (
        p.relative_to(repo)
        for p in (repo / "docs").rglob("*")  # nothing without docs/
        if p.suffix in (".md", ".adoc")
    )
    docs = sorted(p.as_posix() for p in found if not _DOCS_SKIP_DIRS & set(p.parts))
    docs += [f for f in ("README.md", "AGENTS.md", "CLAUDE.md") if (repo / f).exists()]
    return [
        f"{f}: not in the documentation register ({_REGISTER_FILE} §8)"
        for f in docs
        if f not in exact and not f.startswith(prefixes)
    ]


def frontmatter_strict_yaml(repo: Path) -> list[str]:
    """Strict loaders (`npx skills`) skip a skill whose frontmatter is not valid YAML, so
    every skill and agent frontmatter block must parse with `yaml.safe_load` to a dict. The tolerant
    `_frontmatter` stays for the other checks, so each fault is reported once, here."""
    files = [p for p in _skill_paths(repo).values()]
    if (repo / "agents").exists():
        files += sorted((repo / "agents").glob("*.md"))
    out: list[str] = []
    for path in files:
        m = _FRONTMATTER.match(path.read_text(encoding="utf-8"))
        if not m:
            continue  # reported by frontmatter_present_errors
        try:
            ok = isinstance(yaml.safe_load(m.group(1)), dict)
            reason = "not a mapping"
        except yaml.YAMLError as exc:
            ok, reason = False, str(exc).splitlines()[0]
        if not ok:
            out.append(
                f"{path.relative_to(repo).as_posix()}: frontmatter is not strict YAML ({reason})"
            )
    return out


def name_mismatch(repo: Path) -> list[str]:
    out: list[str] = []
    for name in _skill_dirs(repo):
        fm = _frontmatter(_skill_md(repo, name))
        if fm is None:
            continue  # reported by frontmatter_present_errors
        if fm.get("name") != name:
            out.append(f"{name}: frontmatter name '{fm.get('name')}' != dir '{name}'")
    return out


def _bundle_membership(repo: Path) -> dict[str, set[str]]:
    """Bundle name -> set of skill names, read from bundles.yaml (the truth)."""
    return {b["name"]: set(b["skills"]) for b in _bundle_list(repo) or []}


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


def _primary_skill(fm: bundle_gen.AgentFrontmatter) -> str | None:
    """An agent's primary skill: the first `skills:` entry that is neither namespaced nor external
    (agent-authoring-standard D-4)."""
    skills = fm.get("skills")
    listed = skills if isinstance(skills, list) else []
    return next(
        (str(s) for s in listed if _NAMESPACE_MARK not in str(s) and str(s) not in EXTERNAL_SKILLS),
        None,
    )


# Authoring/illustrative docs whose "links" are placeholder examples, not
# navigation: the skill template, the authoring guides, and skill reference
# files. Navigational docs (README, docs/, SKILL.md, plan files) are still
# checked — that is where a moved file leaves a real dangling link.
_TEMPLATE_DIR, _REFERENCES_DIR = "template", "references"


def _is_illustrative(rel_parts: tuple[str, ...]) -> bool:
    # templates carry placeholder links (`references/<question-it-answers>.md`)
    return (
        rel_parts[0] == _TEMPLATE_DIR
        or rel_parts[-1].endswith("-template.md")
        or _REFERENCES_DIR in rel_parts
    )


# ------------------------------------------------- AsciiDoc pages (architecture-as-docs D-13)
# A verbatim or comment block, up to the same delimiter; or one comment line.
_ADOC_VERBATIM = re.compile(
    r"^(-{4,}|\.{4,}|\+{4,}|/{4,}|`{3})[^\n]*?$.*?^\1[ \t]*$|^//[^\n]*$", re.MULTILINE | re.DOTALL
)
_ADOC_CODE_SPAN = re.compile(r"(`+)(?:(?!\n\n).)+?\1", re.DOTALL)
# `xref:target[`, `<<target>>`, `<<target,text>>`
_ADOC_REF = re.compile(r"\bxref:([^\[\s]+)\[|<<([\w.:/#$@-]+)(?:>>|,)")
_ADOC_FILE_LINK = re.compile(r"\blink:(?!:)([^\[\s]+)\[")
_ADOC_ID = re.compile(
    r"\[\[([\w.:-]+)|\[[\w]*#([\w.:-]+?)(?=[\]%,.])|\[id=\"?([\w.:-]+)|\banchor:([\w.:-]+)\["
)
_ADOC_HEADING = re.compile(r"^={2,6}[ \t]+(.+?)[ \t]*$")


def _adoc_prose(text: str) -> str:
    """An AsciiDoc page without its verbatim blocks and comments; the line numbers are kept."""
    return _ADOC_VERBATIM.sub(lambda m: "\n" * m[0].count("\n"), text)


def _adoc_section_id(title: str) -> str:
    """The id Asciidoctor gives a heading with `idprefix: ''` and `idseparator: '-'` (the playbooks)."""
    title = re.sub(r"(?:\b(?:xref|link|pass):|\bhttps?://)[^\s\[]*\[([^\]]*)\]", r"\1", title)
    title = re.sub(r"\{(?:vbar|plus)\}|(?<!\w)_+|_+(?!\w)|&#?\w+;", "", title.lower())
    title = re.sub(r"[^ \w\-.]+", "", title)
    return re.sub(r"[ .\-]+", "-", title).strip("-")


def _adoc_anchors(text: str) -> set[str]:
    """Every id a page offers: the ones it writes, and one per section heading that has none."""
    prose = _adoc_prose(text)
    ids = {next(filter(None, m.groups())) for m in _ADOC_ID.finditer(prose)}
    previous = ""
    seen: dict[str, int] = {}
    for line in prose.splitlines():
        heading = _ADOC_HEADING.match(line)
        if heading and not _ADOC_ID.match(previous):
            slug = _adoc_section_id(heading[1])
            seen[slug] = seen.get(slug, 0) + 1
            ids.add(slug if seen[slug] == 1 else f"{slug}-{seen[slug]}")
        if line.strip():
            previous = line
    return ids


_XREF_UNRESOLVED_MARKS = ("$", "@")  # a resource family (`attachment$`), a version (`2.0@`)
_ANTORA_MODULES = "modules"


def _xref_pages(page: Path, target: str) -> list[Path] | None:
    """The files an xref target may name; None for a resource this check does not resolve (another
    component, a version, an attachment). A module's pages may sit in several components' folders."""
    *prefix, path = target.split(":")
    if len(prefix) > 1 or any(mark in target for mark in _XREF_UNRESOLVED_MARKS):
        return None
    parts = page.parts
    if _ANTORA_MODULES not in parts or path.startswith("./"):
        return [page.parent / path]
    at = len(parts) - 1 - parts[::-1].index(_ANTORA_MODULES)
    component = Path(*parts[:at])
    module = prefix[0] if prefix else parts[at + 1]
    return [p / path for p in sorted(component.parent.glob(f"*/modules/{module}/pages"))]


# A link to a file or a folder of this repository, by its address on GitHub; the punctuation of a
# sentence around a bare address is not part of it.
_REPO_LINK = re.compile(
    rf"{re.escape(skill_inventory.GITHUB)}/(blob|tree)/develop/"
    r"""([^\s\[\]()<>"'*|#?]*[^\s\[\]()<>"'*|#?.,;:!_])(?:[#?][^\s\[\]()<>"'*|]*)?"""
)
_FILE_ADDRESS = "blob"  # GitHub's address of a file; `tree` is a folder's


def _broken_repo_links(repo: Path, text: str) -> list[str]:
    """The addresses on GitHub in `text` that name no file (`blob`) or no folder (`tree`) of this repository."""
    return [
        m[0]
        for m in _REPO_LINK.finditer(text)
        if not (
            (repo / unquote(m[2])).is_file()
            if m[1] == _FILE_ADDRESS
            else (repo / unquote(m[2])).is_dir()
        )
    ]


def _broken_adoc_refs(repo: Path, page: Path, anchors: dict[Path, set[str]]) -> list[str]:
    """The targets of a page that name no file, or an anchor the file lacks. Antora's strict build
    checks neither an anchor nor a page outside the site."""
    prose = _ADOC_CODE_SPAN.sub("", _adoc_prose(page.read_text(encoding="utf-8")))
    out = _broken_repo_links(repo, prose)
    out += [
        t
        for t in _ADOC_FILE_LINK.findall(prose)
        if not re.match(r"[a-z]+:|\{", t) and not (page.parent / unquote(t.split("#")[0])).exists()
    ]
    for m in _ADOC_REF.finditer(prose):
        target = m[1] or m[2]
        if m[2] and re.fullmatch(r"[A-Z][A-Z0-9_]*", target):
            continue  # `<<PROJECT_NAME>>`: a template's placeholder
        path, mark, fragment = target.partition("#")
        if not mark and not path.endswith(".adoc"):
            path, fragment = "", path  # `<<id>>`, `xref:id[]`: an anchor of this page
        files = _xref_pages(page, path) if path else [page]
        if files is None:
            continue
        found = next((f for f in files if f.is_file()), None)
        if found is not None and fragment and found not in anchors:
            anchors[found] = _adoc_anchors(found.read_text(encoding="utf-8"))
        if found is None or (fragment and fragment not in anchors[found]):
            out.append(target if path else f"#{fragment}")
    return out


def broken_links(repo: Path) -> list[str]:
    """A link to a file of this repository that does not exist: Markdown links, and in AsciiDoc pages
    `xref:`, `<<…>>` and `link:`, whose anchors are checked too (D-13). An address on GitHub counts
    when it names `develop`."""
    out: list[str] = []
    anchors: dict[Path, set[str]] = {}
    for md in _iter_text_files(repo):
        if _is_illustrative(md.relative_to(repo).parts):
            continue
        if md.suffix == _ADOC_SUFFIX:
            out += [f"{md.relative_to(repo)} -> {t}" for t in _broken_adoc_refs(repo, md, anchors)]
            continue
        for target in _MD_LINK.findall(md.read_text(encoding="utf-8")):
            out += [f"{md.relative_to(repo)} -> {t}" for t in _broken_repo_links(repo, target)]
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            rel = unquote(target.split("#")[0])
            if not rel:
                continue
            if not (md.parent / rel).exists():
                out.append(f"{md.relative_to(repo)} -> {target}")
    return out


def _body(text: str) -> str:
    """SKILL.md without its frontmatter: size budgets apply to the body (agentskills.io)."""
    m = _FRONTMATTER.match(text)
    return text[m.end() :] if m else text


def skill_too_long(repo: Path, limit: int = MAX_SKILL_LINES) -> list[str]:
    out: list[str] = []
    for name in _skill_dirs(repo):
        n = len(_body(_skill_md(repo, name)).splitlines())
        if n > limit:
            out.append(f"{name}: SKILL.md body is {n} lines (> {limit})")
    return out


# ------------------------------------------------- the lean standard (lean-skills D-3 to D-5)
_BUDGET_CHECK, _POINTERS_CHECK = "budget", "pointers"
_EXEMPTIONS = (_BUDGET_CHECK, _POINTERS_CHECK)
_HEADING_BLOCK = "heading"  # a block's kind; every other block is "text"
_URL_MARK = "://"
_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
_QUOTE = re.compile(r"^\s*>\s?")
_HEADING = re.compile(r"^\s{0,3}#{1,6}\s+(.*?)\s*#*\s*$")
_LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
_TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{3,}")
# One pass in reading order: a link, else a code span, else a path-like word.
_MENTION = re.compile(
    r"\[[^\]]*\]\((?P<link><[^>]*>|(?:[^()]|\([^()]*\))+)\)"
    r"|(?P<tick>`+)(?P<code>.+?)(?P=tick)|(?P<bare>[\w./-]+)"
)
_SENTENCE_END = re.compile(r"[.!?](?=\s|$)")
_CLOSING_LIST = re.compile(
    r"\b(references|see also|further reading|resources|supporting materials?)\b", re.I
)
_PTR, _OTHER = "\x01", "\x02"  # placeholders: a pointer; any other link or code span
_POINTER_FORM = re.compile(
    rf"^(read|open) {_PTR}(, {_PTR})*( and {_PTR})? (when|if|before|after|while|once|whenever|until|unless) "
    r".+?: it (adds|gives|holds) .+$",
    re.I,
)
_POINTER_RULE = '"Read <file> when <situation>: it adds <what>."'


def _skill_budget(repo: Path) -> tuple[dict[str, list[str]], dict[str, str], str | None]:
    """skill-budget.yaml as (pending, over_budget, the malformed-file error); empty when absent."""
    path = repo / SKILL_BUDGET_FILE
    if not path.exists():
        return {}, {}, None
    try:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (yaml.YAMLError, UnicodeDecodeError) as e:
        return {}, {}, f"not valid YAML ({str(e).splitlines()[0]})"
    doc = {} if doc is None else doc
    if not isinstance(doc, dict):
        return {}, {}, "the top level is not a mapping of pending and over_budget"
    extra = sorted(str(k) for k in doc if k not in ("pending", "over_budget"))
    if extra:
        return {}, {}, f"unknown top-level key {extra[0]}"
    pending, over = doc.get("pending") or {}, doc.get("over_budget") or {}
    if not isinstance(pending, dict) or not isinstance(over, dict):
        return {}, {}, "pending and over_budget must be mappings"
    bad = _budget_entry_error(pending, over)
    if bad:
        return {}, {}, bad
    return (
        {str(k): v for k, v in pending.items()},
        {str(k): (v or "").strip() for k, v in over.items()},
        None,
    )


def _budget_entry_error(pending: dict[str, object], over: dict[str, object]) -> str | None:
    """The first malformed entry of skill-budget.yaml, the pending ones before the over_budget ones."""
    for name, checks in pending.items():
        if not isinstance(checks, list) or not checks:
            return f"{name}: pending needs a non-empty list of checks"
        unknown = [c for c in checks if c not in _EXEMPTIONS]
        if unknown:
            return f"{name}: {unknown[0]} is not a check (budget, pointers)"
        if len(set(checks)) != len(checks):
            return f"{name}: a check is named twice"
    for name, reason in over.items():
        if reason is not None and not isinstance(reason, str):
            return f"{name}: the reason for its exception is not text"
    return None


def _prose_size(skill_md: Path) -> tuple[int, int]:
    """(body bytes, bytes of every file under references/): D-1, sized by bytes, never decoded."""
    refs = skill_md.parent / "references"
    ref_bytes = (
        sum(p.stat().st_size for p in refs.rglob("*") if p.is_file()) if refs.is_dir() else 0
    )
    return len(_body(skill_md.read_text(encoding="utf-8")).encode()), ref_bytes


_Block = tuple[str, list[tuple[int, str]]]  # (kind, [(file line, text)])


def _unquoted(line: str) -> str:
    """The line without its blockquote markers."""
    while q := _QUOTE.match(line):
        line = line[q.end() :]
    return line


def _closed(cur: list[tuple[int, str]]) -> list[_Block]:
    """The text block of the lines gathered so far; none when there are none."""
    return [("text", cur)] if cur else []


def _cell_blocks(n: int, line: str) -> list[_Block]:
    """One text block per cell of a table line; none for the separator line."""
    if _TABLE_SEP.match(line):
        return []
    return [("text", [(n, cell)]) for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def _body_blocks(text: str) -> list[_Block]:
    """The body's blocks (D-5) as (kind, [(file line, text)]): a heading, a paragraph, a list item with
    its continuation lines, or a table cell. Fenced code is skipped, blockquote markers stripped."""
    m = _FRONTMATTER.match(text)
    base = text[: m.end()].count("\n") + 1 if m else 1  # file line of the body's first line
    body = text[m.end() :] if m else text
    blocks: list[_Block] = []
    cur: list[tuple[int, str]] = []
    fence = None
    for i, raw in enumerate(body.split("\n")):
        n = base + i
        line = _unquoted(raw)
        if fence:  # closed only by a run of the same character, at least as long
            fence = (
                None
                if re.fullmatch(rf"\s*{re.escape(fence[0])}{{{len(fence)},}}\s*", line)
                else fence
            )
            continue
        f, h, li = _FENCE.match(line), _HEADING.match(line), _LIST_ITEM.match(line)
        if f or h or li or not line.strip() or line.lstrip().startswith("|"):
            blocks += _closed(cur)
            cur = []
        if f:
            fence = f.group(1)
        elif h:
            blocks.append((_HEADING_BLOCK, [(n, h.group(1))]))
        elif line.lstrip().startswith("|"):
            blocks += _cell_blocks(n, line)
        elif li:
            cur = [(n, line[li.end() :])]
        elif line.strip():
            cur.append((n, line))
    return blocks + _closed(cur)


def _sentences(text: str) -> list[str]:
    """Split on `.`, `!`, `?` followed by whitespace or the end, never after `e.g` or `i.e`."""
    out, pos = [], 0
    for m in _SENTENCE_END.finditer(text):
        if not re.search(r"\b(e\.g|i\.e)$", text[: m.start()], re.I):
            out.append(text[pos : m.end()])
            pos = m.end()
    return out + [text[pos:]]


@dataclass(frozen=True)
class _OwnReferences:
    """The files under one skill's references/ folder, as resolved paths and as bare names."""

    skill_dir: Path
    own: frozenset[Path]
    names: frozenset[str]

    def holds(self, target: str) -> bool:
        rel = unquote(target.split("#")[0]).strip()
        return bool(rel) and _URL_MARK not in rel and (self.skill_dir / rel).resolve() in self.own


def _marked_line(n: int, line: str, found: list[tuple[int, str]], refs: _OwnReferences) -> str:
    """The line with each pointer replaced by `_PTR` and noted in `found` as (line, path as written),
    and every other link or code span replaced by `_OTHER`."""

    def ptr(path: str) -> str:
        found.append((n, path))
        return _PTR

    def mention(m: re.Match[str]) -> str:
        if m["link"] is not None:
            raw = m["link"]
            target = raw[1:-1] if raw.startswith("<") else (raw.split() or [""])[0]
            return ptr(target.split("#")[0]) if refs.holds(target) else _OTHER
        if m["code"] is not None:
            c = m["code"].strip()
            return ptr(c) if c in refs.names or refs.holds(c) else _OTHER
        tok = m["bare"]
        core = tok.rstrip(".")
        return ptr(core) + tok[len(core) :] if core in refs.names or refs.holds(core) else tok

    return _MENTION.sub(mention, line)


def _pointer_errors(repo: Path, skill: str) -> list[str]:
    """D-5: every mention of a file in the skill's own references/ sits in a sentence "Read P when
    <situation>: it adds <what>."; no heading closes the body with a list of references."""
    skill_md = _skill_paths(repo)[skill]
    folder = skill_md.parent / "references"
    own = frozenset(p.resolve() for p in folder.rglob("*")) if folder.is_dir() else frozenset()
    refs = _OwnReferences(skill_md.parent, own, frozenset(p.name for p in own if p.is_file()))
    out: list[str] = []
    for kind, lines in _body_blocks(skill_md.read_text(encoding="utf-8")):
        found: list[tuple[int, str]] = []  # (line, path as written), in reading order
        marked = [_marked_line(n, line, found, refs) for n, line in lines]
        if kind == _HEADING_BLOCK:
            heading = lines[0][1]
            out += [f"{skill}: line {n}: pointer to {p} is not {_POINTER_RULE}" for n, p in found]
            if _CLOSING_LIST.search(marked[0]):  # its words, not a path it names
                out.append(
                    f'{skill}: line {lines[0][0]}: heading "{heading}" closes the body with a list '
                    "of references"
                )
            continue
        text = re.sub(r"\s+", " ", re.sub(r"\*+|(?<!\w)_+|_+(?!\w)", "", " ".join(marked))).strip()
        for sentence in _sentences(text):
            k = sentence.count(_PTR)
            here, found = found[:k], found[k:]
            if k and not _POINTER_FORM.match(sentence.strip()):
                out += [
                    f"{skill}: line {n}: pointer to {p} is not {_POINTER_RULE}" for n, p in here
                ]
    return out


def prose_budget(repo: Path) -> list[str]:
    """D-3/D-4: body plus references within PROSE_BUDGET unless exempt in skill-budget.yaml; this
    check owns every error about that file, so a stale or unknown entry cannot stay."""
    pending, over, bad = _skill_budget(repo)
    if bad:
        return [f"{SKILL_BUDGET_FILE}: {bad}"]
    paths = _skill_paths(repo)
    out = [
        f"{SKILL_BUDGET_FILE}: {n} is not a skill" for n in sorted({*pending, *over} - set(paths))
    ]
    out += [
        f"{SKILL_BUDGET_FILE}: {n} is exempt from the budget twice (pending and over_budget)"
        for n in sorted(set(pending) & set(over))
        if _BUDGET_CHECK in pending[n]
    ]
    for name, md in paths.items():
        body, refs = _prose_size(md)
        total, exempt = body + refs, pending.get(name, [])
        if name in over:
            if not over[name]:
                out.append(f"{SKILL_BUDGET_FILE}: {name} has no reason for its exception")
            elif total <= PROSE_BUDGET:
                out.append(
                    f"{SKILL_BUDGET_FILE}: {name} is within budget ({total} bytes); remove its exception"
                )
        stale = [
            c
            for c in _EXEMPTIONS
            if c in exempt
            and (total <= PROSE_BUDGET if c == _BUDGET_CHECK else not _pointer_errors(repo, name))
        ]
        if stale:
            out.append(
                f"{SKILL_BUDGET_FILE}: {name} passes {', '.join(stale)}; remove it from pending"
            )
        if total > PROSE_BUDGET and _BUDGET_CHECK not in exempt and name not in over:
            out.append(
                f"{name}: prose is {total} bytes (body {body}, references {refs}); budget {PROSE_BUDGET}"
            )
    return out


def reference_pointers(repo: Path) -> list[str]:
    """D-5 on every skill not pending for `pointers`; silent while skill-budget.yaml is malformed
    (prose_budget reports that once)."""
    pending, _, bad = _skill_budget(repo)
    if bad:
        return []
    return [
        e
        for name in _skill_dirs(repo)
        if _POINTERS_CHECK not in pending.get(name, [])
        for e in _pointer_errors(repo, name)
    ]


def orphan_agent_references(repo: Path) -> list[str]:
    """For any agent whose file no longer exists, ensure no non-frozen text
    file still references it. Incremental-safe: silent while the file exists."""
    agents_dir = repo / "agents"
    out: list[str] = []
    for agent in sorted(ALL_AGENT_NAMES):
        if (agents_dir / f"{agent}.md").exists():
            continue
        for f in _iter_text_files(repo):
            # frozen docs predate the change; EPIC + the migration note name agents on purpose;
            # active openspec/changes/ trees legitimately name retired/added agents in their
            # proposal.md and preserved seeds (archived changes are already skipped upstream
            # at _iter_text_files via _ARCHIVE_PREFIX).
            if (
                _is_frozen(repo, f)
                or f.name.startswith("EPIC-setup")
                or str(f.relative_to(repo)) == f"{_PAGES_DIR}/environment/setup.adoc"
                or str(f.relative_to(repo)).startswith("openspec/changes/")
            ):
                continue
            if re.search(rf"\b{re.escape(agent)}\b", f.read_text(encoding="utf-8")):
                out.append(f"{f.relative_to(repo)} references dropped agent '{agent}'")
    return out


def orphan_path_mentions(repo: Path, banned: list[str]) -> list[str]:
    """Any non-frozen text file mentioning a moved/removed basename."""
    out: list[str] = []
    for f in _iter_text_files(repo):
        if _is_frozen(repo, f) or f.parts[-1].startswith("EPIC-setup"):
            continue
        text = f.read_text(encoding="utf-8")
        for name in banned:
            if name in text:
                out.append(f"{f.relative_to(repo)} mentions removed '{name}'")
    return out


# Top-level repo dirs a spec may link into; bounds the auto-fixer so it never
# rewrites an incidental same-named sibling file.
_LINKABLE_TOPDIRS = {"skills", "docs", "openspec", "agents", "tools", "tests", "architecture"}
_ARCHIVE_PLACEHOLDER = "TBD - created by archiving"  # the Purpose `openspec archive` writes


def groomed_spec_purpose(repo: Path) -> list[str]:
    """Archived specs must have their Purpose groomed, not left as the archive
    placeholder. The `openspec archive` step writes a `TBD - created by archiving`
    Purpose that `validate --strict` does not catch; this does."""
    specs = repo / "openspec" / "specs"
    if not specs.exists():
        return []
    return [
        f"{s.relative_to(repo)}: Purpose still holds the archive placeholder"
        for s in sorted(specs.glob("**/spec.md"))
        if _ARCHIVE_PLACEHOLDER in s.read_text(encoding="utf-8")
    ]


_REL_LINK = re.compile(r"\]\(((?:\.\./)+)([^)#]+?)(#[^)]*)?\)")


def normalize_spec_links(repo: Path) -> list[str]:
    """Auto-fix: rewrite `(../)+<topdir>/...` links under openspec/specs/ to the
    correct depth for the file's location. `openspec archive` copies a delta's
    relative links verbatim, so a delta two levels deeper than its merged home
    leaves over-deep links; this recomputes them. Returns the fixes applied and
    writes them in place."""
    specs = repo / "openspec" / "specs"
    if not specs.exists():
        return []
    fixes: list[str] = []

    def repl(spec: Path, m: re.Match[str]) -> str:
        up, rest, anchor = m.group(1), m.group(2), m.group(3) or ""
        if rest.split("/")[0] not in _LINKABLE_TOPDIRS:
            return m.group(0)
        target = repo / rest
        if not target.exists():
            return m.group(0)
        correct = os.path.relpath(target, spec.parent)
        if correct != up + rest:
            fixes.append(f"{spec.relative_to(repo)}: {up}{rest} -> {correct}")
        return f"]({correct}{anchor})"

    for spec in sorted(specs.glob("**/spec.md")):
        text = spec.read_text(encoding="utf-8")
        new = _REL_LINK.sub(partial(repl, spec), text)
        if new != text:
            spec.write_text(new, encoding="utf-8")
    return fixes


def readme_inventory_gaps(repo: Path) -> list[str]:
    readme = _read(repo, README)
    out: list[str] = []
    for name in _skill_dirs(repo):
        if not re.search(rf"(^|[^\w-]){re.escape(name)}([^\w-]|$)", readme):
            out.append(f"README does not list skill '{name}'")
    return out


def duplicate_fact_candidates(repo: Path) -> list[str]:
    """Non-failing ASSIST for G-DUP: flags files that *authoritatively* state a
    canonical fact (vs. pointing by name) for human review."""
    signatures = {
        "layer rules": r"models/.*adapters/.*services/.*entrypoints",
        "red-green-refactor": r"red.?green.?refactor",
        "branch naming pattern": r"feature/.{0,120}release/.{0,120}hotfix/",
        "80% coverage": r"\b80%\s+(test\s+)?coverage",
    }
    out: list[str] = []
    for f in _iter_text_files(repo):
        if f.parts[-1].startswith("EPIC-setup"):
            continue
        text = f.read_text(encoding="utf-8")
        for label, pat in signatures.items():
            if re.search(pat, text, re.IGNORECASE | re.DOTALL):
                out.append(f"[{label}] {f.relative_to(repo)}")
    return out


def ownership_claim_report(repo: Path) -> list[str]:
    """Non-blocking single-owner tripwire (Q5.2=B). Flags when a NON-owner skill's
    SKILL.md contains a defining claim pattern for a capability owned elsewhere
    (RISK-4, no double-spec). Owners marked ``external:<name>`` are not local, so
    any local skill claiming them is flagged. Advisory only — never fails CI."""
    fixtures = repo / "tests" / "ownership.yaml"
    if not fixtures.exists():
        return []
    try:
        data = yaml.safe_load(fixtures.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        return [f"ownership.yaml failed to parse: {exc}"]
    caps = data.get("capabilities", []) if isinstance(data, dict) else []
    paths = _skill_paths(repo)
    out: list[str] = []
    for cap in caps:
        owner = (cap or {}).get("owner", "")
        tag = cap.get("tag", "?")
        owner_local = owner if owner in paths else None
        patterns = cap.get("claim_patterns", [])
        for name, path in paths.items():
            if name == owner_local:
                continue
            for line in path.read_text(encoding="utf-8").splitlines():
                # A line that explicitly DELEGATES (points to the owner) is not a
                # re-specification — skip it so the tripwire flags only genuine claims.
                if _DELEGATES.search(line):
                    continue
                if any(re.search(pat, line, re.IGNORECASE) for pat in patterns):
                    out.append(
                        f"[{tag}] skill '{name}' may re-specify a capability owned by '{owner}'"
                    )
                    break
    return out


# ------------------------------------------- single-source-of-authority checks (DEC-12)
_BOUNDARY_HEADING = re.compile(r"^##\s+.*\bboundary\b", re.IGNORECASE | re.MULTILINE)
_RELATED_PARA = re.compile(r"\*\*Related:?\*\*(.*?)(?:\n\n|\Z)", re.IGNORECASE | re.DOTALL)


def boundary_section_present(repo: Path) -> list[str]:
    """Every SKILL.md MUST declare a Boundary section so its Owns/Delegates/Related graph is
    explicit (the single-source-of-authority graph is only auditable if every skill states it)."""
    return [
        f"{name}: SKILL.md has no '## Boundary ...' section"
        for name in _skill_dirs(repo)
        if not _BOUNDARY_HEADING.search(_skill_md(repo, name))
    ]


def _agent_skill_lists(repo: Path) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    agents_dir = repo / "agents"
    if not agents_dir.exists():
        return out
    for p in sorted(agents_dir.glob("*.md")):
        fm = _frontmatter(p.read_text(encoding="utf-8")) or {}
        skills = fm.get("skills")
        if isinstance(skills, list):
            out[p.stem] = [str(s) for s in skills]
    return out


def agent_skill_alignment(repo: Path) -> list[str]:
    """Every skill named in an agents/*.md `skills:` list must exist locally, be plugin-namespaced
    (contains ':'), or be a known external skill — catches dropped/renamed/typo'd skill references."""
    local = set(_skill_dirs(repo))
    out: list[str] = []
    for agent, skills in _agent_skill_lists(repo).items():
        for s in skills:
            if _NAMESPACE_MARK in s or s in EXTERNAL_SKILLS or s in local:
                continue
            out.append(f"agent '{agent}' lists unknown skill '{s}'")
    return out


def _related_map(repo: Path) -> dict[str, set[str]]:
    paths = _skill_paths(repo)
    names = set(paths)
    related: dict[str, set[str]] = {}
    for name, path in paths.items():
        m = _RELATED_PARA.search(path.read_text(encoding="utf-8"))
        cited = {t for t in re.findall(r"`([a-z0-9-]+)`", m.group(1))} if m else set()
        related[name] = {t for t in cited if t in names and t != name}
    return related


def reciprocal_related_report(repo: Path) -> list[str]:
    """ADVISORY (DEC-12, refined): peer `**Related:**` links should be mutual. Surfaced for triage —
    NOT blocking, because cross-cluster relatedness is a judgment call and a core reference is cited
    by more skills than it lists back. Fix the genuine asymmetries; ignore the deliberate ones."""
    related = _related_map(repo)
    return [
        f"'{a}' lists '{b}' as Related, but '{b}' does not reciprocate"
        for a, cites in related.items()
        for b in sorted(cites)
        if a not in related.get(b, set())
    ]


# ------------------------------------------- foundation invariants (DEC-12/13)
VERSION_FILE = "VERSION"
HOOKS_INVENTORY = "hooks.yaml"
_VALID_MECHANISM = {"git", "ci", "agent", "mod"}
_VALID_PHASE = {"quality", "phase-gate"}
# The ONLY skill bodies allowed to carry a CLI-specific (/opsx:, /openspec-* or .claude/) reference.
# Source: the `distribution` spec, requirement "Skill bodies are CLI-agnostic" — any other body fails the guard.
_BODY_AGNOSTIC_ALLOWLIST = {"epic-planning", "spec-stewardship", "guardrails", "project-setup"}
# The guards around /openspec-* keep paths (skills/openspec-x/, openspec-runbook.md) out.
_CLI_ISM = re.compile(r"/opsx:|\.claude/|(?<![\w./-])/openspec-[a-z-]+(?![\w/-]|\.\w)")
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


def bundle_gates(repo: Path) -> list[str]:
    """Delegate to tools.bundle_gen: bundles.yaml validates, the renderings
    (marketplace.json, bundles/ links) match it, and versions agree."""
    return bundle_gen.gate_errors(repo)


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


ROLE_INVENTORY = "skills/guardrails/assets/role-inventory.json"
_INV_TOP = ("bundles", "modes", "command_families", "every_subagent", "roles", "activities")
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


def _role_errors(rid: str, row: object, families: object) -> list[str]:
    if not isinstance(row, dict):
        return [f"{ROLE_INVENTORY}: role '{rid}' must be an object"]
    p = f"{ROLE_INVENTORY}: role '{rid}'"
    out = [
        f"{p} has unknown key '{k}'"
        for k in row
        if k not in _INV_ROLE_REQUIRED + _INV_ROLE_OPTIONAL
    ]
    out += [f"{p} lacks required key `{k}`" for k in _INV_ROLE_REQUIRED if k not in row]
    if (
        _MODEL_KEY in row
        and row["model"] is not None
        and row["model"] not in bundle_gen.MODEL_ALIASES
    ):
        out.append(
            f"{p} takes '{row['model']}', which is not a model alias ({', '.join(bundle_gen.MODEL_ALIASES)})"
        )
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
        out += _role_errors(rid, row, families)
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
    """The `bundles` key of the inventory names the bundles of bundles.yaml, no more and no fewer."""
    p = ROLE_INVENTORY
    names = [b["name"] for b in _bundle_list(repo) or []]
    listed = doc.get(_BUNDLES_KEY)
    if isinstance(listed, Iterable) and names and sorted(map(str, listed)) != sorted(names):
        extra = sorted(set(map(str, listed)) - set(names))
        absent = sorted(set(names) - set(map(str, listed)))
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


def _appetite_of(proposal: str, budgets: dict[str, object]) -> str | None:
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


# ---------------------------------------------------- opencode is retired (P3, design D-3)
_OPENCODE_RE = re.compile(r"opencode|dual[- ]cli|both CLIs", re.IGNORECASE)
_OPENCODE_NOTE = re.compile(
    r"opencode-retired\.(?:adoc|md)"
)  # the pointers to the note; removed before matching
_OPENCODE_NOTE_PAGE = f"{_PAGES_DIR}/environment/opencode-retired.adoc"
_OPENCODE_MESSAGE = f"opencode is retired ({_OPENCODE_NOTE_PAGE})"
_OPENCODE_ALLOWED = (
    "openspec/",
    "CHANGELOG.md",
    _OPENCODE_NOTE_PAGE,
    "docs/rules/",
    roadmap_derive.HTML_PAGE,  # generated: its archive log links the archived folders by name
    "tools/repo_lint/lint.py",
    "tests/test_repo_lint_negative.py",
    "architecture/modules/architecture/pages/decisions/",  # decision records quote history word for word (DEC-16)
    # captured history: the replay of the repository at commit f6274ee9, text kept as it was
    "tests/scenarios/meaningfy-building/epic-portfolio-review/review-f6274ee9/input/history.json",
)


def opencode_retired(repo: Path) -> list[str]:
    """P3: no tracked path or line outside the closed allow-list names opencode (or says "dual-cli"
    or "both CLIs"). Symlinks, directories and paths deleted on disk are not read; binaries are
    skipped. A path match reports line 0."""
    listed = subprocess.run(["git", "ls-files", "-z"], cwd=repo, capture_output=True, text=True)
    out: list[str] = []
    for rel in filter(None, listed.stdout.split("\0")):
        if rel.startswith(_OPENCODE_ALLOWED):
            continue
        if _OPENCODE_RE.search(_OPENCODE_NOTE.sub("", rel)):
            out.append(f"{rel}:0: {_OPENCODE_MESSAGE}")
        p = repo / rel
        if p.is_symlink() or not p.is_file():
            continue
        try:
            lines = p.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        out += [
            f"{rel}:{n}: {_OPENCODE_MESSAGE}"
            for n, line in enumerate(lines, 1)
            if _OPENCODE_RE.search(_OPENCODE_NOTE.sub("", line))
        ]
    return out


# ---------------------------------------- removed `/opsx:` commands (architecture-as-docs D-4)
_OPSX_RE = re.compile(r"/opsx:[\w-]*")
_OPSX_PATHS = ("skills", "agents", "docs", "mods", "README.md", "hooks.yaml", "dependencies.yaml")
_OPSX_EXEMPT = (
    "mods/navigator/hook.ts",
    "skills/session-retrospective/scripts/*",  # match old transcripts
    "mods/*/fixtures/*",
    "mods/*.test.ts",
)
_OPSX_GUIDE = f"{_PAGES_DIR}/development/upgrading-to-5.adoc"
# that guide's section, up to the next heading of its level or higher: it states the command map
_OPSX_MAP = re.compile(
    r"^(==+) Move to OpenSpec 2\.4\.2$.*?(?=^(?!\1=)==+ |\Z)", re.MULTILINE | re.DOTALL
)


def no_opsx_commands(repo: Path) -> CheckResult:
    """OpenSpec 2.0.0 removed the `/opsx:` commands: nothing the catalogue ships names one."""
    findings: list[Finding] = []
    for top in _OPSX_PATHS:
        root = repo / top
        for path in [root] if root.is_file() else sorted(root.rglob("*")):
            rel = path.relative_to(repo).as_posix()
            skipped = _DOCS_SKIP_DIRS if top == _DOCS_DIR else {_PYCACHE, *_INSTALLED_FOLDERS}
            if (
                not path.is_file()
                or skipped & set(path.relative_to(repo).parts)
                or any(fnmatch.fnmatch(rel, g) for g in _OPSX_EXEMPT)
            ):
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            if rel == _OPSX_GUIDE:  # blank the section, keep the line numbers
                text = _OPSX_MAP.sub(lambda m: "\n" * m[0].count("\n"), text)
            findings += [
                Finding(
                    rel,
                    n,
                    f"`{command}` was removed by OpenSpec 2.0.0",
                    "name the `/openspec-…` skill instead (design D-4)",
                )
                for n, line in enumerate(text.splitlines(), 1)
                for command in _OPSX_RE.findall(line)
            ]
    return CheckResult(findings)


# ------------------------------------- one source per record (architecture-as-docs INV-4, DEC-1)
_RECORD_TABLES = tuple(
    f"architecture/modules/architecture/examples/{n}.csv"
    for n in ("use-cases", "decisions", "drivers")
)
_GENERATED_PAGE = re.compile(
    r"^(?://\s*)?GENERATED:? by ", re.MULTILINE
)  # not a `GENERATED:<block>` part
# What may stand before the first word of a heading or a cell: emphasis, anchors, a link's opening.
_LEADING_MARKUP = re.compile(r"^(?:[\s`*_+]|\[\[[^\]]*\]\]|(?:xref|link):[^\[\s]*\[|\[(?!\[))*")


def _record_ids(repo: Path) -> set[str]:
    ids: set[str] = set()
    for table in _RECORD_TABLES:
        if (repo / table).exists():
            with (repo / table).open(encoding="utf-8", newline="") as handle:
                ids |= {row["id"] for row in csv.DictReader(handle) if row.get("id")}
    return ids


def _cells(line: str) -> list[str]:
    return re.split(r"(?<!\\)\|", line)[1:]


_COLS_COMMA = ","
_CELL_MARK = "|"


def _column_count(cols: str) -> int:
    """The columns a `cols` attribute declares: a bare number, else one per item, times its `<n>*`."""
    if cols.strip().isdigit():
        return int(cols)
    items = re.split(_COLS_COMMA if _COLS_COMMA in cols else ";", cols)
    return sum(int(m[1]) if (m := re.match(r"\s*(\d+)\*", item)) else 1 for item in items)


def _adoc_entries(text: str) -> Iterator[tuple[int, str]]:
    """(line number, text) of each heading and each table row's first cell. A cell's row follows from
    the column count: the `cols` attribute, else the cells of the table's first line."""
    columns, in_table, index, declared = 0, False, 0, 0
    for number, line in enumerate(_adoc_prose(text).splitlines(), 1):
        cols = re.match(r"\[.*\bcols=\"([^\"]*)\"", line)
        if cols:
            declared = _column_count(cols[1])
        elif line.startswith("|==="):
            in_table, index, columns = not in_table, 0, declared if not in_table else 0
            declared = 0
        elif in_table and _CELL_MARK in line:
            cells = _cells(line)
            columns = columns or len(cells)
            for position, cell in enumerate(cells, index):
                if position % columns == 0:
                    yield number, cell
            index += len(cells)
        elif not in_table and (heading := re.match(r"^=+[ \t]+(.*)", line)):
            yield number, heading[1]


def _markdown_entries(text: str) -> Iterator[tuple[int, str]]:
    """(line number, text) of each heading and each table row's first cell, outside fenced code."""
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        opened = _FENCE.match(line)
        if fence:
            if opened and opened[1].startswith(fence):
                fence = None
        elif opened:
            fence = opened[1]
        elif heading := _HEADING.match(line):
            yield number, heading[1]
        elif line.startswith("|"):
            yield number, _cells(line)[0]


def record_single_source(repo: Path) -> CheckResult:
    """INV-4: a use case, decision or driver is defined in its table's file only. No hand-written page
    under docs/ starts a heading or a table row with its id; citing it elsewhere is allowed."""
    ids = _record_ids(repo)
    if not ids:
        return CheckResult()
    defines = re.compile(rf"({'|'.join(map(re.escape, sorted(ids)))})(?![\w-])")
    findings: list[Finding] = []
    for page in sorted(_iter_text_files(repo)):
        rel = page.relative_to(repo)
        if rel.parts[0] != _DOCS_DIR or page.suffix == _TEMPLATE_SUFFIX:
            continue
        text = page.read_text(encoding="utf-8")
        if _GENERATED_PAGE.search(text):
            continue
        entries = _adoc_entries(text) if page.suffix == _ADOC_SUFFIX else _markdown_entries(text)
        for number, entry in entries:
            if found := defines.match(_LEADING_MARKUP.sub("", entry)):
                findings.append(
                    Finding(
                        rel.as_posix(),
                        number,
                        f"defines the record id '{found[1]}'",
                        "cite the id in prose, or generate the view from the record",
                    )
                )
    return CheckResult(findings)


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
    (orchestrate-external-skills D-11). Silent without the skill, or with an invalid bundles.yaml."""
    root = repo / SKILLS_DIR / _ORCH_SKILL
    listed = _bundle_list(repo)
    if not root.is_dir() or listed is None:
        return []
    bundles = {b["name"] for b in listed}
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
                if x not in skills and not (repo / "agents" / f"{x}.md").is_file()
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


ALL_CHECKS = (
    missing_skill_dirs,
    wip_isolation,
    frontmatter_present_errors,
    frontmatter_errors,
    frontmatter_strict_yaml,
    frontmatter_keys,
    description_too_long,
    description_angle_brackets,
    procedure_preload,
    name_mismatch,
    expected_bundle_membership,
    agent_bundle_membership,
    broken_links,
    skill_too_long,
    orphan_agent_references,
    boundary_section_present,
    agent_skill_alignment,
    agent_conformance,
    agent_persona,
    workflow_lead,
    workflow_criteria,
    groomed_spec_purpose,
    agents_canonical_invariant,
    hooks_inventory_shape,
    mod_bindings_match,
    body_agnosticism,
    bundle_gates,
    facets_declared,
    bundle_requirements,
    doc_register_complete,
    use_case_catalogue,
    cross_skill_paths,
    use_case_coverage,
    use_case_changes_registered,
    dependencies_register,
    top_level_folders,
    quality_files,
    prose_budget,
    reference_pointers,
    activity_tools_table,
    binding_size,
    role_inventory,
    opencode_retired,
    orchestration_coverage,
)

# The method checks (skill-crafting-method DEC-6, H-6): they hold in any catalogue repo with a
# `skills/` directory. The rest of ALL_CHECKS guards skillery's own tree and distribution.
METHOD_CHECKS = (
    frontmatter_present_errors,
    frontmatter_errors,
    frontmatter_strict_yaml,
    name_mismatch,
    skill_too_long,
    boundary_section_present,
    frontmatter_keys,
    description_too_long,
    description_angle_brackets,
    body_agnosticism,
    prose_budget,
    reference_pointers,
)


# Legacy advisory reports (label, function): run by `contract.run`, printed as non-blocking notes.
ADVISORY_CHECKS = (
    ("ownership-tripwire (Q5.2=B)", ownership_claim_report),
    ("reciprocal-Related (DEC-12 advisory)", reciprocal_related_report),
    ("lean body target", skill_size_report),
)


# -------------------------------------------------------------- entrypoint
_FIX_FLAG, _JSON_FLAG = "--fix", "--json"


def main(argv: list[str] | None = None) -> int:
    args = list(argv or [])
    fix = _FIX_FLAG in args
    args = [a for a in args if a != _FIX_FLAG]
    json_path = None
    if _JSON_FLAG in args:
        i = args.index(_JSON_FLAG)
        if i + 1 >= len(args):
            print("--json needs a path", file=sys.stderr)
            return 1
        json_path = Path(args[i + 1])
        del args[i : i + 2]
    repo = Path(args[0]) if args else Path(__file__).resolve().parents[2]
    if fix:
        for f in normalize_spec_links(repo):
            print(f"fixed spec link: {f}")
    try:
        report = contract.run(repo, legacy=ALL_CHECKS, advisory=ADVISORY_CHECKS)
    except contract.RegistryError as exc:
        print(exc)
        return 1
    candidates = duplicate_fact_candidates(repo) if report.exit_code else []
    sys.stdout.write(contract.render_text(report, candidates))
    if json_path is not None:
        try:
            contract.write_json(report, json_path)
        except OSError as exc:
            print(f"cannot write {json_path}: {exc.strerror or exc}", file=sys.stderr)
            return 1
    return report.exit_code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
