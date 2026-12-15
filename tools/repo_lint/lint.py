"""Repository self-consistency guardrail.

The repo embodies its own cosmic-python thesis: a thin read layer (bundles.yaml
via tools.bundle_gen + skill files) feeds pure check functions; ``main`` is the
entrypoint. Each public ``*_errors``/``*_gaps``/``*_mismatch`` function returns
a list of human-readable problems ([] == clean) so checks compose and test
trivially.
"""
from __future__ import annotations

import fnmatch
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

import yaml

from tools.bundle_gen import gen as bundle_gen
from tools import skill_inventory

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
# How a skill is started (agent-runtime D-2): `metadata.invocation`. The values live here, not in
# facets.yaml, whose facets bind agents too.
INVOCATIONS = ("entry", "reference", "procedure")
HIDE_KEY = "disable-model-invocation"
# Listing caps (agent-runtime D-1, DEC-7). Measured 2026-12-13: the session's skill listing holds
# 30,000 characters on Opus and Sonnet 5.5; other plugins use 10,652 of them, leaving 19,348 for ours.
# Each listed line is `- <bundle>:<name>: <description>`.
ENTRY_DESCRIPTION_CAP = 320
REFERENCE_DESCRIPTION_CAP = 200
LISTING_CAP = 19000
_DESCRIPTION_CAPS = {"entry": ENTRY_DESCRIPTION_CAP, "reference": REFERENCE_DESCRIPTION_CAP}
# The lean standard (docs/development/creating-skills.md#the-lean-standard): body plus references at
# most 24 KB (failing), body target 6 KB (advisory).
PROSE_BUDGET = 24576
LEAN_BODY_TARGET = 6144
SKILL_BUDGET_FILE = "skill-budget.yaml"

# gherkin-writer: a DEC-7 backlog candidate (docs/development/agent-template.md), not a retired name
ALL_AGENT_NAMES = {"implementer", "code-reviewer", "epic-planner", "system-architect",
                   "conceptual-modeller", "proposal-writer", "sales-agent", "team-lead",
                   "release-manager", "technical-writer", "lawyer"}
# Non-namespaced skills that legitimately live in OTHER plugins (so an agent may load them
# without a local skills/<name>/ dir). Namespaced skills (e.g. `superpowers:tdd`) are external by form.
EXTERNAL_SKILLS = {"stream-coding"}
# Files/dirs whose content must never be edited (frozen) — excluded from prose checks.
# `docs/practice/ai-coding/` was the only entry and is no longer frozen as of the
# `define-meaningfy-lifecycle` change: its premise ("content must never be edited") became
# false the moment that change rewrote `build-lifecycle.md` in place. Left empty (not deleted)
# so the mechanism stays available for a future freeze without speculative re-engineering.
FROZEN_GLOBS = ()

_FRONTMATTER = re.compile(r"^---\n(.*?)\n---", re.DOTALL)
# A link target may hold one level of balanced parentheses (filenames like
# "Handbook (2026).pdf"); targets are percent-decoded before the existence check.
_MD_LINK = re.compile(r"\[[^\]]*\]\(((?:[^()]|\([^()]*\))+)\)")
# A line that points to the owner rather than restating it — used by the ownership
# tripwire to skip legitimate delegation/pointers (not re-specifications).
_DELEGATES = re.compile(r"→\s*follow|\bfollow\b|\bsee\b|\bowned by\b|\bdelegate|\bdefer|\bvia\b|\bper\b\s+`?\w", re.IGNORECASE)
# `.claude/` is agent/tool working-state — planning docs (EPIC/PLAN/RESEARCH) and
# tool-installed skills (e.g. GitNexus's own) — not the published catalogue, so prose
# checks skip it. (`.claude-plugin/` is a distinct part and is NOT skipped.)
# `bundles/` holds symlinks into skills/ and agents/ (rendered from bundles.yaml); walking it
# would report every skill twice. Prose/link checks skip it.
_SKIP_DIRS = {".git", ".venv", "node_modules", ".idea", "__pycache__", ".claude", "bundles", ".worktrees"}


# ---------------------------------------------------------------- read layer
def _read(repo: Path, rel: str) -> str:
    return (repo / rel).read_text(encoding="utf-8")


def _bundle_list(repo: Path) -> list[dict] | None:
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
        if (p / "SKILL.md").exists():               # flat: skills/<name>/
            out[p.name] = p / "SKILL.md"
            continue
        for q in sorted(p.iterdir()):                # nested: skills/<phase>/<name>/
            if q.is_dir() and (q / "SKILL.md").exists():
                out[q.name] = q / "SKILL.md"
    return out


def _skill_dirs(repo: Path) -> list[str]:
    return sorted(_skill_paths(repo))


def _skill_md(repo: Path, name: str) -> str:
    return _skill_paths(repo)[name].read_text(encoding="utf-8")


def _frontmatter(text: str) -> dict | None:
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
    out: dict = {}
    for line in block.splitlines():
        mm = re.match(r"^([A-Za-z][\w-]*):\s?(.*)$", line)
        if mm:
            out.setdefault(mm.group(1), mm.group(2).strip())
    return out


# Archived OpenSpec changes are a frozen historical record (e.g. the migrated
# `.claude/` planning docs) — preserved as-is, not held to live-link standards.
_ARCHIVE_PREFIX = "openspec/changes/archive/"


def _iter_text_files(repo: Path):
    for path in repo.rglob("*"):
        if path.suffix not in (".md", ".template"):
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
    return [f"bundles.yaml lists '{s}' but skills/{s}/SKILL.md is missing"
            for s in _marketplace_skills(repo) if s not in dirs]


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
        out += [f"skills/{s} is released but delegates to WIP skill '{d}' (in no bundle); "
                f"release '{d}' or drop the hand-off" for d in deps if d in wip]
    for a in sorted({a for b in bundles for a in b["agents"]}):
        fm = _frontmatter(_read(repo, f"agents/{a}.md")) if (repo / "agents" / f"{a}.md").exists() else None
        skills = (fm or {}).get("skills") or []
        out += [f"agents/{a} is released but loads WIP skill '{s}' (in no bundle); release '{s}' or drop it"
                for s in skills if isinstance(s, str) and s in wip]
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
                out.append(f"{name}: frontmatter key '{key}' is not in the Agent Skills specification "
                           f"({', '.join(SPEC_SKILL_KEYS)}) nor Claude-only ({', '.join(CLAUDE_ONLY_SKILL_KEYS)})")
        meta = fm.get("metadata")
        if meta is not None and not (isinstance(meta, dict) and all(isinstance(v, str) for v in meta.values())):
            out.append(f"{name}: 'metadata' must map keys to string values")
    return out


def description_too_long(repo: Path, limit: int = MAX_DESCRIPTION_CHARS) -> list[str]:
    out: list[str] = []
    for name in _skill_dirs(repo):
        desc = str((_frontmatter(_skill_md(repo, name)) or {}).get("description", ""))
        if len(desc) > limit:
            out.append(f"{name}: description is {len(desc)} characters (> {limit})")
    return out


def description_angle_brackets(repo: Path) -> list[str]:
    """Claude Desktop rejects a skill description that contains `<` or `>` (it reads them as XML tags)."""
    out: list[str] = []
    for name in _skill_dirs(repo):
        desc = str((_frontmatter(_skill_md(repo, name)) or {}).get("description", ""))
        if "<" in desc or ">" in desc:
            out.append(f"{name}: description contains '<' or '>'; Claude Desktop drops it as an XML tag")
    return out


def _invocation(fm: dict) -> object:
    meta = fm.get("metadata")
    return meta.get("invocation") if isinstance(meta, dict) else None


def _procedures(repo: Path) -> set[str]:
    return {n for n in _skill_dirs(repo)
            if _invocation(_frontmatter(_skill_md(repo, n)) or {}) == "procedure"}


def skill_invocation(repo: Path) -> list[str]:
    """Every skill declares `metadata.invocation`, and `procedure` holds to
    `disable-model-invocation: true` both ways (agent-runtime D-2)."""
    out: list[str] = []
    for name in _skill_dirs(repo):
        fm = _frontmatter(_skill_md(repo, name)) or {}
        inv = _invocation(fm)
        if inv not in INVOCATIONS:
            out.append(f"{name}: metadata.invocation is {inv!r}; it must be one of {', '.join(INVOCATIONS)}")
            continue
        hidden = fm.get(HIDE_KEY) is True
        if inv == "procedure" and not hidden:
            out.append(f"{name}: invocation is procedure but '{HIDE_KEY}: true' is missing")
        elif inv != "procedure" and hidden:
            out.append(f"{name}: invocation is {inv} but has '{HIDE_KEY}: true'; only a procedure is hidden")
    return out


def procedure_preload(repo: Path) -> list[str]:
    """No agent preloads a `procedure` under `skills:`: it is never listed, only typed."""
    procedures = _procedures(repo)
    return [f"agent '{agent}' preloads procedure '{s}' under skills:"
            for agent, skills in _agent_skill_lists(repo).items() for s in skills if s.split(":", 1)[-1] in procedures]


def description_caps(repo: Path) -> list[str]:
    """Listing caps (D-1): per-description by invocation, and the sum of the listed lines."""
    out: list[str] = []
    bundle_of = {s: b["name"] for b in _bundle_list(repo) or [] for s in b["skills"]}
    total = 0
    for name in _skill_dirs(repo):
        fm = _frontmatter(_skill_md(repo, name)) or {}
        cap = _DESCRIPTION_CAPS.get(_invocation(fm))
        if cap is None:
            continue
        desc = str(fm.get("description", ""))
        if len(desc) > cap:
            out.append(f"{name}: {_invocation(fm)} description is {len(desc)} characters (cap {cap})")
        if name in bundle_of:
            total += len(f"- {bundle_of[name]}:{name}: {desc}")
    if total > LISTING_CAP:
        out.append(f"listed descriptions total {total} characters (limit {LISTING_CAP})")
    return out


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
_REGISTER_FILE = "docs/development/README.md"
_REGISTER_SECTION = "## 8. Where things live"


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


USE_CASES_DIR = "use-cases"
USE_CASE_FIELDS = ("id", "title", "primary_actor", "trigger", "success_guarantee", "area",
                   "served_by", "status")
USE_CASE_STATUSES = ("covered", "partial", "missing")
# The body sections, in order (docs/development/use-case-template.md).
USE_CASE_SECTIONS = ("Brief Description", "Stakeholders and Interests", "Preconditions",
                     "Minimal Guarantees", "Main Success Scenario", "Extensions", "Out of Scope",
                     "Artefacts", "Evidence", "Feedback Loop", "Slices", "Open Points")
# Lifted into frontmatter (D-14), so they never appear as body sections.
_UC_LIFTED = ("Trigger", "Success Guarantee", "Primary Actor")


def use_case_catalogue(repo: Path) -> list[str]:
    """Every `use-cases/*.md` holds a White use case whose frontmatter passes D-14's "Checked"
    column (restructure-and-evaluate-catalogue). Silent where the repo has no use-cases/."""
    root = repo / USE_CASES_DIR
    if not root.exists():
        return []
    vocab = (yaml.safe_load((repo / FACETS_FILE).read_text(encoding="utf-8")) or {}).get(
        "facets", {}) if (repo / FACETS_FILE).exists() else {}
    areas = vocab.get("area", {})
    skills = set(_skill_paths(repo))
    agents = {p.stem for p in (repo / "agents").glob("*.md")} if (repo / "agents").exists() else set()
    seen: dict[str, str] = {}
    out: list[str] = []
    for p in sorted(root.glob("*.md")):
        rel = f"{USE_CASES_DIR}/{p.name}"
        text = p.read_text(encoding="utf-8")
        fm = _frontmatter(text)
        if not isinstance(fm, dict):
            out.append(f"{rel}: no YAML frontmatter")
            continue
        out += [f"{rel}: missing '{k}'" for k in USE_CASE_FIELDS if not fm.get(k) and k != "served_by"]
        if "served_by" not in fm:
            out.append(f"{rel}: missing 'served_by'")
        uid = str(fm.get("id", ""))
        if uid and not p.stem.startswith(f"{uid}-"):
            out.append(f"{rel}: id '{uid}' does not match the file name")
        if uid in seen:
            out.append(f"{rel}: duplicate id '{uid}' (also {seen[uid]})")
        seen.setdefault(uid, rel)
        if fm.get("area") and fm["area"] not in areas:
            out.append(f"{rel}: area '{fm['area']}' is not in {FACETS_FILE}")
        if fm.get("status") and fm["status"] not in USE_CASE_STATUSES:
            out.append(f"{rel}: status '{fm['status']}'; allowed: {', '.join(USE_CASE_STATUSES)}")
        served = fm.get("served_by") or {}
        if not isinstance(served, dict):
            out.append(f"{rel}: served_by must be {{agents: [...], skills: [...]}}")
            served = {}
        out += [f"{rel}: served_by agent '{a}' is not in agents/"
                for a in served.get("agents") or [] if a not in agents]
        out += [f"{rel}: served_by skill '{s}' is not in skills/"
                for s in served.get("skills") or [] if s not in skills]
        headings = re.findall(r"^##\s+(.+?)\s*$", _body(text), re.MULTILINE)
        out += [f"{rel}: body has no '## {h}'" for h in USE_CASE_SECTIONS if h not in headings]
        out += [f"{rel}: '{h}' is a body section; it belongs in frontmatter only"
                for h in headings if h.split(" (")[0] in _UC_LIFTED]
    return out


def use_case_coverage(repo: Path) -> list[str]:
    """Every skill and agent appears in the served_by of at least one use case (rebundle-by-activity
    D-2). Silent where the repo has no use-cases/."""
    root = repo / USE_CASES_DIR
    if not root.exists():
        return []
    served: set[str] = set()
    for p in root.glob("*.md"):
        by = (_frontmatter(p.read_text(encoding="utf-8")) or {}).get("served_by") or {}
        if isinstance(by, dict):
            served |= {f"agents/{a}" for a in by.get("agents") or []}
            served |= {f"skills/{s}" for s in by.get("skills") or []}
    agents = sorted(p.stem for p in (repo / "agents").glob("*.md")) if (repo / "agents").exists() else []
    return [f"{item}: serves no use case (add it to a use case's served_by)"
            for item in [f"skills/{s}" for s in sorted(_skill_paths(repo))] + [f"agents/{a}" for a in agents]
            if item not in served]


_DEP_REQUIRED = ("name", "kind", "source", "pin", "provenance", "used_by", "claude_install")
_DEP_OPTIONAL = ("summary", "transport", "notes", "why", "hosting", "skills", "bundle")
_KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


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
    listed = _bundle_list(repo)  # None: invalid file, `bundle_gates` reports it and membership skips
    bundle_names = None if listed is None else {b["name"] for b in listed}
    cli_pin = next((str(d.get("pin")) for d in entries if isinstance(d, dict) and d.get("name") == "skills-cli"), None)
    for d in entries:
        if not isinstance(d, dict):
            out.append(f"{path.name}: entry {d!r} is not a mapping")
            continue
        who = f"{path.name}: '{d.get('name', '?')}'"
        out += [f"{who} unknown key '{k}'" for k in d if k not in _DEP_REQUIRED + _DEP_OPTIONAL]
        out += [f"{who} missing '{k}'" for k in _DEP_REQUIRED if not d.get(k)]
        if d.get("kind") and d["kind"] not in skill_inventory.DEPENDENCY_KINDS:
            out.append(f"{who} kind '{d['kind']}'; allowed: {', '.join(skill_inventory.DEPENDENCY_KINDS)}")
        if d.get("kind") == "mcp-server" and not d.get("transport"):
            out.append(f"{who} missing 'transport' (required for an mcp-server)")
        out += _dep_skills(repo, d, who, owners)
        out += _dep_bundle(d, who, bundle_names, cli_pin)
    # The navigator's TC-16 reads `skills:` with a line reader: only the inline `[a, b]` form, bare
    # names, at entry level (DD-28, DD-38); text inside a block string is deeper and never matches.
    out += [f"{path.name}: line {i}: 'skills:' must be an inline list of bare names, `skills: [a, b]`"
            for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
            if re.match(r"^(- |  )skills:", line)
            and not re.match(r"^(- |  )skills:\s*\[[^\]'\"]*\]\s*(#.*)?$", line)]
    return out


_COMMIT = re.compile(r"[0-9a-f]{40}(?![0-9a-f])")


def _dep_bundle(d: dict, who: str, bundle_names: set[str] | None, cli_pin: str | None) -> list[str]:
    """The optional `bundle:` key (orchestrate-external-skills D-8, D-17, D-18): a bundle of
    bundles.yaml (skipped when that file is invalid), on a `skill` entry that lists its skills,
    whose pin, install commands and skill list agree."""
    if "bundle" not in d:
        return []
    out: list[str] = []
    if not isinstance(d["bundle"], str):
        out.append(f"{who} 'bundle' must be a bundle name")
    elif bundle_names is not None and d["bundle"] not in bundle_names:
        out.append(f"{who} bundle '{d['bundle']}' is not a bundle of bundles.yaml")
    if d.get("kind") != "skill":
        out.append(f"{who} 'bundle' needs kind 'skill'")
    skills = d.get("skills")
    if not (isinstance(skills, list) and skills):
        out.append(f"{who} 'bundle' needs a non-empty 'skills' list")
        skills = None
    return out + _dep_commands(d, who, skills, cli_pin)


def _dep_commands(d: dict, who: str, skills: list | None, cli_pin: str | None) -> list[str]:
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
        out.append(f"{who} '{field}' names skills '{named.group(1)}', not '{' '.join(map(str, skills))}'")
    version = re.search(r"skills@(\S+)", cmd)
    if cli_pin and version and version.group(1) != cli_pin:
        out.append(f"{who} '{field}' uses skills@{version.group(1)}, not the skills-cli pin {cli_pin}")
    return out


def _dep_skills(repo: Path, d: dict, who: str, owners: dict[str, str]) -> list[str]:
    """The optional `skills:` list (navigator DD-28): kebab names, each in one entry, none shadowing
    a `skills/` directory."""
    if "skills" not in d:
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


FUTURE_FEATURES = "docs/future-features.md"


def use_case_changes_registered(repo: Path) -> list[str]:
    """A partial or missing use case names a change that docs/future-features.md lists
    (rebundle-by-activity D-12). Silent without use-cases/ or without the register."""
    root, register = repo / USE_CASES_DIR, repo / FUTURE_FEATURES
    if not root.exists() or not register.exists():
        return []
    text = register.read_text(encoding="utf-8")
    out: list[str] = []
    for p in sorted(root.glob("*.md")):
        fm = _frontmatter(p.read_text(encoding="utf-8")) or {}
        status, change = fm.get("status"), str(fm.get("change") or "")
        if status not in ("partial", "missing"):
            continue
        rel = f"{USE_CASES_DIR}/{p.name}"
        if not change:
            out.append(f"{rel}: status '{status}' needs a change listed in {FUTURE_FEATURES}")
        elif not re.search(rf"(?<![\w-]){re.escape(change)}(?![\w-])", text):
            out.append(f"{rel}: change '{change}' is not in {FUTURE_FEATURES}")
    return out


TOP_LEVEL_FOLDERS = ("skills", "agents", "mods", "use-cases", "openspec", "docs", "tools", "tests", "quality",
                     ".github", ".claude-plugin")
_GENERATED_FOLDERS = ("bundles",)  # make bundles, committed symlinks; never hand-edit
_INSTALLED_FOLDERS = ("node_modules",)  # npm ci (make install), git-ignored like .venv


def top_level_folders(repo: Path) -> list[str]:
    """Only the allowed folders sit at the top level (rebundle-by-activity D-13); other hidden
    folders (.git, .venv, a CLI's own) and generated ones are not the repo's structure."""
    return [f"{d.name}/: not an allowed top-level folder (allowed: {', '.join(TOP_LEVEL_FOLDERS)})"
            for d in sorted(repo.iterdir())
            if d.is_dir() and not d.name.startswith(".") and d.name not in TOP_LEVEL_FOLDERS
            and d.name not in _GENERATED_FOLDERS and d.name not in _INSTALLED_FOLDERS]


_QUALITY_DIR = "quality"
_QUALITY_RULE_SUFFIXES = (".yaml", ".yml", ".json", ".ini")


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
    for p in sorted(f for f in root.rglob("*") if f.is_file() and "__pycache__" not in f.parts):
        rel, shown = p.relative_to(root).as_posix(), f"{_QUALITY_DIR}/{p.relative_to(root).as_posix()}"
        if p.name == "README.md":
            if rel != "README.md":
                out.append(f"{shown}: a nested README.md is prose; only quality/README.md is allowed")
        elif p.suffix == ".py":
            if not p.with_suffix(".yaml").exists():
                out.append(f"{shown}: a .py is allowed only as the fixture of a rule .yaml of the same name")
        elif p.suffix not in _QUALITY_RULE_SUFFIXES:
            out.append(f"{shown}: not a check; allowed are {', '.join(_QUALITY_RULE_SUFFIXES)}, "
                       "a Semgrep fixture .py and the root README.md")
        elif p.suffix == ".yml" and rel.startswith("semgrep/"):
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
    for src_dir, src in dirs.items():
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
                out.append(f"{rel}: links into skill '{owner}' ({target}); name the skill instead"
                           if owner else
                           f"{rel}: links outside its skill folder ({target}); "
                           f"state the fact or name the owning skill")
    return out


def bundle_requirements(repo: Path) -> list[str]:
    """Cross-bundle "depends on" edges point into core or a required bundle; core requires
    nothing; required bundles exist; the requirement graph is acyclic (define-catalogue-model D-8).
    Edges come from the inventory's own parser, so there is one reading of the Delegates lines."""
    try:
        bundles = (yaml.safe_load((repo / bundle_gen.BUNDLES_FILE).read_text(encoding="utf-8")) or {}).get("bundles", [])
    except (OSError, yaml.YAMLError):
        return []  # bundle_gates reports an unreadable bundles.yaml
    names = {b["name"] for b in bundles}
    requires = {b["name"]: list(b.get("requires") or []) for b in bundles}
    out: list[str] = []
    for b, reqs in requires.items():
        for req in reqs:
            if req not in names:
                out.append(f"bundle '{b}' requires unknown bundle '{req}'")
            if req == CORE_BUNDLE:
                out.append(f"bundle '{b}' lists '{CORE_BUNDLE}', which is implicit")
    if requires.get(CORE_BUNDLE):
        out.append(f"'{CORE_BUNDLE}' must require nothing")
    state: dict[str, int] = {}
    def visit(node: str, trail: list[str]) -> None:
        if state.get(node) == 1:
            out.append("bundle requirement cycle: " + " -> ".join(trail[trail.index(node):] + [node]))
            return
        if state.get(node) == 2:
            return
        state[node] = 1
        for nxt in requires.get(node, []):
            if nxt in names:
                visit(nxt, trail + [node])
        state[node] = 2
    for b in sorted(names):
        visit(b, [])
    bundle_of = {s: b["name"] for b in bundles for s in b.get("skills", [])}
    skill_names = set(bundle_of)
    for name in _skill_dirs(repo):
        src = bundle_of.get(name)
        if src is None:
            continue
        for dep in skill_inventory._depends_on(_skill_md(repo, name), skill_names, name):
            dst = bundle_of[dep]
            if dst == src or dst == CORE_BUNDLE:
                continue
            if src == CORE_BUNDLE:
                out.append(f"'{name}' ({CORE_BUNDLE}) delegates to '{dep}' ({dst}); {CORE_BUNDLE} "
                           "requires nothing: reword the hand-off as Related")
            elif dst not in requires.get(src, []):
                out.append(f"'{name}' ({src}) delegates to '{dep}' ({dst}), but '{src}' does not "
                           f"require '{dst}': add it to requires or reword the hand-off as Related")
    return out


def _register_views(repo: Path) -> list[str] | None:
    path = repo / _REGISTER_FILE
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8")
    start = text.find(_REGISTER_SECTION)
    if start < 0:
        return []
    end = text.find("\n## ", start + 1)
    section = text[start:end if end > 0 else len(text)]
    views = []
    for line in section.splitlines():
        m = re.match(r"^\|\s*\[?`([^`]+)`", line)
        if m:
            views.append(m.group(1))
    return views


def doc_register_complete(repo: Path) -> list[str]:
    """Every documentation file matches a row of the register in the method's section 8: an exact
    path, or a `folder/**` prefix covering every file below it (define-catalogue-model D-8, D-10)."""
    views = _register_views(repo)
    if views is None:
        return []
    exact = {v for v in views if not v.endswith("/**")}
    prefixes = tuple(v[:-2] for v in views if v.endswith("/**"))
    docs = sorted(p.relative_to(repo).as_posix() for p in (repo / "docs").rglob("*.md")) if (repo / "docs").exists() else []
    docs += [f for f in ("README.md", "AGENTS.md", "CLAUDE.md") if (repo / f).exists()]
    return [f"{f}: not in the documentation register ({_REGISTER_FILE} §8)"
            for f in docs if f not in exact and not f.startswith(prefixes)]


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
            out.append(f"{path.relative_to(repo).as_posix()}: frontmatter is not strict YAML ({reason})")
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
    return [f"skill '{s}' is in multiple bundles: {', '.join(bundles)}"
            for s, bundles in sorted(skill_to_bundles.items()) if len(bundles) > 1]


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
    files = {p.stem for p in (repo / "agents").glob("*.md")} if (repo / "agents").exists() else set()
    out: list[str] = []
    for a, bundles in sorted(agent_to_bundles.items()):
        if len(bundles) > 1:
            out.append(f"agent '{a}' is in multiple bundles: {', '.join(bundles)}")
        if a not in files:
            out.append(f"bundles.yaml lists agent '{a}' but agents/{a}.md does not exist")
        elif len(bundles) == 1:
            out += _primary_skill_errors(repo, a, bundles[0], bundle_skills[bundles[0]])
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


def _primary_skill(fm: dict) -> str | None:
    """An agent's primary skill: the first `skills:` entry that is neither namespaced nor external
    (agent-authoring-standard D-4)."""
    listed = fm.get("skills") if isinstance(fm.get("skills"), list) else []
    return next((str(s) for s in listed if ":" not in str(s) and str(s) not in EXTERNAL_SKILLS), None)


# Authoring/illustrative docs whose "links" are placeholder examples, not
# navigation: the skill template, the authoring guides, and skill reference
# files. Navigational docs (README, docs/, SKILL.md, plan files) are still
# checked — that is where a moved file leaves a real dangling link.
def _is_illustrative(rel_parts: tuple[str, ...]) -> bool:
    # templates carry placeholder links (`references/<question-it-answers>.md`)
    return rel_parts[0] == "template" or rel_parts[-1].endswith("-template.md") or "references" in rel_parts


def broken_links(repo: Path) -> list[str]:
    out: list[str] = []
    for md in _iter_text_files(repo):
        if _is_illustrative(md.relative_to(repo).parts):
            continue
        for target in _MD_LINK.findall(md.read_text(encoding="utf-8")):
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
    return text[m.end():] if m else text


def skill_too_long(repo: Path, limit: int = MAX_SKILL_LINES) -> list[str]:
    out: list[str] = []
    for name in _skill_dirs(repo):
        n = len(_body(_skill_md(repo, name)).splitlines())
        if n > limit:
            out.append(f"{name}: SKILL.md body is {n} lines (> {limit})")
    return out


# ------------------------------------------------- the lean standard (lean-skills D-3 to D-5)
_EXEMPTIONS = ("budget", "pointers")
_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
_QUOTE = re.compile(r"^\s*>\s?")
_HEADING = re.compile(r"^\s{0,3}#{1,6}\s+(.*?)\s*#*\s*$")
_LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
_TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{3,}")
# One pass in reading order: a link, else a code span, else a path-like word.
_MENTION = re.compile(r"\[[^\]]*\]\((?P<link><[^>]*>|(?:[^()]|\([^()]*\))+)\)"
                      r"|(?P<tick>`+)(?P<code>.+?)(?P=tick)|(?P<bare>[\w./-]+)")
_SENTENCE_END = re.compile(r"[.!?](?=\s|$)")
_CLOSING_LIST = re.compile(r"\b(references|see also|further reading|resources|supporting materials?)\b", re.I)
_PTR, _OTHER = "\x01", "\x02"  # placeholders: a pointer; any other link or code span
_POINTER_FORM = re.compile(
    rf"^(read|open) {_PTR}(, {_PTR})*( and {_PTR})? (when|if|before|after|while|once|whenever|until|unless) "
    r".+?: it (adds|gives|holds) .+$", re.I)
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
    for name, checks in pending.items():
        if not isinstance(checks, list) or not checks:
            return {}, {}, f"{name}: pending needs a non-empty list of checks"
        unknown = [c for c in checks if c not in _EXEMPTIONS]
        if unknown:
            return {}, {}, f"{name}: {unknown[0]} is not a check (budget, pointers)"
        if len(set(checks)) != len(checks):
            return {}, {}, f"{name}: a check is named twice"
    for name, reason in over.items():
        if reason is not None and not isinstance(reason, str):
            return {}, {}, f"{name}: the reason for its exception is not text"
    return ({str(k): v for k, v in pending.items()},
            {str(k): (v or "").strip() for k, v in over.items()}, None)


def _prose_size(skill_md: Path) -> tuple[int, int]:
    """(body bytes, bytes of every file under references/): D-1, sized by bytes, never decoded."""
    refs = skill_md.parent / "references"
    ref_bytes = sum(p.stat().st_size for p in refs.rglob("*") if p.is_file()) if refs.is_dir() else 0
    return len(_body(skill_md.read_text(encoding="utf-8")).encode()), ref_bytes


def _body_blocks(text: str) -> list[tuple[str, list[tuple[int, str]]]]:
    """The body's blocks (D-5) as (kind, [(file line, text)]): a heading, a paragraph, a list item with
    its continuation lines, or a table cell. Fenced code is skipped, blockquote markers stripped."""
    m = _FRONTMATTER.match(text)
    base = text[:m.end()].count("\n") + 1 if m else 1  # file line of the body's first line
    body = text[m.end():] if m else text
    blocks: list[tuple[str, list[tuple[int, str]]]] = []
    cur: list[tuple[int, str]] = []
    fence = None
    for i, raw in enumerate(body.split("\n")):
        n = base + i
        line = raw
        while q := _QUOTE.match(line):
            line = line[q.end():]
        if fence:  # closed only by a run of the same character, at least as long
            fence = None if re.fullmatch(rf"\s*{re.escape(fence[0])}{{{len(fence)},}}\s*", line) else fence
            continue
        f, h, li = _FENCE.match(line), _HEADING.match(line), _LIST_ITEM.match(line)
        if f or h or li or not line.strip() or line.lstrip().startswith("|"):
            if cur:
                blocks.append(("text", cur))
            cur = []
        if f:
            fence = f.group(1)
        elif h:
            blocks.append(("heading", [(n, h.group(1))]))
        elif line.lstrip().startswith("|"):
            if not _TABLE_SEP.match(line):
                blocks += [("text", [(n, cell)]) for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        elif li:
            cur = [(n, line[li.end():])]
        elif line.strip():
            cur.append((n, line))
    if cur:
        blocks.append(("text", cur))
    return blocks


def _sentences(text: str) -> list[str]:
    """Split on `.`, `!`, `?` followed by whitespace or the end, never after `e.g` or `i.e`."""
    out, pos = [], 0
    for m in _SENTENCE_END.finditer(text):
        if not re.search(r"\b(e\.g|i\.e)$", text[:m.start()], re.I):
            out.append(text[pos:m.end()])
            pos = m.end()
    return out + [text[pos:]]


def _pointer_errors(repo: Path, skill: str) -> list[str]:
    """D-5: every mention of a file in the skill's own references/ sits in a sentence "Read P when
    <situation>: it adds <what>."; no heading closes the body with a list of references."""
    skill_md = _skill_paths(repo)[skill]
    skill_dir, refs = skill_md.parent, skill_md.parent / "references"
    own = {p.resolve() for p in refs.rglob("*")} if refs.is_dir() else set()
    names = {p.name for p in own if p.is_file()}

    def is_own(target: str) -> bool:
        rel = unquote(target.split("#")[0]).strip()
        return bool(rel) and "://" not in rel and (skill_dir / rel).resolve() in own

    out: list[str] = []
    for kind, lines in _body_blocks(skill_md.read_text(encoding="utf-8")):
        found: list[tuple[int, str]] = []  # (line, path as written), in reading order
        marked = []
        for n, line in lines:
            def ptr(path: str, n: int = n) -> str:
                found.append((n, path))
                return _PTR

            def mention(m: re.Match) -> str:
                if m["link"] is not None:
                    raw = m["link"]
                    target = raw[1:-1] if raw.startswith("<") else (raw.split() or [""])[0]
                    return ptr(target.split("#")[0]) if is_own(target) else _OTHER
                if m["code"] is not None:
                    c = m["code"].strip()
                    return ptr(c) if c in names or is_own(c) else _OTHER
                tok = m["bare"]
                core = tok.rstrip(".")
                return ptr(core) + tok[len(core):] if core in names or is_own(core) else tok

            marked.append(_MENTION.sub(mention, line))
        if kind == "heading":
            heading = lines[0][1]
            out += [f"{skill}: line {n}: pointer to {p} is not {_POINTER_RULE}" for n, p in found]
            if _CLOSING_LIST.search(marked[0]):  # its words, not a path it names
                out.append(f'{skill}: line {lines[0][0]}: heading "{heading}" closes the body with a list '
                           "of references")
            continue
        text = re.sub(r"\s+", " ", re.sub(r"\*+|(?<!\w)_+|_+(?!\w)", "", " ".join(marked))).strip()
        for sentence in _sentences(text):
            k = sentence.count(_PTR)
            here, found = found[:k], found[k:]
            if k and not _POINTER_FORM.match(sentence.strip()):
                out += [f"{skill}: line {n}: pointer to {p} is not {_POINTER_RULE}" for n, p in here]
    return out


def prose_budget(repo: Path) -> list[str]:
    """D-3/D-4: body plus references within PROSE_BUDGET unless exempt in skill-budget.yaml; this
    check owns every error about that file, so a stale or unknown entry cannot stay."""
    pending, over, bad = _skill_budget(repo)
    if bad:
        return [f"{SKILL_BUDGET_FILE}: {bad}"]
    paths = _skill_paths(repo)
    out = [f"{SKILL_BUDGET_FILE}: {n} is not a skill" for n in sorted({*pending, *over} - set(paths))]
    out += [f"{SKILL_BUDGET_FILE}: {n} is exempt from the budget twice (pending and over_budget)"
            for n in sorted(set(pending) & set(over)) if "budget" in pending[n]]
    for name, md in paths.items():
        body, refs = _prose_size(md)
        total, exempt = body + refs, pending.get(name, [])
        if name in over:
            if not over[name]:
                out.append(f"{SKILL_BUDGET_FILE}: {name} has no reason for its exception")
            elif total <= PROSE_BUDGET:
                out.append(f"{SKILL_BUDGET_FILE}: {name} is within budget ({total} bytes); remove its exception")
        stale = [c for c in _EXEMPTIONS if c in exempt and
                 (total <= PROSE_BUDGET if c == "budget" else not _pointer_errors(repo, name))]
        if stale:
            out.append(f"{SKILL_BUDGET_FILE}: {name} passes {', '.join(stale)}; remove it from pending")
        if total > PROSE_BUDGET and "budget" not in exempt and name not in over:
            out.append(f"{name}: prose is {total} bytes (body {body}, references {refs}); budget {PROSE_BUDGET}")
    return out


def reference_pointers(repo: Path) -> list[str]:
    """D-5 on every skill not pending for `pointers`; silent while skill-budget.yaml is malformed
    (prose_budget reports that once)."""
    pending, _, bad = _skill_budget(repo)
    if bad:
        return []
    return [e for name in _skill_dirs(repo) if "pointers" not in pending.get(name, [])
            for e in _pointer_errors(repo, name)]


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
            if (_is_frozen(repo, f) or f.name.startswith("EPIC-setup")
                    or str(f.relative_to(repo)) == "docs/environment/setup.md"
                    or str(f.relative_to(repo)).startswith("openspec/changes/")):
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
_LINKABLE_TOPDIRS = {"skills", "docs", "openspec", "agents", "tools", "tests", "use-cases"}


def groomed_spec_purpose(repo: Path) -> list[str]:
    """Archived specs must have their Purpose groomed, not left as the archive
    placeholder. The `openspec archive` step writes a `TBD - created by archiving`
    Purpose that `validate --strict` does not catch; this does."""
    specs = repo / "openspec" / "specs"
    if not specs.exists():
        return []
    return [f"{s.relative_to(repo)}: Purpose still holds the archive placeholder"
            for s in sorted(specs.glob("**/spec.md"))
            if "TBD - created by archiving" in s.read_text(encoding="utf-8")]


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
    for spec in sorted(specs.glob("**/spec.md")):
        text = spec.read_text(encoding="utf-8")

        def repl(m: re.Match) -> str:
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

        new = _REL_LINK.sub(repl, text)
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


def trigger_probe_report(repo: Path) -> list[str]:
    """Non-blocking trigger-probe harness (Q4.2=B). Deterministic checks only:
    every probe's `expect` must name a real skill, and every skill should have at
    least one probe (coverage). LLM trigger-matching stays out of CI. Returned
    strings are advisory — surfaced in the assist section, never fail the build."""
    fixtures = repo / "tests" / "trigger_probes.yaml"
    if not fixtures.exists():
        return []
    try:
        data = yaml.safe_load(fixtures.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        return [f"trigger_probes.yaml failed to parse: {exc}"]
    probes = data.get("probes", []) if isinstance(data, dict) else []
    skills = set(_skill_dirs(repo))
    out: list[str] = []
    covered: set[str] = set()
    procedures = _procedures(repo)
    needs_probe = skills - procedures  # a procedure is never listed, so no probe fires it
    for entry in probes:
        expect = (entry or {}).get("expect")
        if expect not in skills:
            out.append(f"probe expects unknown skill '{expect}'")
        elif expect in procedures:
            out.append(f"probe expects procedure '{expect}', which is never listed")
        else:
            covered.add(expect)
    for missing in sorted(needs_probe - covered):
        out.append(f"skill '{missing}' has no trigger probe (coverage gap)")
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
                    out.append(f"[{tag}] skill '{name}' may re-specify a capability owned by '{owner}'")
                    break
    return out


# ------------------------------------------- single-source-of-authority checks (DEC-12)
_BOUNDARY_HEADING = re.compile(r"^##\s+.*\bboundary\b", re.IGNORECASE | re.MULTILINE)
_RELATED_PARA = re.compile(r"\*\*Related:?\*\*(.*?)(?:\n\n|\Z)", re.IGNORECASE | re.DOTALL)


def boundary_section_present(repo: Path) -> list[str]:
    """Every SKILL.md MUST declare a Boundary section so its Owns/Delegates/Related graph is
    explicit (the single-source-of-authority graph is only auditable if every skill states it)."""
    return [f"{name}: SKILL.md has no '## Boundary ...' section"
            for name in _skill_dirs(repo)
            if not _BOUNDARY_HEADING.search(_skill_md(repo, name))]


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
            if ":" in s or s in EXTERNAL_SKILLS or s in local:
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
    return [f"'{a}' lists '{b}' as Related, but '{b}' does not reciprocate"
            for a, cites in related.items() for b in sorted(cites)
            if a not in related.get(b, set())]


# ------------------------------------------- foundation invariants (DEC-12/13)
VERSION_FILE = "VERSION"
HOOKS_INVENTORY = "hooks.yaml"
_VALID_MECHANISM = {"git", "ci", "agent", "mod"}
_VALID_PHASE = {"quality", "phase-gate"}
# The ONLY skill bodies allowed to carry a CLI-specific (/opsx: or .claude/) reference.
# Source: the `distribution` spec, requirement "Skill bodies are CLI-agnostic" — any other body fails the guard.
_BODY_AGNOSTIC_ALLOWLIST = {"epic-planning", "spec-stewardship", "guardrails", "project-setup"}
_CLI_ISM = re.compile(r"/opsx:|\.claude/")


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
        if "AGENTS.md" not in claude.read_text(encoding="utf-8"):
            out.append("CLAUDE.md does not point to AGENTS.md (it must be a thin pointer)")
        if "<!-- gitnexus:start -->" in claude.read_text(encoding="utf-8"):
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
    declared = {h.get("id") for h in hooks if isinstance(h, dict)
                and any((b or {}).get("mechanism") == "mod" for b in h.get("bindings") or [])}
    coded = {m for f in sorted(repo.glob("mods/*/lib/strict.ts"))
             for m in re.findall(r"\bid:\s*'([^']+)'", re.sub(r"//[^\n]*", "", f.read_text(encoding="utf-8")))}
    plain = set()
    for f in repo.glob("mods/*/hooks.json"):
        try:
            if "modules" not in json.loads(f.read_text(encoding="utf-8")):
                plain.add(f.parent.name)
        except (OSError, ValueError, TypeError):
            pass  # unreadable: bundle_gates reports a malformed hooks.json
    return ([f"{HOOKS_INVENTORY}: mod hook '{h}' has no rule in mods/*/lib/strict.ts"
             for h in sorted(declared - coded - plain)]
            + [f"mods/*/lib/strict.ts: rule '{h}' has no mod hook in {HOOKS_INVENTORY}" for h in sorted(coded - declared)]
            + [f"mods/{m}: plain mod has no mod hook '{m}' in {HOOKS_INVENTORY}" for m in sorted(plain - declared)])


def body_agnosticism(repo: Path) -> list[str]:
    """Skill bodies are CLI-agnostic except the recorded allowlist (delegated spine / scaffolder /
    per-CLI permission file). Any OTHER SKILL.md body introducing a /opsx: or .claude/ reference is
    a new Claude-ism and fails — so the recorded cosmetic gaps cannot silently spread."""
    out: list[str] = []
    for name, path in _skill_paths(repo).items():
        if name in _BODY_AGNOSTIC_ALLOWLIST:
            continue
        if _CLI_ISM.search(path.read_text(encoding="utf-8")):
            out.append(f"{name}: SKILL.md body has a CLI-specific (/opsx: or .claude/) reference "
                       f"not in the body-agnosticism allowlist")
    return out


# ------------------------------------------- agent authoring standard (docs/development/agent-template.md)
MAX_AGENT_BODY_LINES = 40
AGENT_REQUIRED_FIELDS = ("name", "description", "type", "model", "skills")
AGENT_OPTIONAL_FIELDS = ("tools", "disallowedTools", "color", "metadata", "effort")
CLAUDE_AGENT_COLORS = {"red", "blue", "green", "yellow", "purple", "orange", "pink", "cyan"}
_AGENT_LIST_FIELDS = ("tools", "skills", "disallowedTools")
_CONTRACT_LABELS = ("Input", "Output", "Side effects", "Refuses")
_AGENT_FEATURES = "tests/features/agents"
AGENT_TOOL = "Agent"
LEAD_TYPE = "lead"
SCHEDULED_TYPE = "scheduled"
HUMAN_SESSION = "human session"  # the **Input** trigger that lets a scheduled agent lead (D-3)
_FENCED = re.compile(r"^```.*?^```[^\n]*$", re.MULTILINE | re.DOTALL)


def _grants_agent(fm: dict) -> bool:
    """Whether the agent may spawn subagents (named-workers-and-legal D-2)."""
    if AGENT_TOOL in (fm.get("disallowedTools") or []):
        return False
    tools = fm.get("tools")
    if not isinstance(tools, list):  # absent: inherits the session's tools; a non-list fails its own check
        return True
    return any(t == AGENT_TOOL or str(t).startswith(f"{AGENT_TOOL}(") for t in tools)


def _agent_frontmatter_errors(rel: str, stem: str, fm: dict) -> list[str]:
    out = [f"{rel}: missing required frontmatter field '{k}'" for k in AGENT_REQUIRED_FIELDS if k not in fm]
    allowed = AGENT_REQUIRED_FIELDS + AGENT_OPTIONAL_FIELDS
    out += [f"{rel}: frontmatter field '{k}' is not in the agent contract (docs/development/agent-template.md)"
            for k in fm if k not in allowed]
    if "tools" not in fm and AGENT_TOOL not in (fm.get("disallowedTools") or []):
        out.append(f"{rel}: no 'tools' list and 'disallowedTools' does not deny 'Agent' "
                   f"(docs/development/agent-template.md)")
    if fm.get("type") == LEAD_TYPE and not _grants_agent(fm):
        out.append(f"{rel}: a lead agent's tools must include 'Agent' (docs/development/agent-template.md)")
    if "name" in fm and fm["name"] != stem:
        out.append(f"{rel}: name '{fm['name']}' does not match the filename")
    if "type" in fm and not (isinstance(fm["type"], str) and fm["type"] in bundle_gen.AGENT_TYPES):
        out.append(f"{rel}: type '{fm['type']}' is not one of {', '.join(sorted(bundle_gen.AGENT_TYPES))}")
    out += [f"{rel}: '{k}' must be a YAML list" for k in _AGENT_LIST_FIELDS
            if k in fm and not isinstance(fm[k], list)]
    if "effort" in fm and fm["effort"] not in _EFFORTS:
        out.append(f"{rel}: effort '{fm['effort']}' is not one of {', '.join(_EFFORTS)}")
    if "color" in fm and not (isinstance(fm["color"], str) and fm["color"] in CLAUDE_AGENT_COLORS):
        out.append(f"{rel}: color '{fm['color']}' is not a Claude agent colour")
    desc = str(fm.get("description", "")).lower()
    if "description" in fm:
        if not re.search(r"\buse when\b", desc):
            out.append(f"{rel}: description must say when to use the agent ('Use when …')")
        if "<example>" in desc:
            out.append(f"{rel}: description carries <example> blocks; examples belong in "
                       f"{_AGENT_FEATURES}/{stem}.feature")
        if fm.get("type") in (LEAD_TYPE, SCHEDULED_TYPE) and "not for delegation" not in desc:
            out.append(f"{rel}: a {fm['type']} agent's description must say 'Not for delegation'")
    return out


def _agent_body_errors(rel: str, body: str) -> list[str]:
    out: list[str] = []
    n = len(body.strip("\n").splitlines())
    if n > MAX_AGENT_BODY_LINES:
        out.append(f"{rel}: body is {n} lines (> {MAX_AGENT_BODY_LINES})")
    unfenced = _FENCED.sub("", body)  # a `## ` line inside a fenced block is not a heading
    m = re.search(r"^## Dispatch contract[ \t]*$(.*?)(?=^## |\Z)", unfenced, re.MULTILINE | re.DOTALL)
    if not m:
        out.append(f"{rel}: no '## Dispatch contract' section")
    else:
        found = [m.group(1).find(f"**{label}:**") for label in _CONTRACT_LABELS]
        out += [f"{rel}: dispatch contract has no '**{label}:**'"
                for label, at in zip(_CONTRACT_LABELS, found) if at < 0]
        if min(found) >= 0 and found != sorted(found):
            out.append(f"{rel}: dispatch contract labels are not in the order {', '.join(_CONTRACT_LABELS)}")
    if not re.search(r"^## Report[ \t]*$", unfenced, re.MULTILINE):
        out.append(f"{rel}: no '## Report' section")
    if _CLI_ISM.search(body):
        out.append(f"{rel}: body has a CLI-specific (/opsx: or .claude/) reference")
    return out


def _agent_feature_errors(repo: Path, rel: str, stem: str, skills) -> list[str]:
    feature = f"{_AGENT_FEATURES}/{stem}.feature"
    if not (repo / feature).exists():
        return [f"{rel}: no {feature}"]
    lines = [l.strip() for l in _read(repo, feature).splitlines() if not l.strip().startswith("#")]
    out: list[str] = []
    if not any(l.startswith("Scenario Outline:") for l in lines) or not any(l.startswith("Examples:") for l in lines):
        out.append(f"{feature} has no Scenario Outline with Examples")
    start = next((i for i, l in enumerate(lines) if l.startswith("Background:")), len(lines))
    end = next((i for i, l in enumerate(lines) if i > start and l.startswith(("Scenario", "Rule:"))), len(lines))
    background = " ".join(l for l in lines[start:end] if "installed with skills" in l)
    out += [f"{feature} Background does not name skill '{s}'"
            for s in (skills if isinstance(skills, list) else []) if f"`{s}`" not in background]
    return out


def agent_conformance(repo: Path) -> list[str]:
    """Every agents/*.md conforms to docs/development/agent-template.md: closed frontmatter contract, body cap,
    dispatch contract, CLI-agnostic body, Gherkin feature file (agent-authoring-standard)."""
    agents_dir = repo / "agents"
    if not agents_dir.exists():
        return []
    out: list[str] = []
    for p in sorted(agents_dir.glob("*.md")):
        rel = f"agents/{p.name}"
        try:
            fm, body = bundle_gen.agent_frontmatter(repo, p.stem)
        except ValueError as exc:
            if "unknown model alias" not in str(exc):  # the alias error is bundle_gates' to report
                out.append(f"{rel}: frontmatter is rejected ({exc})")
            continue
        out += _agent_frontmatter_errors(rel, p.stem, fm)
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
        m = _ROLE_LINE.match(body.strip().split("\n", 1)[0])  # the role line is the body's first line
        if not m:
            out.append(f"{rel}: role line must read 'You are **<Persona> the <role>**.' "
                       f"(docs/development/agent-template.md)")
            continue
        persona, role = m["persona"], m["role"]
        if not _PERSONA.fullmatch(persona):
            out.append(f"{rel}: persona '{persona}' must be one capitalised ASCII word")
        elif not re.match(rf"{re.escape(persona)} the {re.escape(role)}(?=[\s,.;:]|$)",
                          str(fm.get("description", "")).strip()):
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
        human = bool(m) and HUMAN_SESSION in " ".join(m.group(1).split())
        if primary and (fm.get("type") == LEAD_TYPE or (fm.get("type") == SCHEDULED_TYPE and human)):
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
            out.append(f"{rel.as_posix()}: has {len(leads)} lead agents ({', '.join(leads)}); exactly one "
                       f"is required (docs/development/workflows.md)")
            continue
        activate = data.get("activate")
        listed = activate.get("agents") if isinstance(activate, dict) else None
        if not isinstance(listed, list) or leads[0] not in listed:
            out.append(f"{rel.as_posix()}: lead '{leads[0]}' is not in its top-level activate.agents")
    out += [f"agents/{a}.md: a lead agent's primary skill '{primary}' hosts no workflow "
            f"(docs/development/agent-template.md)"
            for a, (type_, primary) in workers.items() if type_ == LEAD_TYPE and primary not in hosts]
    return out


CRITERIA_KEYS = {"succeeds", "fails"}


def _criteria_ok(criteria: object) -> bool:
    return (isinstance(criteria, dict) and set(criteria) == CRITERIA_KEYS
            and all(isinstance(v, str) and v.strip() for v in criteria.values()))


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
        out += [f"{wf.relative_to(repo).as_posix()}: phase '{p.get('id')}' needs criteria, an object with "
                f"exactly the keys 'succeeds' and 'fails', each a non-empty string"
                for p in phases if isinstance(p, dict) and not _criteria_ok(p.get("criteria"))]
    return out


def bundle_gates(repo: Path) -> list[str]:
    """Delegate to tools.bundle_gen: bundles.yaml validates, the renderings
    (marketplace.json, bundles/ links) match it, and versions agree."""
    return bundle_gen.gate_errors(repo)


_LEAD_AGENT = "team-lead"  # the inventory's `lead` is the lead's agent


def activity_tools_table(repo: Path) -> list[str]:
    """The activity table must never name a tool an agent cannot call: every backticked token of an
    inventory activity's `use` must match (fnmatch, globs included) a `tools:` entry of each agent in
    its `agents`, and every such agent must exist. `fallback` is not checked (G-6). Silent when the
    inventory is absent or unreadable (`role_inventory_report` reports that)."""
    inventory = repo / ROLE_INVENTORY
    if not inventory.exists():
        return []
    try:
        activities = json.loads(inventory.read_text(encoding="utf-8")).get("activities") or []
    except (ValueError, AttributeError):
        return []
    tools = {p.stem: [str(t) for t in (_frontmatter(p.read_text(encoding="utf-8")) or {}).get("tools") or []]
             for p in sorted((repo / "agents").glob("*.md"))}
    out: list[str] = []
    for row in (r for r in activities if isinstance(r, dict)):
        label = row.get("activity")
        for name in row.get("agents") or []:
            agent = _LEAD_AGENT if name == "lead" else name
            if agent not in tools:
                out.append(f"activity-tools row '{label}': unknown agent '{name}'")
                continue
            out += [f"activity-tools row '{label}': agent '{agent}' does not carry tool '{t}'"
                    for t in re.findall(r"`([^`]+)`", str(row.get("use") or ""))
                    if not any(fnmatch.fnmatchcase(t, e) for e in tools[agent])]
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
        return [f"{BINDING_TEMPLATE}: first line must be the comment '<!-- size budget: N characters -->'"]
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
            out.append(f"{path.relative_to(repo).as_posix()}: {len(body)} characters, over the budget of {budget}; "
                       f"cut prose, do not raise the figure")
    return out


ROLE_INVENTORY = "skills/guardrails/assets/role-inventory.json"
_INV_TOP = ("bundles", "modes", "command_families", "every_subagent", "roles", "activities")
_INV_ROLE_REQUIRED = ("model", "agents", "spawn", "bypass", "deny_commands")
_INV_ROLE_OPTIONAL = ("effort", "played_by", "activity", "tools")
_INV_ACTIVITY = ("activity", "agents", "use", "fallback")
_INV_DENY = ("id", "match", "message")
_EFFORTS = ("low", "medium", "high", "xhigh", "max")
_SPAWNS = ("named", "model", "reason")
_MODES = ("warn", "deny")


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
        out += [f"{ROLE_INVENTORY}: {where} deny entry has unknown key '{k}'" for k in e if k not in _INV_DENY]
        out += [f"{ROLE_INVENTORY}: {where} deny entry {e.get('id', '?')!r} lacks `{k}`" for k in _INV_DENY if k not in e]
        if "match" in e and not _str_list(e["match"]):
            out.append(f"{ROLE_INVENTORY}: {where} deny entry {e.get('id', '?')!r}: `match` must be a list of strings")
        if isinstance(e.get("id"), str):
            if e["id"] in ids:
                out.append(f"{ROLE_INVENTORY}: deny id '{e['id']}' is not unique ({where})")
            ids.append(e["id"])
    return out


def _role_errors(rid: str, row: object, families: object) -> list[str]:
    if not isinstance(row, dict):
        return [f"{ROLE_INVENTORY}: role '{rid}' must be an object"]
    p = f"{ROLE_INVENTORY}: role '{rid}'"
    out = [f"{p} has unknown key '{k}'" for k in row if k not in _INV_ROLE_REQUIRED + _INV_ROLE_OPTIONAL]
    out += [f"{p} lacks required key `{k}`" for k in _INV_ROLE_REQUIRED if k not in row]
    if "model" in row and row["model"] is not None and row["model"] not in bundle_gen.MODEL_ALIASES:
        out.append(f"{p} takes '{row['model']}', which is not a model alias ({', '.join(bundle_gen.MODEL_ALIASES)})")
    if "effort" in row and row["effort"] not in _EFFORTS:
        out.append(f"{p} has effort '{row['effort']}', not one of {', '.join(_EFFORTS)}")
    if "spawn" in row and row["spawn"] not in _SPAWNS:
        out.append(f"{p} has spawn '{row['spawn']}', not one of {', '.join(_SPAWNS)}")
    for k in ("agents", "played_by", "bypass"):
        if k in row and not _str_list(row[k]):
            out.append(f"{p}: `{k}` must be a list of strings")
    if _str_list(row.get("bypass")) and isinstance(families, dict):
        out += [f"{p} bypasses '{b}', which is not in command_families" for b in row["bypass"] if b not in families]
    tools = row.get("tools")
    if "tools" in row and not (isinstance(tools, dict) and _str_list(tools.get("allow"))
                               and set(tools) == {"allow"}):
        out.append(f"{p}: `tools` must be an object with one key `allow`, a list of strings")
    return out


def _inventory_schema_errors(repo: Path, doc: dict) -> list[str]:
    """The T-1 *Keys* table as checks; every message names the key or value at fault."""
    p = ROLE_INVENTORY
    out = [f"{p} has unknown key '{k}'" for k in doc if k not in _INV_TOP]
    out += [f"{p} lacks required key `{k}`" for k in _INV_TOP if k not in doc]
    roles, families = doc.get("roles"), doc.get("command_families")
    if "roles" in doc and not isinstance(roles, dict):
        out.append(f"{p}: `roles` must be an object of role id to row")
    if "command_families" in doc and not (isinstance(families, dict) and all(map(_str_list, families.values()))):
        out.append(f"{p}: `command_families` must map a family id to a list of patterns")
    modes = doc.get("modes")
    if "modes" in doc and not isinstance(modes, dict):
        out.append(f"{p}: `modes` must be an object of rule to mode")
    out += [f"{p}: mode '{r}' is '{v}', not one of {', '.join(_MODES)}"
            for r, v in (modes.items() if isinstance(modes, dict) else []) if v not in _MODES]
    ids: list[str] = []
    every = doc.get("every_subagent")
    if "every_subagent" in doc:
        if isinstance(every, dict) and "deny_commands" in every:
            out += _deny_errors("every_subagent", every["deny_commands"], ids)
        else:
            out.append(f"{p}: `every_subagent` must be an object with `deny_commands`")
    for rid, row in (roles.items() if isinstance(roles, dict) else []):
        out += _role_errors(rid, row, families)
        if isinstance(row, dict) and "deny_commands" in row:
            out += _deny_errors(f"role '{rid}'", row["deny_commands"], ids)
    acts = doc.get("activities")
    if "activities" in doc and not isinstance(acts, list):
        out.append(f"{p}: `activities` must be a list")
    for a in acts if isinstance(acts, list) else []:
        if not isinstance(a, dict):
            out.append(f"{p}: activities entry {a!r} must be an object")
            continue
        label = a.get("activity", "?")
        out += [f"{p}: activity {label!r} has unknown key '{k}'" for k in a if k not in _INV_ACTIVITY]
        out += [f"{p}: activity {label!r} lacks `{k}`" for k in _INV_ACTIVITY if k not in a]
    names = [b["name"] for b in _bundle_list(repo) or []]
    if "bundles" in doc and names and sorted(map(str, doc["bundles"])) != sorted(names):
        extra = sorted(set(map(str, doc["bundles"])) - set(names))
        absent = sorted(set(names) - set(map(str, doc["bundles"])))
        out.append(f"{p}: `bundles` differs from bundles.yaml (not in bundles.yaml: {extra}; missing: {absent})")
    return out


def _role_inventory(repo: Path) -> tuple[dict | None, list[str]]:
    """The inventory document and the errors of its schema, or None and one error line when the file is
    missing, is not JSON or is not an object. Never raises."""
    if not (repo / ROLE_INVENTORY).exists():
        return None, [f"{ROLE_INVENTORY} does not exist"]
    try:
        doc = json.loads(_read(repo, ROLE_INVENTORY))
    except ValueError as exc:
        return None, [f"{ROLE_INVENTORY} is not valid JSON ({exc})"]
    if not isinstance(doc, dict):
        return None, [f"{ROLE_INVENTORY}: the top level must be an object"]
    if not isinstance(doc.get("roles", {}), dict):
        return None, [f"{ROLE_INVENTORY}: `roles` must be an object of role id to row"]
    return doc, _inventory_schema_errors(repo, doc)


def _tool_allowed(tool: str, patterns: list[str]) -> bool:
    base = "Agent" if tool.startswith("Agent(") else tool
    return any(fnmatch.fnmatchcase(base, pat) for pat in patterns)


def role_inventory(repo: Path) -> list[str]:
    """Hard check (D-6, D-7, INV-1): the inventory file holds the schema of plan-tables T-1, a name stands in
    one `agents` list only, and every agents/*.md stands in a row whose id is its `metadata.role` and whose
    model, effort and tool patterns it keeps. The advisory twin, `role_inventory_report`, never fails."""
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
                out.append(f"{ROLE_INVENTORY}: agent '{name}' stands in the `agents` of roles '{row_of[name]}' "
                           f"and '{rid}' (INV-1)")
            row_of.setdefault(name, rid)
    for who, role, model, fm in _agent_roles(repo):
        name = Path(who).stem
        rid = row_of.get(name)
        if rid is None:
            out.append(f"{who}: agent '{name}' stands in no row's `agents` of {ROLE_INVENTORY}")
            continue
        row = roles[rid]
        if not isinstance(role, str):
            out.append(f"{who}: no metadata.role as a string (role '{rid}' is its row)")
        elif role != rid:
            out.append(f"{who}: metadata.role is '{role}', but agent '{name}' stands in role '{rid}'")
        if model != row["model"]:
            out.append(f"{who}: role '{rid}' takes model '{row['model']}' in {ROLE_INVENTORY}, "
                       f"agent '{name}' declares '{model}'")
        if fm.get("effort") != row.get("effort"):
            out.append(f"{who}: role '{rid}' takes effort '{row.get('effort')}' in {ROLE_INVENTORY}, "
                       f"agent '{name}' declares '{fm.get('effort')}'")
        allow = (row.get("tools") or {}).get("allow", [])
        tools = fm.get("tools")
        if allow and not isinstance(tools, list):  # no `tools:` key inherits every session tool (D-7)
            out.append(f"{who}: agent '{name}' has no `tools` list, so it inherits every tool and "
                       f"`tools.allow` is no ceiling for role '{rid}'")
        out += [f"{who}: tool '{t}' of agent '{name}' matches no `tools.allow` pattern of role '{rid}'"
                for t in (tools if isinstance(tools, list) else []) if not _tool_allowed(str(t), allow)]
    return out


def _agent_roles(repo: Path) -> list[tuple[str, str | None, str | None, dict]]:
    """(agents/<file>, metadata.role, model, frontmatter) per agent whose frontmatter reads."""
    found = []
    for p in sorted((repo / "agents").glob("*.md")):
        try:
            fm, _ = bundle_gen.agent_frontmatter(repo, p.stem)
        except ValueError:
            continue  # agent_conformance and bundle_gates report an unreadable frontmatter
        meta = fm.get("metadata")
        found.append((f"agents/{p.name}", meta.get("role") if isinstance(meta, dict) else None,
                      fm.get("model"), fm))
    return found


def role_inventory_report(repo: Path) -> list[str]:
    """Advisory notes (never failing): roles no catalogue agent declares, such as roles a spawn takes without an agent."""
    doc, errors = _role_inventory(repo)
    if not (repo / "agents").exists() or doc is None or errors:
        return []
    used = {role for _, role, _, _ in _agent_roles(repo) if isinstance(role, str)}
    return [f"{ROLE_INVENTORY}: role '{r}' is declared by no catalogue agent" for r in doc.get("roles", {}) if r not in used]


# D-9, D-45 W2: the design.md byte budget by appetite lives in a clarity-gate asset, the one source.
# HUGE has no PLAN, so it has no entry there.
DESIGN_BUDGETS_FILE = "skills/clarity-gate/assets/design-budgets.json"
DESIGN_BUDGET_EXEMPT = "openspec/changes/.design-budget-exempt"


def _appetite_paragraph(proposal: str) -> str | None:
    """The first paragraph under `## Appetite` (the way the navigator's `appetiteOf` reads it), or None."""
    parts = re.split(r"^## Appetite\s*$", proposal.replace("\r\n", "\n"), maxsplit=1, flags=re.MULTILINE)
    if len(parts) < 2:
        return None
    return re.split(r"\n\s*\n|^## ", parts[1].strip(), maxsplit=1, flags=re.MULTILINE)[0]


def _appetite_of(proposal: str, budgets: dict) -> str | None:
    """The appetite declared in the appetite paragraph: the budget keys plus HUGE, whole words only,
    the earliest in the text (the declared size comes first; "Not VERY LARGE" after it is prose),
    the longest name at the same position."""
    para = _appetite_paragraph(proposal)
    if para is None:
        return None
    names = sorted([*budgets, "HUGE"], key=len, reverse=True)
    found = [(m.start(), -len(a), a) for a in names if (m := re.search(rf"(?<![\w-]){re.escape(a)}(?![\w-])", para))]
    return min(found)[2] if found else None


def _design_budgets(repo: Path) -> tuple[dict | None, str | None]:
    """The appetite to byte-budget mapping, or None and one error line when the asset is missing or malformed."""
    if not (repo / DESIGN_BUDGETS_FILE).exists():
        return None, f"{DESIGN_BUDGETS_FILE} does not exist"
    try:
        doc = json.loads(_read(repo, DESIGN_BUDGETS_FILE))
    except ValueError as exc:
        return None, f"{DESIGN_BUDGETS_FILE} is not valid JSON ({exc})"
    if not isinstance(doc, dict) or not doc or not all(isinstance(v, int) and not isinstance(v, bool)
                                                       for v in doc.values()):
        return None, f"{DESIGN_BUDGETS_FILE} must be an object of appetite to byte budget"
    return doc, None


def design_budget(repo: Path) -> list[str]:
    """An active change's design.md stays within the byte budget of its appetite (D-9). Archived changes
    are exempt; so are the ids listed, one per line with `#` comments, in openspec/changes/.design-budget-exempt."""
    changes = repo / "openspec" / "changes"
    if not changes.exists():
        return []
    budgets, error = _design_budgets(repo)
    if budgets is None:
        return [error]
    exempt_file = repo / DESIGN_BUDGET_EXEMPT
    exempt_text = exempt_file.read_text(encoding="utf-8-sig").replace("\r\n", "\n") if exempt_file.exists() else ""
    exempt = {line.split("#")[0].strip() for line in exempt_text.splitlines()}
    out: list[str] = []
    for design in sorted(changes.glob("*/design.md")):
        cid = design.parent.name
        if cid == "archive" or cid in exempt:
            continue
        proposal = design.parent / "proposal.md"
        text = proposal.read_text(encoding="utf-8") if proposal.exists() else ""
        appetite = _appetite_of(text, budgets)
        if appetite not in budgets:
            para = (_appetite_paragraph(text) or "").strip()
            out.append(f"openspec/changes/{cid}: no budget, " + (
                "the appetite is HUGE (it has no PLAN)" if appetite else
                f"the appetite is not found in proposal.md under ## Appetite (read: {para[:60]!r})" if para else
                "no appetite paragraph under ## Appetite in proposal.md"))
            continue
        size = design.stat().st_size
        if size > budgets[appetite]:
            out.append(f"openspec/changes/{cid}/design.md: {size} bytes, over the {appetite} budget of "
                       f"{budgets[appetite]}; cut prose, or list the change in {DESIGN_BUDGET_EXEMPT}")
    return out


# ---------------------------------------------------- opencode is retired (P3, design D-3)
_OPENCODE_RE = re.compile(r"opencode|dual[- ]cli|both CLIs", re.IGNORECASE)
_OPENCODE_NOTE = "opencode-retired.md"  # the pointer every doc uses; removed before matching
_OPENCODE_MESSAGE = "opencode is retired (docs/environment/opencode-retired.md)"
_OPENCODE_ALLOWED = (
    "openspec/", "CHANGELOG.md", "docs/environment/opencode-retired.md", "docs/rules/",
    "docs/development/roadmap.html",  # generated: its archive log links the archived folders by name
    "tools/repo_lint/lint.py", "tests/test_repo_lint_negative.py",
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
        if _OPENCODE_RE.search(rel.replace(_OPENCODE_NOTE, "")):
            out.append(f"{rel}:0: {_OPENCODE_MESSAGE}")
        p = repo / rel
        if p.is_symlink() or not p.is_file():
            continue
        try:
            lines = p.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        out += [f"{rel}:{n}: {_OPENCODE_MESSAGE}" for n, line in enumerate(lines, 1)
                if _OPENCODE_RE.search(line.replace(_OPENCODE_NOTE, ""))]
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
        external = [n for item in cells[2].split(";") for n in _BACKTICKED.findall(_BEFORE_COLON.match(item).group())]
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
        entries = [d for d in yaml.safe_load(path.read_text(encoding="utf-8")) or [] if isinstance(d, dict)]
    registered = {n for d in entries if isinstance(d.get("skills"), list) for n in d["skills"]}
    owner = {n: d["bundle"] for d in entries if d.get("bundle") and isinstance(d.get("skills"), list)
             for n in d["skills"]}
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
            external.update(x.rsplit(":", 1)[-1] for x in outside)  # `plugin:skill` is the register's `skill`
            out += [f"{prefix} {rel} row {n} names '{x}', which is not a skill or agent"
                    for x in names if x not in skills and not (repo / "agents" / f"{x}.md").is_file()]
            for x in outside:
                bare = x.rsplit(":", 1)[-1]
                if bare not in registered:
                    out.append(f"{prefix} {rel} row {n} names '{x}', which is not registered")
                elif bare in owner and owner[bare] != ref.stem:
                    out.append(f"{prefix} {rel} row {n} names '{x}', which belongs to bundle '{owner[bare]}'")
    home = {s: b for b, members in _bundle_membership(repo).items() for s in members}
    for s in sorted(skills - mine - {_ORCH_SKILL}):
        file = f"; add it to {SKILLS_DIR}/{_ORCH_SKILL}/references/{home[s]}.md" if s in home else ""
        out.append(f"{prefix} skills/{s} is in no row{file}")
    out += [f"{prefix} '{x}' is registered and in no row" for x in sorted(set(owner) - external)]
    return out


ALL_CHECKS = (
    missing_skill_dirs, wip_isolation, frontmatter_present_errors,
    frontmatter_errors, frontmatter_strict_yaml, frontmatter_keys, description_too_long, description_angle_brackets,
    skill_invocation, procedure_preload, description_caps,
    name_mismatch, expected_bundle_membership,
    agent_bundle_membership,
    broken_links, skill_too_long, orphan_agent_references,
    boundary_section_present, agent_skill_alignment, agent_conformance, agent_persona, workflow_lead,
    workflow_criteria, groomed_spec_purpose,
    agents_canonical_invariant, hooks_inventory_shape, mod_bindings_match, body_agnosticism,
    bundle_gates, facets_declared, bundle_requirements, doc_register_complete, use_case_catalogue,
    cross_skill_paths, use_case_coverage, use_case_changes_registered, dependencies_register,
    top_level_folders, quality_files, prose_budget, reference_pointers, activity_tools_table,
    binding_size, role_inventory, design_budget, opencode_retired, orchestration_coverage,
)

# The method checks (skill-crafting-method DEC-6, H-6): they hold in any catalogue repo with a
# `skills/` directory. The rest of ALL_CHECKS guards skillery's own tree and distribution.
METHOD_CHECKS = (
    frontmatter_present_errors, frontmatter_errors, frontmatter_strict_yaml, name_mismatch,
    skill_too_long, boundary_section_present, frontmatter_keys, description_too_long, description_angle_brackets,
    body_agnosticism, prose_budget, reference_pointers,
)


def _print_trigger_notes(repo: Path) -> None:
    for label, notes in (
        ("trigger-probe (Q4.2=B)", trigger_probe_report(repo)),
        ("ownership-tripwire (Q5.2=B)", ownership_claim_report(repo)),
        ("reciprocal-Related (DEC-12 advisory)", reciprocal_related_report(repo)),
        ("lean body target", skill_size_report(repo)),
        ("role-inventory roles without an agent", role_inventory_report(repo)),
    ):
        if notes:
            print(f"\n(assist) {len(notes)} {label} note(s) — non-blocking:")
            for n in notes:
                print(f"  ? {n}")


# -------------------------------------------------------------- entrypoint
def main(argv: list[str] | None = None) -> int:
    args = list(argv or [])
    fix = "--fix" in args
    args = [a for a in args if a != "--fix"]
    repo = Path(args[0]) if args else Path(__file__).resolve().parents[2]
    if fix:
        for f in normalize_spec_links(repo):
            print(f"fixed spec link: {f}")
    problems: list[str] = []
    for check in ALL_CHECKS:
        for p in check(repo):
            problems.append(f"{check.__name__}: {p}")
    if problems:
        print(f"FAIL — {len(problems)} problem(s):")
        for p in problems:
            print(f"  - {p}")
        candidates = duplicate_fact_candidates(repo)
        if candidates:
            print(f"\n(assist) {len(candidates)} duplicate-fact candidate(s) for manual G-DUP review:")
            for c in candidates:
                print(f"  ? {c}")
        _print_trigger_notes(repo)
        return 1
    print("OK — repository self-consistent.")
    _print_trigger_notes(repo)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
