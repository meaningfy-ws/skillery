"""Contract checks over a repository's own registry (design D-4): each reads `<repo>/tools/repo_lint/registry.yaml`."""
from __future__ import annotations

from pathlib import Path

import yaml

from tools.repo_lint.contract import CheckResult, Finding

REGISTRY_REL = "tools/repo_lint/registry.yaml"
CATALOGUE_REL = "skills/guardrails/assets/requirements.yaml"


class CatalogueError(Exception):
    """The catalogue cannot be read in its assumed shape (A-1)."""


def requirement_ids(repo: Path) -> set[str]:
    """Ids of `requirements:` in the catalogue: a list of mappings with `id` (A-1). Raises CatalogueError."""
    try:
        data = yaml.safe_load((Path(repo) / CATALOGUE_REL).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise CatalogueError(f"cannot read {CATALOGUE_REL}: {exc}") from exc
    entries = data.get("requirements") if isinstance(data, dict) else None
    if not isinstance(entries, list) or not all(isinstance(e, dict) and isinstance(e.get("id"), str) for e in entries):
        raise CatalogueError(f"{CATALOGUE_REL} needs a `requirements:` list of mappings with an `id`")
    return {e["id"] for e in entries}


def _registry_rows(repo: Path) -> list[dict]:
    """Raw rows of the tree's registry; none when it is absent or unusable (the runner reports that)."""
    try:
        data = yaml.safe_load((Path(repo) / REGISTRY_REL).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        return []
    rows = data.get("checks") if isinstance(data, dict) else None
    return [r for r in rows if isinstance(r, dict)] if isinstance(rows, list) else []


def check_cites_requirement(repo: Path) -> CheckResult:
    """LI-2: every registry row's `requirement` is in the catalogue."""
    rows = _registry_rows(repo)
    if not rows:
        return CheckResult()
    try:
        known = requirement_ids(repo)
    except CatalogueError as exc:
        fix = f"restore {CATALOGUE_REL} as a `requirements:` list with an `id` each"
        return CheckResult([Finding(CATALOGUE_REL, None, str(exc), fix)])
    findings: list[Finding] = []
    for row in rows:
        row_id, req = row.get("id"), row.get("requirement")
        if not req:
            fix = f"add `requirement: <id>` from {CATALOGUE_REL} to row {row_id}"
            findings.append(Finding(REGISTRY_REL, None, f"row {row_id} has no `requirement`", fix))
        elif req not in known:
            fix = f"cite an id of {CATALOGUE_REL}, or add {req} there first"
            findings.append(Finding(REGISTRY_REL, None, f"row {row_id} cites {req}, which is not in the catalogue", fix))
    return CheckResult(findings)
