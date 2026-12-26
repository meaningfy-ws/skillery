#!/usr/bin/env python3
"""Check that the architecture page was read against the records as they now are.

    python3 scripts/quality/check_page.py ARCHITECTURE_DIR RECORD [--record READER]

With --record, a listed READER's reading of the page is written to RECORD, and nothing else. RECORD holds `read-back: <reader> · <YYYY-MM-DD>`, then `<table> sha256:<state>` per record table
with a planned or present row, sorted. No such row: silent. It judges no prose of the page. Prints one
line when the reading does not hold. Exit codes: 0 clean, 1 a failure, 2 a setup error (one line on
stderr).
"""

import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

from check_records import EXAMPLES, PAGES, TABLES, SetupError, load_rows, unlisted_readers

PREFIX = "check-page"
# cells that a reading does not depend on: the archive's flip and the row's own read-back change them
UNREAD = ("status", "realised_by", "read_by", "read_on")
HEAD = re.compile(r"read-back: (.+) · \d{4}-\d{2}-\d{2}")
ENTRY = re.compile(r"(\S+) sha256:([0-9a-f]{64})")
CHECK_ARGS = 3  # the script, ARCHITECTURE_DIR, RECORD
RECORD_ARGS = 5  # the same, then --record READER
RECORD_FLAG = "--record"
PLANNED = "planned"


def states(architecture: Path) -> dict[str, str]:
    """Each table with a planned or present row -> the state of its rows: per id, planned else present."""
    found = {}
    for name, cls in TABLES.items():
        path = architecture / EXAMPLES / name
        if not path.is_file():
            continue
        rows = {}
        # "present" sorts before "planned" here, so the planned row of an id wins
        for _, cells, _ in sorted(
            load_rows(path, cls)[1], key=lambda row: row[1].get("status") == PLANNED
        ):
            if cells.get("status") in ("present", "planned"):
                rows[cells.get("id", "")] = {
                    key: value for key, value in cells.items() if key not in UNREAD
                }
        if rows:
            canonical = json.dumps(rows, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            found[name] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return found


def read_record(path: Path) -> tuple[str, dict[str, str]] | None:
    """(reader, state per table); None when the record has another form."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as error:
        raise SetupError(f"cannot read {path}") from error
    head = HEAD.fullmatch(lines[0]) if lines else None
    entries = [ENTRY.fullmatch(line) for line in lines[1:]]
    if not head or not all(entries):
        return None
    names = [entry[1] for entry in entries]
    if names != sorted(set(names)):
        return None
    return head[1], {entry[1]: entry[2] for entry in entries}


def check(architecture: Path, record: Path) -> str | None:
    """The one failure line, or None."""
    current = states(architecture)
    if not current:
        return None
    differing = sorted(current)

    def failure(reason: str) -> str:
        return (
            f"architecture page: read-back: {reason}; a person on architecture/readers.txt reads the page "
            f'beside {", ".join(differing)}, then runs make page-read READER="<name>"'
        )

    if not (architecture / PAGES / "index.adoc").is_file():
        return failure("the page is missing")
    if not record.is_file():
        return failure("the record is missing")
    parsed = read_record(record)
    if parsed is None:
        return failure("the record is malformed")
    reader, recorded = parsed
    if unlisted_readers({"": [(1, {"read_by": reader}, 0)]}, architecture / "readers.txt"):
        return failure(f"{reader} is not on readers.txt")
    differing = sorted(
        name for name in current.keys() | recorded.keys() if current.get(name) != recorded.get(name)
    )
    return failure("the records changed since the reading") if differing else None


def record_reading(architecture: Path, record: Path, reader: str) -> str | None:
    """Write `reader`'s reading of the folder as it now is; or the one line that refuses it."""
    if not reader or unlisted_readers(
        {"": [(1, {"read_by": reader}, 0)]}, architecture / "readers.txt"
    ):
        return f'architecture page: read-back: READER "{reader}" is not on architecture/readers.txt'
    if not (architecture / PAGES / "index.adoc").is_file():
        return "architecture page: read-back: the page is missing"
    lines = [f"read-back: {reader} · {datetime.now().astimezone().date().isoformat()}"]
    lines += [f"{name} sha256:{state}" for name, state in sorted(states(architecture).items())]
    try:
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text("\n".join(lines) + "\n", encoding="utf-8")
    except OSError as error:
        raise SetupError(f"cannot write {record}") from error
    return None


def main(argv: list[str]) -> int:
    if len(argv) != CHECK_ARGS and not (len(argv) == RECORD_ARGS and argv[3] == RECORD_FLAG):
        print(
            f"usage: {Path(argv[0]).name} ARCHITECTURE_DIR RECORD [--record READER]",
            file=sys.stderr,
        )
        return 2
    try:
        architecture, record = Path(argv[1]), Path(argv[2])
        failure = (
            record_reading(architecture, record, argv[4])
            if len(argv) == RECORD_ARGS
            else check(architecture, record)
        )
    except SetupError as error:
        print(f"{PREFIX}: {error}", file=sys.stderr)
        return 2
    if failure:
        print(failure)
    return 1 if failure else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
