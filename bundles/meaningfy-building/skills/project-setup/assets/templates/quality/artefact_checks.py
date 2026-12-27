#!/usr/bin/env python3
"""List the checks of the artefact lane. Standard library only.

    python3 scripts/quality/artefact_checks.py REGISTRY TIERS TARGET...

Prints, on one line and in the given order, the TARGETs whose row of TIERS a row of REGISTRY cites in
`checks`; `make check-artefacts` runs them. Prints nothing when there is none, or when the project has
no architecture/ folder.
Exit codes: 0 the list is made, 2 it cannot be (one line on stderr): the folder has no registry, a
file cannot be read, or a cited id has no `make` row in TIERS.
"""

import csv
import sys
from pathlib import Path

PREFIX = "artefact-checks"
MAKE = "make"  # the kind of a TIERS row that names a make target
MIN_ARGUMENTS = 2  # REGISTRY and TIERS


class SetupError(Exception):
    """The list cannot be made: the message is the one line printed."""


def lane(registry: Path, tiers: Path, targets: list[str]) -> list[str]:
    """The targets to run. REGISTRY is <architecture>/modules/architecture/examples/artefacts.csv."""
    if not registry.parents[3].is_dir():
        return []
    try:
        with registry.open(encoding="utf-8-sig", newline="") as handle:
            cited = {
                identifier for row in csv.DictReader(handle) for identifier in row["checks"].split()
            }
        rows = [
            line.split("\t")
            for line in tiers.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")
        ]
        target_of = {row[0]: row[2] for row in rows if row[1] == MAKE}
    except (OSError, UnicodeDecodeError, KeyError, IndexError, AttributeError) as error:
        raise SetupError(f"cannot read {registry} or {tiers}: {error!r}") from error
    unknown = sorted(cited - set(target_of))
    if unknown:
        raise SetupError(f"{registry}: no `make` row in {tiers} for: {', '.join(unknown)}")
    wanted = {target_of[identifier] for identifier in cited}
    return [target for target in targets if target in wanted]


def main(argv: list[str]) -> int:
    if len(argv) < MIN_ARGUMENTS:
        print(f"{PREFIX}: usage: artefact_checks.py REGISTRY TIERS TARGET...", file=sys.stderr)
        return 2
    try:
        found = lane(Path(argv[0]), Path(argv[1]), argv[2:])
    except SetupError as error:
        print(f"{PREFIX}: {error}", file=sys.stderr)
        return 2
    if found:
        print(*found)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
