"""Evidence record, covers hash and spend of the scenario runner (design D-5, D-7, INV-2).

The evidence file is append-only and held under an exclusive `flock` for a whole `run` call.
A `started` line precedes each session; a run with no final line was killed and is charged its cap.
"""

import fcntl
import hashlib
import json
from contextlib import contextmanager
from pathlib import Path

from tools.scenarios.refusal import Refused


BASELINE = (
    "baseline.json"  # written by `accept` into the scenario folder; never part of its own hash
)
TORN = "torn"  # the kind of the line written after one that a killed write cut short


def _files(base: Path) -> list:
    if base.is_file():
        return [base]
    return sorted(p for p in base.rglob("*") if p.is_file() and "__pycache__" not in p.parts)


def _cover_path(root: Path, name: str) -> Path:
    for candidate in (root / "skills" / name, root / "agents" / f"{name}.md"):
        if candidate.exists():
            return candidate
    raise ValueError(f"covers {name!r}: no skills/{name}/ and no agents/{name}.md")


def covers_hash(root, covers, scenario_folder) -> str:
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
def open_evidence(path):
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


def _append(handle, data: dict) -> None:
    handle.write(json.dumps(data, sort_keys=True) + "\n")
    handle.flush()


def append_started(handle, *, run_id, scenario, approval, cap) -> None:
    _append(
        handle,
        {
            "kind": "started",
            "run_id": run_id,
            "scenario": scenario,
            "approval": approval,
            "cap": cap,
        },
    )


def append_final(handle, rec: dict) -> None:
    _append(handle, {**rec, "kind": "final"})


def _read(path) -> list:
    """The records of the file. A line cut short by a killed write is skipped: a cut `started` line had no
    session, a cut final line leaves its run charged at its cap. Any other unreadable line raises."""
    path = Path(path)
    if not path.exists():
        return []
    text = path.read_text()
    lines = [x for x in text.splitlines() if x.strip()]
    records = []
    for i, line in enumerate(lines):
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            last = i == len(lines) - 1
            torn = not text.endswith("\n") if last else lines[i + 1] == json.dumps({"kind": TORN})
            if not torn:
                raise
    return records


def finals(path, scenario) -> list:
    """The final records of one scenario, in file order (the order the runs finished)."""
    return [
        l
        for l in _read(path)
        if l.get("kind", "final") == "final" and l.get("scenario") == scenario
    ]


def spent(path, approval) -> float:
    """Final cost of each run, plus the full cap of each `started` line with no final line."""
    lines = [l for l in _read(path) if l.get("approval") == approval]
    finished = {l["run_id"] for l in lines if l.get("kind", "final") != "started"}
    total = 0.0
    for line in lines:
        if line.get("kind") == "started":
            if line["run_id"] not in finished:
                total += line["cap"]
        else:
            total += line.get("cost_usd") or 0.0
    return total


def runs_used(path, approval) -> int:
    """Runs begun under the approval: its `started` lines."""
    return sum(
        1 for l in _read(path) if l.get("kind") == "started" and l.get("approval") == approval
    )
