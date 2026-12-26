"""Retired-name checks and the single source of a record: the two retired-name checks are
`(repo: Path) -> list[str]`, [] when clean; `record_single_source` returns a `CheckResult`."""

from __future__ import annotations

import csv
import fnmatch
import re
import subprocess
from collections.abc import Iterator
from pathlib import Path

from tools.repo_lint.contract import CheckResult, Finding
from tools.repo_lint.reading import (
    _ADOC_SUFFIX,
    _DOCS_DIR,
    _DOCS_SKIP_DIRS,
    _FENCE,
    _HEADING,
    _INSTALLED_FOLDERS,
    _PAGES_DIR,
    _PYCACHE,
    _TEMPLATE_SUFFIX,
    _adoc_prose,
    _iter_text_files,
)
from tools.roadmap import derive as roadmap_derive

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
    "tools/repo_lint/checks/retired.py",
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
