"""The read layer of the repository lint: the constants and the readers that the check modules
share. It imports neither `lint` nor a check module; `lint` re-exports every name held here."""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path

import yaml

from tools.bundle_gen import gen as bundle_gen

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
    "team-lead",
    "release-manager",
    "technical-writer",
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


def _own_plugins(repo: Path) -> dict[str, set[str]]:
    """Our own plugins of another marketplace, name -> skills: the `plugin` entries of
    dependencies.yaml whose provenance is Meaningfy. A bundle that moved there keeps its external
    skills, its routing rows and its agents' roles here."""
    path = repo / "dependencies.yaml"
    entries = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else None
    return {
        str(d.get("name")): set(d.get("skills") or [])
        for d in (entries if isinstance(entries, list) else [])
        if isinstance(d, dict) and (d.get("kind"), d.get("provenance")) == ("plugin", "Meaningfy")
    }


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


# ------------------------------------- shared by two check modules (D-7), in the order of lint.py
_INSTALLED_FOLDERS = ("node_modules",)  # npm ci (make install), git-ignored like .venv


def _bundle_membership(repo: Path) -> dict[str, set[str]]:
    """Bundle name -> set of skill names, read from bundles.yaml (the truth)."""
    return {b["name"]: set(b["skills"]) for b in _bundle_list(repo) or []}


def _primary_skill(fm: bundle_gen.AgentFrontmatter) -> str | None:
    """An agent's primary skill: the first `skills:` entry that is neither namespaced nor external
    (agent-authoring-standard D-4)."""
    skills = fm.get("skills")
    listed = skills if isinstance(skills, list) else []
    return next(
        (str(s) for s in listed if _NAMESPACE_MARK not in str(s) and str(s) not in EXTERNAL_SKILLS),
        None,
    )


# A verbatim or comment block, up to the same delimiter; or one comment line.
_ADOC_VERBATIM = re.compile(
    r"^(-{4,}|\.{4,}|\+{4,}|/{4,}|`{3})[^\n]*?$.*?^\1[ \t]*$|^//[^\n]*$", re.MULTILINE | re.DOTALL
)


def _adoc_prose(text: str) -> str:
    """An AsciiDoc page without its verbatim blocks and comments; the line numbers are kept."""
    return _ADOC_VERBATIM.sub(lambda m: "\n" * m[0].count("\n"), text)


def _body(text: str) -> str:
    """SKILL.md without its frontmatter: size budgets apply to the body (agentskills.io)."""
    m = _FRONTMATTER.match(text)
    return text[m.end() :] if m else text


_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
_HEADING = re.compile(r"^\s{0,3}#{1,6}\s+(.*?)\s*#*\s*$")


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


# The guards around /openspec-* keep paths (skills/openspec-x/, openspec-runbook.md) out.
_CLI_ISM = re.compile(r"/opsx:|\.claude/|(?<![\w./-])/openspec-[a-z-]+(?![\w/-]|\.\w)")
ROLE_INVENTORY = bundle_gen.ROLE_INVENTORY
