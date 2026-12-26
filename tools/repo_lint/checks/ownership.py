"""Ownership checks: orphans, duplicate facts, the Boundary and Related sections, paths across
skills, and the skills an agent lists. Each check is `(repo: Path) -> list[str]`, [] when clean."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote

import yaml

from tools.repo_lint.reading import (
    _DELEGATES,
    _MD_LINK,
    _NAMESPACE_MARK,
    _PAGES_DIR,
    ALL_AGENT_NAMES,
    EXTERNAL_SKILLS,
    _agent_skill_lists,
    _is_frozen,
    _iter_text_files,
    _skill_dirs,
    _skill_md,
    _skill_paths,
)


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
