"""Skill-file checks: frontmatter, description, size and name of each `SKILL.md`, and the skill
folders the bundles name. Each function is `(repo: Path) -> list[str]`, [] when clean."""

from __future__ import annotations

from pathlib import Path

import yaml

from tools.repo_lint.reading import (
    _FRONTMATTER,
    CLAUDE_ONLY_SKILL_KEYS,
    LEAN_BODY_TARGET,
    MAX_DESCRIPTION_CHARS,
    MAX_SKILL_LINES,
    SPEC_SKILL_KEYS,
    _body,
    _bundle_list,
    _frontmatter,
    _marketplace_skills,
    _skill_dirs,
    _skill_md,
    _skill_paths,
)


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


def skill_size_report(repo: Path) -> list[str]:
    """Advisory: SKILL.md bodies above the lean body target."""
    out: list[str] = []
    for name in _skill_dirs(repo):
        n = len(_body(_skill_md(repo, name)).encode())
        if n > LEAN_BODY_TARGET:
            out.append(f"{name}: SKILL.md body is {n} bytes (lean body target {LEAN_BODY_TARGET})")
    return out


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


def skill_too_long(repo: Path, limit: int = MAX_SKILL_LINES) -> list[str]:
    out: list[str] = []
    for name in _skill_dirs(repo):
        n = len(_body(_skill_md(repo, name)).splitlines())
        if n > limit:
            out.append(f"{name}: SKILL.md body is {n} lines (> {limit})")
    return out
