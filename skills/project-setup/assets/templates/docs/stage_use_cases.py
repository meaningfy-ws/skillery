"""Stage the use case files as pages of the docs site.

Run by the Antora collector (docs/antora.yml) as
``python3 docs/stage_use_cases.py <use-cases.csv> <repo root> <out>``: each distinct ``file`` of
the table becomes one page under ``<out>``, listed in ``nav-use-cases.adoc``. ``<out>`` is recreated.
Exit 0; 1 on a bad table, a linked use case file or an ``<out>`` that is linked or outside the repository;
2 on an unreadable input or a failed write.
"""

from __future__ import annotations

import csv
import io
import re
import shutil
import sys
from pathlib import Path

MODULE = Path("modules/architecture")
PAGES = MODULE / "pages/use-cases"
NAV = MODULE / "nav-use-cases.adoc"
FILE_FORM = re.compile(r"architecture/use-cases/([a-z0-9][a-z0-9-]*)/spec\.md")
PRESENT = "present"  # the status of a row whose use case file must exist
ARGUMENTS = 3  # the table, the repository root and the output folder


def select(table: str, root: Path) -> tuple[dict[str, Path], list[str]]:
    """The files to copy, by folder name, and the problems of the table."""
    reader = csv.DictReader(io.StringIO(table, newline=""))
    columns = reader.fieldnames or []
    missing = next((name for name in ("id", "status", "file") if name not in columns), None)
    if missing:
        return {}, [f"use-cases.csv: header: {missing}: missing column"]
    files: dict[str, Path] = {}
    problems = []
    for number, record in enumerate(reader, start=1):
        file = record["file"]
        if not file:
            continue
        where = f"use-cases.csv: {record['id'] or f'row {number}'}: file:"
        form = FILE_FORM.fullmatch(file)
        if not form:
            problems.append(f"{where} not architecture/use-cases/<folder>/spec.md")
        elif (root / file).is_file():
            if (root / file).resolve() == root.resolve() / file:
                files[form[1]] = root / file
            else:  # a link would publish another file, such as .env
                problems.append(f"{where} {file} is or lies under a symbolic link")
        elif record["status"] == PRESENT:
            problems.append(f"{where} no file {file}")
    return dict(sorted(files.items())), problems


def stage(files: dict[str, Path], out: Path) -> None:
    contents = {name: path.read_bytes() for name, path in files.items()}
    if out.exists():
        shutil.rmtree(out)
    (out / PAGES).mkdir(parents=True)
    for name, content in contents.items():
        (out / PAGES / f"{name}.adoc").write_bytes(content)
    entries = "".join(f"** xref:use-cases/{name}.adoc[]\n" for name in contents)
    (out / NAV).write_text(f"* Use cases\n{entries}" if entries else "", encoding="utf-8")


def main(argv: list[str]) -> int:
    if len(argv) != ARGUMENTS:
        print("usage: stage_use_cases.py <use-cases.csv> <repo root> <out>", file=sys.stderr)
        return 2
    table, root, out = map(Path, argv)
    try:
        text = table.read_text(encoding="utf-8-sig") if table.exists() else ""
    except (OSError, UnicodeDecodeError):
        print(f"stage-use-cases: cannot read {table}", file=sys.stderr)
        return 2
    files, problems = select(text, root) if text else ({}, [])
    # `out` is deleted and rewritten: a folder inside the repository, reached through no link
    if out.resolve() != root.resolve() / out or root.resolve() not in out.resolve().parents:
        problems.append(f"stage-use-cases: {out} is linked or not inside {root.resolve()}")
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    try:
        stage(files, out)
    except OSError as error:
        print(f"stage-use-cases: cannot write {error.filename or out}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
