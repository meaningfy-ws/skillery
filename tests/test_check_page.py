"""check_page.py (the template, run as a script) on a small architecture folder.

Design D-6, INV-5. The record is written here from the script's own `states`.
"""

import csv
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
QUALITY = ROOT / "skills/project-setup/assets/templates/quality"
SCRIPT = QUALITY / "check_page.py"

# no __pycache__ among the templates
sys.path.append(str(QUALITY))
_write, sys.dont_write_bytecode = sys.dont_write_bytecode, True
import check_page  # noqa: E402

sys.dont_write_bytecode = _write

HEADER = ["id", "title", "status", "realised_by", "read_by", "read_on", "priority"]
PAGE = "modules/architecture/pages/index.adoc"
TABLE = "modules/architecture/examples/drivers.csv"


def row(ident: str = "DR-1", title: str = "Fast", status: str = "present", **cells) -> dict:
    return {"id": ident, "title": title, "status": status, **cells}


def write_drivers(arch: Path, *rows: dict, header: list[str] = HEADER) -> None:
    with (arch / TABLE).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=header, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def make(tmp_path: Path, *rows: dict) -> Path:
    arch = tmp_path / "architecture"
    (arch / TABLE).parent.mkdir(parents=True)
    (arch / PAGE).parent.mkdir(parents=True)
    (arch / PAGE).write_text("= Architecture\n", encoding="utf-8")
    (arch / "readers.txt").write_text("Ana\n", encoding="utf-8")
    write_drivers(arch, *rows)
    return arch


def record(arch: Path) -> Path:
    return arch.parent / "openspec/architecture-read-back.txt"


def read_page(arch: Path, reader: str = "Ana") -> None:
    """Record a reading of the folder as it now is."""
    record(arch).parent.mkdir(exist_ok=True)
    lines = [f"read-back: {reader} · 2026-12-22"]
    lines += [f"{table} sha256:{state}" for table, state in sorted(check_page.states(arch).items())]
    record(arch).write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(arch: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-B", str(SCRIPT), str(arch), str(record(arch))],
        capture_output=True,
        text=True,
    )


def passes(arch: Path) -> None:
    result = run(arch)
    assert (result.stdout, result.stderr, result.returncode) == ("", "", 0)


def fails(arch: Path) -> str:
    result = run(arch)
    assert (result.returncode, result.stderr) == (1, "")
    assert len(result.stdout.splitlines()) == 1
    assert result.stdout.startswith("architecture page: read-back: ")
    return result.stdout


@pytest.fixture
def read(tmp_path: Path) -> Path:
    """Two present drivers, read by Ana: the check passes."""
    arch = make(tmp_path, row(), row("DR-2", "Small"))
    read_page(arch)
    passes(arch)
    return arch


def test_new_planned_row(read):
    write_drivers(
        read, row(), row("DR-2", "Small"), row(title="Faster", status="planned", realised_by="c")
    )
    assert "drivers.csv" in fails(read)


def test_changed_cell(read):
    write_drivers(read, row(title="Faster"), row("DR-2", "Small"))
    assert "drivers.csv" in fails(read)


@pytest.mark.parametrize(
    "text",
    [
        "",
        "Ana read it\n",
        "read-back: Ana · today\n",
        "read-back: Ana · 2026-12-22\ndrivers.csv sha256:abc\n",
    ],
)
def test_malformed_record(read, text):
    record(read).write_text(text, encoding="utf-8")
    assert "drivers.csv" in fails(read)


def test_removed_page(read):
    (read / PAGE).unlink()
    assert "page is missing" in fails(read)


def test_removed_record(read):
    record(read).unlink()
    assert "record is missing" in fails(read)


def test_removed_row(read):
    write_drivers(read, row())
    assert "drivers.csv" in fails(read)


def test_removed_reader(read):
    (read / "readers.txt").write_text("Bo\n", encoding="utf-8")
    assert "Ana is not on readers.txt" in fails(read)


def test_flip_keeps_the_reading(tmp_path):
    arch = make(tmp_path, row(), row(title="Faster", status="planned", realised_by="quick"))
    read_page(arch)
    passes(arch)
    changes = tmp_path / "openspec/changes"
    (changes / "archive/2026-12-22-quick").mkdir(parents=True)
    subprocess.run(
        [
            sys.executable,
            "-B",
            str(QUALITY / "flip_records.py"),
            "quick",
            str((arch / TABLE).parent),
            str(changes),
        ],
        check=True,
        capture_output=True,
    )
    assert "planned" not in (arch / TABLE).read_text(encoding="utf-8")
    passes(arch)


@pytest.mark.parametrize("rows", [(), (row(status="draft"),)])
def test_silent_cases(tmp_path, rows):
    """No table row, drafts only; and no page, no record."""
    arch = make(tmp_path, *rows)
    (arch / PAGE).unlink()
    passes(arch)
    (arch / TABLE).unlink()
    passes(arch)


def test_what_does_not_void(read):
    write_drivers(
        read,
        row("DR-2", "Small", read_by="Ana", read_on="2026-12-22"),
        row(),
        row("DR-3", "Cheap", status="draft"),
        header=[*HEADER, "source"],
    )
    (read / PAGE).write_text("= Architecture\n\nNew prose.\n", encoding="utf-8")
    passes(read)


def test_message(read):
    write_drivers(read, row(title="Faster"), row("DR-2", "Small"))
    (read / TABLE).with_name("nodes.csv").write_text("id,title,status\n", encoding="utf-8")
    output = fails(read)
    assert "drivers.csv" in output
    assert "nodes.csv" not in output
    assert "a person on architecture/readers.txt" in output
    assert 'make page-read READER="<name>"' in output
    assert not re.search(r"sha256|[0-9a-f]{64}", output)


def record_reading(arch: Path, reader: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-B", str(SCRIPT), str(arch), str(record(arch)), "--record", reader],
        capture_output=True,
        text=True,
    )


def files(folder: Path) -> dict[Path, bytes]:
    return {path: path.read_bytes() for path in folder.rglob("*") if path.is_file()}


def test_record_then_check_passes(tmp_path):
    arch = make(tmp_path, row(), row("DR-2", "Small", status="planned", realised_by="c"))
    fails(arch)
    before = datetime.now().astimezone().date()
    result = record_reading(arch, "Ana")
    assert (result.stdout, result.stderr, result.returncode) == ("", "", 0)
    head = record(arch).read_text(encoding="utf-8").splitlines()[0]
    assert head in {
        f"read-back: Ana · {day.isoformat()}"
        for day in (before, datetime.now().astimezone().date())
    }
    passes(arch)


@pytest.mark.parametrize("case", ["unlisted", "empty", "no page"])
def test_record_refuses(tmp_path, case):
    arch = make(tmp_path, row())
    if case == "no page":
        (arch / PAGE).unlink()
    result = record_reading(arch, {"unlisted": "epic-planner", "empty": "", "no page": "Ana"}[case])
    assert (result.returncode, result.stderr, len(result.stdout.splitlines())) == (1, "", 1)
    assert not record(arch).parent.exists()


def test_record_leaves_architecture_alone(tmp_path):
    arch = make(tmp_path, row())
    before = files(tmp_path)
    record_reading(arch, "Ana")
    after = files(tmp_path)
    assert after.pop(record(arch))
    assert after == before


@pytest.mark.parametrize("target", ["table", "record", "readers"])
def test_not_utf8_exits_2(read, target):
    path = {"table": read / TABLE, "record": record(read), "readers": read / "readers.txt"}[target]
    path.write_bytes(b"\xff\n")
    result = run(read)
    assert (result.returncode, result.stdout, len(result.stderr.splitlines())) == (2, "", 1)
