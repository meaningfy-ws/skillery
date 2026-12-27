#!/usr/bin/env python3
"""Check that the development style is honoured. Standard library only (Python 3.11).

    python3 scripts/quality/check_style.py [root]

Reads development-style.toml, scripts/quality/style-gate.tsv, quality-profile.toml and AGENTS.md
under `root` (default: the current folder); a repository with no record is `engineered`. Fails when
the style is unknown or is not the one the last gate entry gives, when the entries do not start at
`setup`, lack a decision id, take a transition the gate table does not hold or promote without both
approvals, when a critical repository takes a lighter style without a decision id, when AGENTS.md
names another style, when a prototype-first repository has a PLAN, and when code outside prototype/
imports from it.
Prints `file: what: reason` per finding, sorted. Exit codes: 0 clean, 1 a finding, 2 cannot read.
"""

import os
import re
import sys
from pathlib import Path

try:
    import tomllib
except ImportError:
    print("needs Python 3.11", file=sys.stderr)
    sys.exit(2)

RECORD = "development-style.toml"
GATE = "scripts/quality/style-gate.tsv"
DEFAULT_STYLE = "engineered"
APPROVALS = ("content_approved_by", "promotion_approved_by")
AGENTS_LINE = re.compile(r"^\s*-\s*\*\*Development style:\*\*\s*`?([\w-]+)", re.MULTILINE)
PY_IMPORT = re.compile(
    r"^[ \t]*(?:from[ \t]+([\w.]+)[ \t]+import[ \t]*(\([^)]*\)|[^\n#]*)|import[ \t]+([^\n#;]+))",
    re.MULTILINE,
)
JS_IMPORT = re.compile(r"""(?:\bfrom|\bimport\s*\(?|\brequire\s*\()\s*['"]([^'"\n]+)['"]""")
JS_COMMENT = re.compile(r"^\s*(?://|/\*|\*).*$", re.MULTILINE)
JS_SUFFIXES = (".js", ".ts", ".tsx")
GATE_FIELDS = 3
SETUP = "setup"
PROMOTE = "promote"
CRITICAL = "critical"
NODE_MODULES = "node_modules"
PYTHON_SUFFIX = ".py"
PROTOTYPE_FIRST = "prototype-first"


class UnreadableError(Exception):
    """An input cannot be read; the message is one line naming the file."""


Unreadable = UnreadableError  # the name before the rename


def read_text(path, errors="strict"):
    try:
        return Path(path).read_text(encoding="utf-8", errors=errors)
    except (OSError, ValueError) as error:
        raise UnreadableError(f"{path}: cannot read: {error}") from error


def read_optional(path):
    """The file's text, or None when there is no such file."""
    return read_text(path) if path.exists() or path.is_symlink() else None


def read_toml(path):
    """The file's table, or None when there is no such file."""
    text = read_optional(path)
    if text is None:
        return None
    try:
        return tomllib.loads(text)
    except tomllib.TOMLDecodeError as error:
        raise UnreadableError(f"{path}: cannot read: {error}") from error


def gate_table(path):
    """[(style, outcome, style_after)]."""
    rows = []
    for number, line in enumerate(read_text(path).splitlines(), start=1):
        if line.strip() and not line.startswith("#"):
            fields = tuple(line.split("\t"))
            if len(fields) != GATE_FIELDS:
                raise UnreadableError(
                    f"{path}: cannot read: line {number} has {len(fields)} fields, not 3"
                )
            rows.append(fields)
    return rows


def entries_of(record, path):
    entries = record.get("gate", [])
    if not isinstance(entries, list) or not all(isinstance(item, dict) for item in entries):
        raise UnreadableError(f"{path}: cannot read: gate must be a list of [[gate]] tables")
    return entries


def filled(entry, key):
    value = entry.get(key)
    return isinstance(value, str) and bool(value.strip())


def entry_findings(entries, table):
    """Findings (b), (c) and (d): the history of the record."""
    if not entries or entries[0].get("outcome") != SETUP:
        yield f"{RECORD}: gate: the first entry is not setup"
    for number, (before, entry) in enumerate(zip(entries, entries[1:], strict=False), start=2):
        what = f"{RECORD}: gate entry {number}"
        step = (before.get("to"), entry.get("outcome"), entry.get("to"))
        if not filled(entry, "decision"):
            yield f"{what}: no decision id"
        if step not in table:
            yield f"{what}: {step[1]!r} from {step[0]!r} to {step[2]!r} is not in the gate table"
        if entry.get("outcome") == PROMOTE:
            for key in APPROVALS:
                if not filled(entry, key):
                    yield f"{what}: promotion without {key}"


def record_findings(record, entries, table, tier):
    """Findings (a) to (e)."""
    style = record.get("style")
    known = {DEFAULT_STYLE} | {name for row in table for name in (row[0], row[2])}
    if style not in tuple(known):
        yield f"{RECORD}: style: unknown style {style!r}"
    elif entries and entries[-1].get("to") != style:
        yield f"{RECORD}: style: {style!r} is not what the last gate entry gives ({entries[-1].get('to')!r})"
    yield from entry_findings(entries, table)
    lighter = style in tuple(known) and style != DEFAULT_STYLE
    if tier == CRITICAL and lighter and not (entries and filled(entries[-1], "decision")):
        yield f"{RECORD}: style: {style!r} on a critical tier needs a decision id on the last entry"


def agents_findings(text, style):
    """Finding (f)."""
    for named in AGENTS_LINE.findall(text):
        if named != style:
            yield f"AGENTS.md: development style: names {named}, the record holds {style}"


def plan_findings(root):
    """Finding (g); archived changes sit one folder deeper and are not matched."""
    for plan in root.glob("openspec/changes/*/tasks.md"):
        yield (
            f"{plan.relative_to(root).as_posix()}: PLAN: a prototype-first repository plans no build "
            "before the fate decision"
        )


def python_targets(text, folder, root):
    """The paths the imports of a Python file name, relative ones from its folder."""
    for source, names, plain in PY_IMPORT.findall(text):
        for module in plain.split(","):
            if module.split():
                yield root.joinpath(*module.split()[0].split("."))
        if not source:
            continue
        module = source.lstrip(".")
        dots = len(source) - len(module)
        base = folder.joinpath(*[".."] * (dots - 1)) if dots else root
        if module:
            yield base.joinpath(*module.split("."))
        else:
            for name in names.strip("()").split(","):
                if name.split():
                    yield base / name.split()[0]


def js_targets(text, folder, root):
    """The paths the module specifiers of a script name: relative ones, or from the root."""
    for specifier in JS_IMPORT.findall(JS_COMMENT.sub("", text)):
        yield (folder if specifier.startswith(".") else root) / specifier


def walk_error(error):
    raise UnreadableError(f"{error.filename}: cannot read: {error.strerror}")


def import_findings(root):
    """Finding (h)."""
    root = Path(os.path.abspath(root))
    prototype = root / "prototype"
    if not prototype.is_dir():
        return
    for folder, folders, files in os.walk(root, onerror=walk_error):
        folder = Path(folder)
        folders[:] = [
            name
            for name in folders
            if not name.startswith(".") and name != NODE_MODULES and folder / name != prototype
        ]
        for name in files:
            path = folder / name
            targets_of = (
                python_targets
                if path.suffix == PYTHON_SUFFIX
                else js_targets
                if path.suffix in JS_SUFFIXES
                else None
            )
            if targets_of is None or not path.is_file():
                continue
            targets = targets_of(read_text(path, errors="replace"), folder, root)
            if any(Path(os.path.normpath(target)).is_relative_to(prototype) for target in targets):
                yield f"{path.relative_to(root).as_posix()}: import: resolves into prototype/"


def problems(root):
    root = Path(root)
    record = read_toml(root / RECORD)
    style, found = DEFAULT_STYLE, []
    if record is not None:
        style = record.get("style")
        profile = read_toml(root / "quality-profile.toml") or {}
        found += record_findings(
            record, entries_of(record, root / RECORD), gate_table(root / GATE), profile.get("tier")
        )
    found += agents_findings(read_optional(root / "AGENTS.md") or "", style)
    if style == PROTOTYPE_FIRST:
        found += plan_findings(root)
    found += import_findings(root)
    return sorted(found)


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    try:
        found = problems(args[0] if args else ".")
    except UnreadableError as error:
        print(" ".join(str(error).split()), file=sys.stderr)
        return 2
    if found:
        print("\n".join(found))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
