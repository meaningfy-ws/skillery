#!/usr/bin/env python3
"""Check that the quality profile is honoured. Standard library only (Python 3.11).

    python3 scripts/quality/check_profile.py [root]

Reads quality-profile.toml, scripts/quality/assurance-tiers.tsv and the Makefile under `root`
(default: the current folder). Fails when a check enforced at its effective level (the override's
level, else the tier's) is a `make` row whose target is not in CHECKS, when check-all does not run
CHECKS, when a key of scripts/quality/assurance-limits.tsv is below its floor for an enforced id,
or when an override lowers a level without a decision id. Raising a level never fails.
Prints `file:line: id: reason` per finding, sorted. Exit codes: 0 clean, 1 a finding, 2 cannot read.
"""

import re
import sys
from pathlib import Path

try:
    import tomllib
except ImportError:
    print("needs Python 3.11", file=sys.stderr)
    sys.exit(2)

RANK = {"off": 0, "advisory": 1, "enforced": 2}
TIER_COLUMN = {"script": 3, "standard": 4, "critical": 5}
ASSIGN = re.compile(r"^CHECKS\s*(?::=|\+=|=)(.*)$")
REGISTRY_FIELDS = 7
LIMIT_FIELDS = 5
OVERRIDE_HEADER = "[[override]]"
REFERENCE = "$("
CHECKS_REFERENCE = "$(CHECKS)"
ENFORCED = "enforced"
MAKE = "make"
NO_SECTION = "-"


class UnreadableError(Exception):
    """An input cannot be read; the message is one line naming file and line."""


Unreadable = UnreadableError  # the name before the rename, kept for check_setup.py


def read_lines(path):
    try:
        return Path(path).read_text(encoding="utf-8").splitlines()
    except (OSError, ValueError) as error:
        raise UnreadableError(f"{path}:1: profile: cannot read ({error})") from error


def registry(path):
    rows = {}
    for number, line in enumerate(read_lines(path), start=1):
        if line.strip() and not line.startswith("#"):
            fields = line.split("\t")
            if len(fields) != REGISTRY_FIELDS:
                raise UnreadableError(
                    f"{path}:{number}: registry: expected 7 fields, got {len(fields)}"
                )
            if any(level not in RANK for level in fields[3:6]):
                raise UnreadableError(
                    f"{path}:{number}: registry: a level is not off, advisory or enforced"
                )
            rows[fields[0]] = fields
    return rows


def profile(path):
    lines = read_lines(path)
    try:
        data = tomllib.loads("\n".join(lines))
    except tomllib.TOMLDecodeError as error:
        raise UnreadableError(f"{path}:1: profile: malformed ({error})") from error
    overrides = data.get("override", [])
    if not isinstance(overrides, list) or not all(isinstance(item, dict) for item in overrides):
        raise UnreadableError(f"{path}:1: profile: override must be a list of [[override]] tables")
    headers = [n for n, line in enumerate(lines, start=1) if line.strip() == OVERRIDE_HEADER]
    return data, headers


def checks_of(path):
    """Return (line of the first CHECKS assignment or 1, set of targets, line of check-all or 1,
    whether check-all's recipe names $(CHECKS))."""
    lines = read_lines(path)
    first, targets, runs, all_line = 1, set(), False, 1
    number = 0
    while number < len(lines):
        found = ASSIGN.match(lines[number])
        if found:
            if not targets:
                first = number + 1
            text = found.group(1)
            while text.rstrip().endswith("\\") and number + 1 < len(lines):
                number += 1
                text = text.rstrip()[:-1] + " " + lines[number]
            if REFERENCE in text:
                raise UnreadableError(
                    f"{path}:{number + 1}: profile: cannot read CHECKS (it holds a $( reference)"
                )
            targets.update(text.replace("\\", " ").split())
        elif lines[number].startswith("check-all:"):
            all_line = number + 1
            probe = number + 1
            while probe < len(lines) and lines[probe].startswith(("\t", " ")):
                runs = runs or CHECKS_REFERENCE in lines[probe]
                probe += 1
        number += 1
    return first, targets, all_line, runs


def limits(path):
    rows = []
    for number, line in enumerate(read_lines(path), start=1):
        if line.strip() and not line.startswith("#"):
            fields = line.split("\t")
            if len(fields) != LIMIT_FIELDS:
                raise UnreadableError(
                    f"{path}:{number}: limits: expected 5 fields, got {len(fields)}"
                )
            rows.append(fields)
    return rows


def holds(value, floor):
    if floor.isdigit():
        return value.isdigit() and int(value) >= int(floor)
    return value.casefold() == floor.casefold()


def ini_values(lines, section, key):
    """Return [(line, value)] of `key` in each section `section` names (`*` ends a glob)."""
    found, current = [], None
    for number, line in enumerate(lines, start=1):
        text = line.strip()
        if text.startswith("[") and text.endswith("]"):
            name = text[1:-1]
            current = name.startswith(section[:-1]) if section.endswith("*") else name == section
        elif current and (match := re.match(rf"{re.escape(key)}\s*[=:]\s*(.*)$", text)):
            found.append((number, match.group(1).strip()))
    return found


def makefile_value(lines, key):
    for number, line in enumerate(lines, start=1):
        if match := re.search(rf"(?<![\w-]){re.escape(key)}=(\S+)", line):
            return [(number, match.group(1))]
    return []


def limit_findings(root, rows, levels):
    found = []
    for id_, file, section, key, floor in rows:
        if levels.get(id_) != ENFORCED:
            continue
        path = root / file
        lines = read_lines(path) if path.exists() or path.is_symlink() else []
        values = (
            makefile_value(lines, key) if section == NO_SECTION else ini_values(lines, section, key)
        )
        if any(holds(value, floor) for _, value in values):
            continue
        line, value = values[0] if values else (1, "missing")
        found.append(f"{file}:{line}: {id_}: {key} is {value}, the floor is {floor}")
    return found


def problems(root):
    root = Path(root)
    rows = registry(root / "scripts/quality/assurance-tiers.tsv")
    data, headers = profile(root / "quality-profile.toml")
    if data.get("tier") not in TIER_COLUMN:
        raise UnreadableError("quality-profile.toml:1: tier: not script, standard or critical")
    column = TIER_COLUMN[data["tier"]]
    levels = {id_: row[column] for id_, row in rows.items()}
    sources = dict.fromkeys(rows, data["tier"])
    found = []
    for index, override in enumerate(data.get("override", [])):
        id_, level = override.get("check"), override.get("level")
        line = headers[index] if index < len(headers) else 1
        if id_ not in rows or level not in RANK:
            raise UnreadableError(f"quality-profile.toml:{line}: {id_}: unknown check id or level")
        if RANK[level] < RANK[levels[id_]] and not override.get("decision"):
            found.append(f"quality-profile.toml:{line}: {id_}: lowered without a decision id")
        levels[id_], sources[id_] = level, "override"
    first, targets, all_line, runs = checks_of(root / "Makefile")
    for id_, row in rows.items():
        if row[1] == MAKE and levels[id_] == ENFORCED and row[2] not in targets:
            found.append(
                f"Makefile:{first}: {id_}: {row[2]} is enforced ({sources[id_]}) but not in CHECKS"
            )
    found += limit_findings(root, limits(root / "scripts/quality/assurance-limits.tsv"), levels)
    if not runs:
        found.append(f"Makefile:{all_line}: profile: check-all does not run CHECKS")
    return sorted(found)


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    try:
        found = problems(args[0] if args else ".")
    except UnreadableError as error:
        print(error, file=sys.stderr)
        return 2
    if found:
        print("\n".join(found))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
