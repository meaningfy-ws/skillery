"""Evidence record, covers hash and spend of the scenario runner (design D-5, D-7, INV-2).

The evidence file is append-only and held under an exclusive `flock` for a whole `run` call.
A `started` line precedes each session; a run with no final line was killed and is charged its cap.
"""

import fcntl
import hashlib
import json
from collections.abc import Iterable, Iterator, Mapping
from contextlib import contextmanager
from pathlib import Path
from typing import TextIO

from tools.scenarios.compare import Record
from tools.scenarios.refusal import Refused

BASELINE = (
    "baseline.json"  # written by `accept` into the scenario folder; never part of its own hash
)
TORN = "torn"  # the kind of the line written after one that a killed write cut short
STARTED = "started"  # the kind of the line written before a session
FINAL = "final"  # the kind of the line written when a run ends
BYTECODE_DIR = "__pycache__"  # never part of a covers hash


class Line(Record, total=False):
    """One line of the evidence file: a final record, or a `started` or `torn` line."""

    kind: str
    run_id: str
    scenario: str
    approval: str
    cap: float
    started: str
    bundle_version: str
    tokens: dict[str, int]


def _files(base: Path) -> list[Path]:
    if base.is_file():
        return [base]
    return sorted(p for p in base.rglob("*") if p.is_file() and BYTECODE_DIR not in p.parts)


def _cover_path(root: Path, name: str) -> Path:
    for candidate in (root / "skills" / name, root / "agents" / f"{name}.md"):
        if candidate.exists():
            return candidate
    raise ValueError(f"covers {name!r}: no skills/{name}/ and no agents/{name}.md")


def covers_hash(root: str | Path, covers: Iterable[str], scenario_folder: str | Path) -> str:
    """sha256 over sorted relative paths and bytes of each covered skill or agent and the scenario.

    Each part gives its label and its number of files, and each piece its length before its bytes, so no
    file content can pass for another file."""
    root = Path(root)
    digest = hashlib.sha256()

    def add(piece: bytes) -> None:
        digest.update(b"%d:" % len(piece) + piece)

    scenario = Path(scenario_folder)
    parts = [(name, _cover_path(root, name)) for name in sorted(covers)]
    parts.append(("scenario", scenario))
    for label, base in parts:
        files = [path for path in _files(base) if path != scenario / BASELINE]
        add(label.encode())
        add(b"%d" % len(files))
        for path in files:
            add((path.name if base.is_file() else path.relative_to(base).as_posix()).encode())
            add(path.read_bytes())
    return digest.hexdigest()


@contextmanager
def open_evidence(path: str | Path) -> Iterator[TextIO]:
    """Open the evidence file append-only under an exclusive lock; a second holder is refused."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise Refused(f"REFUSED evidence {path.name} is locked by another call") from exc
        try:
            text = path.read_text()
            if text and not text.endswith(
                "\n"
            ):  # a killed write: close its line, so the next record stands alone
                handle.write("\n")
                _append(handle, {"kind": TORN})
            yield handle
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)


def _append(handle: TextIO, data: Mapping[str, object]) -> None:
    handle.write(json.dumps(data, sort_keys=True) + "\n")
    handle.flush()


def append_started(
    handle: TextIO, *, run_id: str, scenario: str, approval: str, cap: float
) -> None:
    _append(
        handle,
        {
            "kind": STARTED,
            "run_id": run_id,
            "scenario": scenario,
            "approval": approval,
            "cap": cap,
        },
    )


def append_final(handle: TextIO, rec: Mapping[str, object]) -> None:
    _append(handle, {**rec, "kind": FINAL})


def _read(path: str | Path) -> list[Line]:
    """The records of the file. A line cut short by a killed write is skipped: a cut `started` line had no
    session, a cut final line leaves its run charged at its cap. Any other unreadable line raises."""
    path = Path(path)
    if not path.exists():
        return []
    text = path.read_text()
    lines = [x for x in text.splitlines() if x.strip()]
    records: list[Line] = []
    for i, line in enumerate(lines):
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            last = i == len(lines) - 1
            torn = not text.endswith("\n") if last else lines[i + 1] == json.dumps({"kind": TORN})
            if not torn:
                raise
    return records


def finals(path: str | Path, scenario: str) -> list[Line]:
    """The final records of one scenario, in file order (the order the runs finished)."""
    return [
        line
        for line in _read(path)
        if line.get("kind", FINAL) == FINAL and line.get("scenario") == scenario
    ]


def spent(path: str | Path, approval: str) -> float:
    """Final cost of each run, plus the full cap of each `started` line with no final line."""
    lines = [line for line in _read(path) if line.get("approval") == approval]
    finished = {line["run_id"] for line in lines if line.get("kind", FINAL) != STARTED}
    total = 0.0
    for line in lines:
        if line.get("kind") == STARTED:
            if line["run_id"] not in finished:
                total += line["cap"]
        else:
            total += line.get("cost_usd") or 0.0
    return total


def runs_used(path: str | Path, approval: str) -> int:
    """Runs begun under the approval: its `started` lines."""
    return sum(
        1
        for line in _read(path)
        if line.get("kind") == STARTED and line.get("approval") == approval
    )
