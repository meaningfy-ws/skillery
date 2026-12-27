"""Contract checks over a repository's own registry (design D-4): each reads `<repo>/tools/repo_lint/registry.yaml`."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import yaml

from tools.repo_lint.contract import ADVISORY, LEVELS, CheckResult, Finding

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
    if not isinstance(entries, list) or not all(
        isinstance(e, dict) and isinstance(e.get("id"), str) for e in entries
    ):
        raise CatalogueError(
            f"{CATALOGUE_REL} needs a `requirements:` list of mappings with an `id`"
        )
    return {e["id"] for e in entries}


def _registry_rows(repo: Path) -> list[dict[str, object]]:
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
            findings.append(
                Finding(
                    REGISTRY_REL,
                    None,
                    f"row {row_id} cites {req}, which is not in the catalogue",
                    fix,
                )
            )
    return CheckResult(findings)


FIXTURES_REL = "tests/lint_fixtures"


def check_has_fixture(repo: Path) -> CheckResult:
    """LI-3: every registry row has `tests/lint_fixtures/<id>.yaml`, parsing, with a `pass` and a `fail` tree."""
    findings: list[Finding] = []
    for row in _registry_rows(repo):
        row_id = row.get("id")
        rel = f"{FIXTURES_REL}/{row_id}.yaml"
        path = Path(repo) / rel
        fix = f"write {rel} with a `pass` tree and a `fail` tree with `expect` entries"
        if not path.is_file():
            findings.append(Finding(rel, None, f"row {row_id} has no fixture", fix))
            continue
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError):
            findings.append(
                Finding(
                    rel, None, f"row {row_id}: fixture does not parse", f"make {rel} valid YAML"
                )
            )
            continue
        if not (
            isinstance(data, dict)
            and isinstance(data.get("pass"), dict)
            and isinstance(data.get("fail"), dict)
        ):
            findings.append(
                Finding(rel, None, f"row {row_id}: fixture lacks a `pass` or a `fail` tree", fix)
            )
    return CheckResult(findings)


def _is_iso_date(value: object) -> bool:
    if isinstance(value, date):  # YAML reads an unquoted 2027-01-31 as a date
        return True
    try:
        return isinstance(value, str) and date.fromisoformat(value) is not None
    except ValueError:
        return False


def check_declares_level(repo: Path) -> CheckResult:
    """LI-4: every row's level is valid; an advisory row names an `owner` and an ISO `due`."""
    findings: list[Finding] = []
    for row in _registry_rows(repo):
        row_id, level = row.get("id"), row.get("level")
        if level not in LEVELS:
            msg = (
                f"row {row_id} has level {level!r}"
                if level is not None
                else f"row {row_id} has no valid level"
            )
            fix = f"set `level:` of row {row_id} to one of {', '.join(LEVELS)}"
            findings.append(Finding(REGISTRY_REL, None, msg, fix))
            continue
        if level != ADVISORY:
            continue
        if not row.get("owner"):
            fix = f"add `owner: <name>` to row {row_id}"
            findings.append(
                Finding(REGISTRY_REL, None, f"row {row_id} is advisory without `owner`", fix)
            )
        if row.get("due") is None:
            fix = f"add `due: YYYY-MM-DD` to row {row_id}"
            findings.append(
                Finding(REGISTRY_REL, None, f"row {row_id} is advisory without `due`", fix)
            )
        elif not _is_iso_date(row["due"]):
            fix = f"set `due:` of row {row_id} to YYYY-MM-DD"
            findings.append(
                Finding(
                    REGISTRY_REL,
                    None,
                    f"row {row_id} has `due` {str(row['due'])!r}, not an ISO date",
                    fix,
                )
            )
    return CheckResult(findings)
