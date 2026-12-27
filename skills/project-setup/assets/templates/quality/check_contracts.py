#!/usr/bin/env python3
"""Check the import contracts of .importlinter. Standard library only.

    python3 scripts/quality/check_contracts.py [path]

Fails when no `layers` contract has `exhaustive = true` with the root package among its
`containers`, or when an entry of `ignore_imports` or `exhaustive_ignores` has no comment line
directly above it that names a decision (DEC-n, D-n or ADR-n). Each entry needs its own comment;
an inline comment does not count. Prints `file:line: entry: reason` per failure.
Exit codes: 0 clean, 1 a failure, 2 the file cannot be read.
"""

import re
import sys
from pathlib import Path

DEFAULT_PATH = ".importlinter"
DECISION = re.compile(r"\b(DEC|D|ADR)-\d+\b")
GUARDED_KEYS = ("ignore_imports", "exhaustive_ignores")
SECTION = re.compile(r"\[([^\]]+)\]")
KEY = re.compile(r"([A-Za-z_][\w.-]*)\s*[=:](.*)")
SECOND_LINE = 2  # the first line number that has a line above it


def is_comment(line):
    return line.lstrip().startswith((";", "#"))


def parse(lines):
    """Return (sections, entries): sections maps a section name to {key: [values]}; entries lists
    (line number, key, value) for each guarded entry, in file order."""
    sections, entries = {}, []
    section = key = None
    for number, line in enumerate(lines, start=1):
        if not line.strip() or is_comment(line):
            continue
        if not line[0].isspace() and (found := SECTION.fullmatch(line.strip())):
            section, key = found.group(1), None
            sections[section] = {}
            continue
        if section is None:
            continue
        indented = line[0].isspace()
        if not indented and (found := KEY.match(line)):
            key, value = found.group(1), found.group(2).strip()
            sections[section][key] = []
        elif indented and key is not None:
            value = line.strip()
        else:
            continue
        if value:
            sections[section][key].append(value)
            if key in GUARDED_KEYS:
                entries.append((number, key, value))
    return sections, entries


def values(section, key):
    return [part for value in section.get(key, []) for part in value.split()]


def problems(path, lines):
    sections, entries = parse(lines)
    root = (sections.get("importlinter", {}).get("root_package") or [""])[0]
    exhaustive = any(
        name.startswith("importlinter:contract:")
        and values(body, "type") == ["layers"]
        and [v.lower() for v in values(body, "exhaustive")] == ["true"]
        and root
        and root in values(body, "containers")
        for name, body in sections.items()
    )
    found = (
        []
        if exhaustive
        else [
            f"{path}:1: {root or 'root_package'}: no layers contract is exhaustive over the root package"
        ]
    )
    for number, _key, value in entries:
        above = lines[number - 2] if number >= SECOND_LINE else ""
        if not (is_comment(above) and DECISION.search(above)):
            found.append(f"{path}:{number}: {value}: no decision comment on the line above")
    return found


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    path = args[0] if args else DEFAULT_PATH
    try:
        lines = Path(path).read_text(encoding="utf-8").splitlines()
    except (OSError, ValueError) as error:
        print(f"cannot read {path}: {error}", file=sys.stderr)
        return 2
    found = problems(path, lines)
    if found:
        print("\n".join(found))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
