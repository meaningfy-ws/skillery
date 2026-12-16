"""Shape checks of the active changes (lean-shaping-planning D-1, D-2)."""
from __future__ import annotations

import json
from pathlib import Path

from tools.repo_lint import lint
from tools.repo_lint.contract import CheckResult, Finding

CHANGE_BUDGETS_FILE = "skills/clarity-gate/assets/change-budgets.json"
LEAN_MIGRATION_PENDING = "openspec/changes/.lean-migration-pending"
_SHAPED = ("proposal.md", "design.md", "tasks.md")


def _pending(repo: Path) -> set[str]:
    """The ids listed, one per line with `#` comments, in the migration-pending list; none when it is absent."""
    path = repo / LEAN_MIGRATION_PENDING
    if not path.exists():
        return set()
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    return {line.split("#")[0].strip() for line in text.splitlines()} - {""}


def _budgets(repo: Path) -> dict | None:
    path = repo / CHANGE_BUDGETS_FILE
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    ok = isinstance(doc, dict) and doc and all(isinstance(v, int) and not isinstance(v, bool) for v in doc.values())
    return doc if ok else None


def _no_budget(appetite: str | None, proposal_text: str) -> str:
    """The reason `design_budget` gives for a change with no usable appetite."""
    para = (lint._appetite_paragraph(proposal_text) or "").strip()
    return ("the appetite is HUGE (it has no PLAN)" if appetite else
            f"the appetite is not found in proposal.md under ## Appetite (read: {para[:60]!r})" if para else
            "no appetite paragraph under ## Appetite in proposal.md")


def change_budget(repo: Path) -> CheckResult:
    """D-1: proposal.md + design.md + tasks.md of each active change, in bytes, stay within the budget of its
    appetite. HUGE has no PLAN. Archived changes and ids in the migration-pending list are skipped (D-2)."""
    result = CheckResult()
    changes = repo / "openspec" / "changes"
    if not changes.exists():
        return result
    budgets = _budgets(repo)
    if budgets is None:
        result.findings.append(Finding(CHANGE_BUDGETS_FILE, None, f"{CHANGE_BUDGETS_FILE} is missing or malformed",
                                       "restore the appetite to byte-budget object"))
        return result
    skip = _pending(repo) | {"archive"}
    for folder in sorted(p for p in changes.iterdir() if p.is_dir() and p.name not in skip):
        cid, where = folder.name, f"openspec/changes/{folder.name}"
        proposal = folder / "proposal.md"
        if not proposal.exists():
            result.findings.append(Finding(where, None, f"{cid}: no budget, no appetite paragraph under ## Appetite "
                                           "in proposal.md", "add proposal.md with an appetite"))
            continue
        text = proposal.read_text(encoding="utf-8")
        appetite = lint._appetite_of(text, budgets)
        if appetite == "HUGE":
            if (folder / "design.md").exists() or (folder / "tasks.md").exists():
                result.findings.append(Finding(where, None, f"{cid}: HUGE has no PLAN; split it",
                                               "split the change, or delete design.md and tasks.md"))
        elif appetite not in budgets:
            result.findings.append(Finding(where, None, f"{cid}: no budget, {_no_budget(appetite, text)}",
                                           "declare one appetite under ## Appetite in proposal.md"))
        else:
            size = sum((folder / n).stat().st_size for n in _SHAPED if (folder / n).exists())
            if size > budgets[appetite]:
                result.findings.append(Finding(
                    where, None, f"{cid}: {size} bytes in proposal+design+tasks, over the {appetite} budget of "
                    f"{budgets[appetite]}", "cut history and duplicates first, else re-shape with the owner"))
    return result
