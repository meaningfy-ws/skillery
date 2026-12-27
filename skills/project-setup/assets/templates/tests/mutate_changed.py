"""Print the mutants that survive on the lines a commit range changed (``make mutate-changed``).

Run from the repository root: ``python -m tests.mutate_changed <base> <head>``.

Each changed layer ``<<PACKAGE>>/<layer>/`` is mutated by ``fermut``, only on the lines changed since
the merge base of ``head`` and ``base``, against ``tests/unit/<layer>/``. A changed ``.py`` file
directly under the package, or in a layer without a test file in that folder, is *untested*.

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

from tests.changed import PACKAGE, git, unit_folder

COUNTS = ("killed", "survived", "timed_out", "errored")
SURVIVED = "survived"
ARGV_LENGTH = 3  # the module, the base and the head
Survivor = tuple[str, int, str]


class NotRunError(Exception):
    """The run cannot be done; the message is the reason."""


def _moved(head: str) -> list[str]:
    """The files under the package, tracked or not, that differ from ``head``."""
    # --end-of-options: a ref that starts with `-` is an unknown ref, never an option such as --output.
    options = ("--name-only", "--no-renames", "--end-of-options")
    tracked = git("diff", *options, head, "--", f"{PACKAGE}/")
    untracked = git("ls-files", "--others", "--exclude-standard", "--", f"{PACKAGE}/")
    return sorted({*tracked, *untracked})


def _changed_files(merge_base: str, head: str) -> list[str]:
    """The ``.py`` files under the package that the range adds or changes."""
    options = ("--name-only", "--no-renames", "--diff-filter=d", "--end-of-options")
    paths = git("diff", *options, merge_base, head, "--", f"{PACKAGE}/")
    return [path for path in paths if path.endswith(".py")]


def _split(files: list[str]) -> tuple[list[str], list[str]]:
    """The layers to mutate and the untested files."""
    layers, untested = set(), []
    for path in files:
        folder = unit_folder(path)
        if folder and any(folder.rglob("test_*.py")):
            layers.add(folder.name)
        else:
            untested.append(path)
    return sorted(layers), untested


def _survivor(mutant: dict[str, Any]) -> Survivor:
    file = Path(mutant["file"]).resolve().relative_to(Path.cwd().resolve()).as_posix()
    change = " ".join(f"{mutant['original']} -> {mutant['replacement']}".split())
    return file, mutant["line"], change


def _mutate(layer: str, merge_base: str, report: Path) -> tuple[dict[str, int], list[Survivor]]:
    """Run fermut on one layer and return its report's counts and survivors."""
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
        survivors = [_survivor(o["mutant"]) for o in found["outcomes"] if o["status"] == SURVIVED]
        return {name: int(found["summary"][name]) for name in COUNTS}, survivors
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise NotRunError(f"{layer}: no readable fermut report") from exc


def _run(base: str, head: str) -> None:
    """Mutate every changed layer, then print the survivors and the counts."""
    if moved := _moved(head):
        raise NotRunError(f"source differs from {head}: {', '.join(moved)}")
    merge_base = git("merge-base", "--end-of-options", head, base)[0]
    files = _changed_files(merge_base, head)
    layers, untested = _split(files)
    survivors: list[Survivor] = []
    counts = dict.fromkeys(COUNTS, 0)
    with tempfile.TemporaryDirectory() as tmp:
        for layer in layers:
            summary, found = _mutate(layer, merge_base, Path(tmp, f"{layer}.json"))
            counts = {name: total + summary[name] for name, total in counts.items()}
            survivors += found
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
    if len(argv) != ARGV_LENGTH:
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
