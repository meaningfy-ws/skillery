"""Print the mutants that survive on the lines a commit range changed (``make mutate-changed``).

Run from the repository root: ``python -m tests.mutate_changed <base> <head>``.

Each changed layer ``<<PACKAGE>>/<layer>/`` is mutated by ``fermut``, only on the lines changed since
the merge base of ``head`` and ``base``, against ``tests/unit/<layer>/``. A changed ``.py`` file
directly under the package, or in a layer without that test folder, is *untested*.

Stdout: one line ``<file>:<line>: survivor: <original> -> <replacement>`` per surviving mutant.
Stderr: the counts of changed files, killed, surviving and undecided (timed out or errored) mutants,
and the untested files.

Exit: 0, survivors or not; 2 with an empty stdout and one stderr line ``mutation not run: <reason>``
when the source differs from ``head``, or git or ``fermut`` fails (a red test run included).
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from tests.changed import PACKAGE, _git


class NotRunError(Exception):
    """The run cannot be done; the message is the reason."""


def _moved(head: str) -> list[str]:
    """The files under the package, tracked or not, that differ from ``head``."""
    tracked = _git("diff", "--name-only", "--no-renames", head, "--", f"{PACKAGE}/")
    untracked = _git("ls-files", "--others", "--exclude-standard", "--", f"{PACKAGE}/")
    return sorted({*tracked, *untracked})


def _changed_files(merge_base: str, head: str) -> list[str]:
    """The ``.py`` files under the package that the range adds or changes."""
    options = ("--name-only", "--no-renames", "--diff-filter=d")
    paths = _git("diff", *options, merge_base, head, "--", f"{PACKAGE}/")
    return [path for path in paths if path.endswith(".py")]


def _split(files: list[str]) -> tuple[list[str], list[str]]:
    """The layers to mutate and the untested files."""
    layers, untested = set(), []
    for path in files:
        parts = path.split("/")
        if len(parts) > 2 and Path("tests/unit", parts[1]).is_dir():
            layers.add(parts[1])
        else:
            untested.append(path)
    return sorted(layers), untested


def _mutate(layer: str, merge_base: str, report: Path) -> tuple[dict[str, int], list[Any]]:
    """Run fermut on one layer and return its report's summary and outcomes."""
    cmd = [
        "fermut", "run", "--no-cache", "--no-history", "--no-coverage", "--no-fail",
        "--python", sys.executable, f"{PACKAGE}/{layer}", "--tests", f"tests/unit/{layer}",
        "--diff-only", merge_base,
        # Derandomized: with a random profile a survivor could come and go between two runs.
        "--pytest-arg=--hypothesis-profile=gate",
        "--json", str(report),
    ]  # fmt: skip
    try:
        run = subprocess.run(cmd, capture_output=True, text=True, check=False)
    except OSError as exc:
        raise NotRunError(f"{layer}: {exc}") from exc
    # With --no-fail survivors exit 0, so any other exit is a failure.
    if run.returncode:
        errors = [line for line in run.stderr.splitlines() if line.startswith("Error:")]
        raise NotRunError(f"{layer}: {errors[0] if errors else f'fermut exit {run.returncode}'}")
    try:
        found = json.loads(report.read_text())
        return found["summary"], found["outcomes"]
    except (OSError, ValueError, KeyError) as exc:
        raise NotRunError(f"{layer}: no readable fermut report") from exc


def _survivor(mutant: dict[str, Any]) -> tuple[str, int, str]:
    file = Path(mutant["file"]).resolve().relative_to(Path.cwd().resolve()).as_posix()
    change = " ".join(f"{mutant['original']} -> {mutant['replacement']}".split())
    return file, mutant["line"], change


def _run(base: str, head: str) -> None:
    """Mutate every changed layer, then print the survivors and the counts."""
    if moved := _moved(head):
        raise NotRunError(f"source differs from {head}: {', '.join(moved)}")
    merge_base = _git("merge-base", head, base)[0]
    files = _changed_files(merge_base, head)
    layers, untested = _split(files)
    survivors: list[tuple[str, int, str]] = []
    counts = dict.fromkeys(("killed", "survived", "timed_out", "errored"), 0)
    with tempfile.TemporaryDirectory() as tmp:
        for layer in layers:
            summary, outcomes = _mutate(layer, merge_base, Path(tmp, f"{layer}.json"))
            counts = {name: total + summary[name] for name, total in counts.items()}
            survivors += [_survivor(o["mutant"]) for o in outcomes if o["status"] == "survived"]
    for file, line, change in sorted(survivors):
        print(f"{file}:{line}: survivor: {change}")
    undecided = counts["timed_out"] + counts["errored"]
    print(
        f"mutation: {len(files)} changed files, {counts['killed']} killed, "
        f"{counts['survived']} survived, {undecided} undecided; "
        f"untested: {', '.join(untested) or 'none'}",
        file=sys.stderr,
    )


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: python -m tests.mutate_changed <base> <head>", file=sys.stderr)
        return 2
    try:
        _run(argv[1], argv[2])
    except subprocess.CalledProcessError as exc:
        said = exc.stderr.strip().splitlines()
        print(f"mutation not run: {said[0] if said else 'git failed'}", file=sys.stderr)
        return 2
    except (NotRunError, OSError) as exc:
        print(f"mutation not run: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
