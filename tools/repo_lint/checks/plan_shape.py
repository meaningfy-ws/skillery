"""Shape checks of the active changes (lean-shaping-planning D-1, D-2)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from tools import spine_ids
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
        if not any((folder / n).exists() for n in ("design.md", "tasks.md")):
            continue  # a change still being shaped has no PLAN to budget (issue #613)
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


_FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")  # marker, then the info string (none on a closing fence)
_SPAN = re.compile(r"(`+)(?!`)(?:(?!\n[ \t]*\n).)+?(?<!`)\1(?!`)", re.DOTALL)  # may cross a line, not a blank line
_ID = re.compile(r"(?<![\w-])(?:DEC|D)-\d+\b")
_BANNER = re.compile(r"^\W*STATUS\b")
_PHRASES = (
    (re.compile(r"superseded\s+by", re.IGNORECASE), "Superseded", "'superseded by'", "rewrite the decision in place"),
    (re.compile(r"\bAmended\b|\bAs\s+delivered\b"), "Amendment", "'Amended' or 'As delivered'",
     "rewrite the text in place"),
)
_JOINERS = (", ", " and ", " to ")
_DEFINES = {"proposal.md": "DEC-", "design.md": "D-"}  # the prefix each file may define


def _wipe(text: str) -> str:
    return re.sub(r"[^\n]", " ", text)


def _blank(text: str) -> str:
    """The text with fenced code blocks and code spans replaced by spaces; line numbers and offsets survive."""
    out, fence = [], None
    for line in text.split("\n"):
        mark = _FENCE.match(line)
        if fence:
            out.append(_wipe(line))
            closes = mark and not mark.group(2).strip() and mark.group(1)[0] == fence[0] and len(mark.group(1)) >= len(fence)
            fence = None if closes else fence
        elif mark:
            out.append(_wipe(line))
            fence = mark.group(1)
        else:
            out.append(line)
    return _SPAN.sub(lambda m: _wipe(m.group()), "\n".join(out))


def _logged_ids(folder: Path) -> set[str]:
    """The ids in the second field of each line of `evidence/decisions-log.md`."""
    log = folder / "evidence" / "decisions-log.md"
    if not log.exists():
        return set()
    return spine_ids.logged_in(log.read_text(encoding="utf-8"))


def _change_names(changes: Path) -> set[str]:
    """The names of the active and archived changes, the date prefix of an archived one dropped."""
    names = {p.name for p in changes.iterdir() if p.is_dir() and p.name != "archive"}
    archive = changes / "archive"
    if archive.is_dir():
        names |= {re.sub(r"^\d{4}-\d{2}-\d{2}-", "", p.name) for p in archive.iterdir() if p.is_dir()}
    return names


def _follows_name(original: str, pos: int, names: set[str]) -> bool:
    """True when only backticks, spaces or `design` sit between a change name and the position."""
    m = re.search(r"(?<![\w-])([\w-]+)[ \t`]*(?:design[ \t`]*)?\Z", original[max(0, pos - 120):pos])
    return bool(m) and m.group(1) in names


def _unresolved(original: str, blanked: str, defined: set[str], names: set[str]):
    """Yield (line, id) of each id defined nowhere and not foreign (an id chained by `, `, ` and `, ` to ` too)."""
    prev_end, prev_foreign = -1, False
    for m in _ID.finditer(blanked):
        foreign = _follows_name(original, m.start(), names) or (
            prev_foreign and original[prev_end:m.start()] in _JOINERS)
        prev_end, prev_foreign = m.end(), foreign
        if not foreign and m.group() not in defined:
            yield blanked.count("\n", 0, m.start()) + 1, m.group()


def _marker_findings(name: str, text: str):
    """Yield (line, rule, what, fix) of each history marker in the blanked text of one shaped file; the
    phrases may wrap over a line break and are reported at the line they start."""
    for number, line in enumerate(text.split("\n"), 1):
        if _BANNER.match(line):
            yield number, "Banner", "a STATUS banner", "delete it; history lives in the git log"
        if name == "design.md" and line.startswith("## Delivery decisions"):
            yield number, "Log in design", "a '## Delivery decisions' heading", "move it to evidence/decisions-log.md"
    for pattern, rule, what, fix in _PHRASES:
        for m in pattern.finditer(text):
            yield text.count("\n", 0, m.start()) + 1, rule, what, fix


def plan_lint(repo: Path) -> CheckResult:
    """D-3: the shaped files of each active change hold no history marker and no id defined nowhere in the
    change. Ids in the migration-pending list are skipped (D-2)."""
    result = CheckResult()
    changes = repo / "openspec" / "changes"
    if not changes.exists():
        return result
    all_names = _change_names(changes)
    skip = _pending(repo) | {"archive"}
    for folder in sorted(p for p in changes.iterdir() if p.is_dir() and p.name not in skip):
        names = all_names - {folder.name}  # the change's own name makes no id foreign
        files = {n: (folder / n).read_text(encoding="utf-8") for n in _SHAPED if (folder / n).exists()}
        blanked = {n: _blank(t) for n, t in files.items()}
        defined = _logged_ids(folder)
        for name, prefix in _DEFINES.items():
            if name in blanked:
                defined.update(i for i in spine_ids.defined_in(blanked[name]) if i.startswith(prefix))
        for name, text in blanked.items():
            where = f"openspec/changes/{folder.name}/{name}"
            found = list(_marker_findings(name, text)) + [
                (n, "Unresolved id", f"{i} is defined nowhere in the change",
                 "define it, drop it, or name the change that owns it")
                for n, i in _unresolved(files[name], text, defined, names)]
            result.findings.extend(Finding(where, n, f"{rule}: {what}", fix) for n, rule, what, fix in found)
    return result
