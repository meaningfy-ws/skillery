#!/usr/bin/env python3
"""Make the planned records of an archived change present: the archive step.

    python3 scripts/quality/flip_records.py CHANGE TABLES_DIR CHANGES_DIR

In every `*.csv` directly in TABLES_DIR, each row planned with `realised_by` equal to CHANGE replaces
the present row of its id, or, with none, becomes present. Every other line keeps its bytes, and no
cell is run. All tables are read before any is written. Prints one line per row; a second run prints
nothing. Exit codes: 0 done, 2 one line on stderr: refused or unreadable, nothing written; or a table
that cannot be written, the tables printed before it done.
"""

import csv
import io
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

PREFIX = "records-flip"
BOM = "\ufeff"
PRESENT = "present"
PLANNED = "planned"
ARGUMENTS = 4  # the script's name and its three arguments


class RefusedError(Exception):
    """The step cannot run: the message is the one line printed."""


Refused = RefusedError  # the name before the rename, kept for callers


def archived(change: str, changes: Path) -> bool:
    """A change is archived when no open folder carries its id and a dated archive folder does."""
    name = re.compile(rf"\d{{4}}-\d{{2}}-\d{{2}}-{re.escape(change)}")
    archive = changes / "archive"
    return (
        not (changes / change).exists()
        and archive.is_dir()
        and any(folder.is_dir() and name.fullmatch(folder.name) for folder in archive.iterdir())
    )


def read_records(path: Path) -> tuple[str, list[tuple[list[str], str]]]:
    """One table as (byte order mark, records); a record is (cells, the text of its lines)."""
    try:
        text = path.read_bytes().decode("utf-8")
        mark = BOM if text.startswith(BOM) else ""
        lines = io.StringIO(text[len(mark) :], newline="").readlines()
        reader = csv.reader(lines)
        records = []
        start = 0
        for cells in reader:
            records.append((cells, "".join(lines[start : reader.line_num])))
            start = reader.line_num
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        raise RefusedError(f"{path}: cannot parse") from error
    return mark, records


def render(cells: list[str], replaced: str) -> str:
    """The cells as one record, ending as the record it takes the place of ends."""
    buffer = io.StringIO()
    # "\r\n" makes the writer quote a cell holding either character; it is then cut off
    csv.writer(buffer, lineterminator="\r\n").writerow(cells)
    return buffer.getvalue()[:-2] + replaced[len(replaced.rstrip("\r\n")) :]


def flip(
    name: str, records: list[tuple[list[str], str]], change: str
) -> tuple[list[str], list[str]]:
    """One table: (the text of each record to keep, the lines to print)."""
    texts = [text for _, text in records]
    header = records[0][0] if records else []
    if not {"id", "status", "realised_by"} <= set(header):
        return texts, []
    for number, cell in enumerate(header):
        if cell in header[:number]:
            raise RefusedError(f"{name}: {cell}: repeated header cell")
    rows = [dict(zip(header, cells, strict=False)) for cells, _ in records]
    present, other = {}, {}  # id -> record number
    for number, row in enumerate(rows[1:], start=1):
        if not row.get("id"):
            continue
        seen = present if row.get("status") == PRESENT else other
        if row["id"] in seen:
            raise RefusedError(f"{name}: {row['id']}: duplicate id")
        seen[row["id"]] = number
    report = []
    for record, number in other.items():
        row = rows[number]
        if row.get("status") != PLANNED or row.get("realised_by") != change:
            continue
        cells = list(records[number][0])
        cells[header.index("status")] = "present"
        place = present.get(record, number)
        texts[place] = render(cells, records[place][1])
        line = f"{name}: {record}: planned -> present"
        if place != number:
            texts[number] = ""
            line += ", replaces present"
        report.append(line)
    return texts, report


def write(path: Path, text: str) -> None:
    """Replace the table in one move, its permissions kept."""
    handle, temporary = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(handle, "wb") as out:
            out.write(text.encode("utf-8"))
        shutil.copymode(path, temporary)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def run(change: str, tables: Path, changes: Path) -> None:
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", change):
        raise RefusedError(f"{PREFIX}: CHANGE=<id> is required")
    if not archived(change, changes):
        raise RefusedError(f"{PREFIX}: {change} is not archived")
    changed = []
    for path in sorted(tables.glob("*.csv")):
        mark, records = read_records(path)
        texts, report = flip(path.name, records, change)
        if report:
            changed.append((path, mark + "".join(texts), report))
    for path, text, report in changed:
        try:
            write(path, text)
        except OSError as error:
            raise RefusedError(
                f"{path}: cannot write: {error.strerror}; running it again is safe"
            ) from error
        print("\n".join(report))


def main(argv: list[str]) -> int:
    if len(argv) != ARGUMENTS:
        print(f"usage: {Path(argv[0]).name} CHANGE TABLES_DIR CHANGES_DIR", file=sys.stderr)
        return 2
    try:
        run(argv[1], Path(argv[2]), Path(argv[3]))
    except RefusedError as error:
        print(error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
