"""Print the mutants that survive on the lines a commit range changed (``make mutate-changed``).

Run from the repository root: ``python -m tests.mutate_changed <base> <head>``.

Each changed layer ``<<PACKAGE>>/<layer>/`` is mutated by ``fermut``, only on the lines changed since
the merge base of ``head`` and ``base``, against ``tests/unit/<layer>/``. A changed ``.py`` file
directly under the package, or in a layer without that test folder, is *untested*.

Stdout: one line ``<file>:<line>: survivor: <original> -> <replacement>`` per surviving mutant.
Stderr: the counts of changed files, killed, surviving and undecided (timed out or errored) mutants,
and the untested files.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from tests.changed import PACKAGE, _git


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


def _mutate(layer: str, merge_base: str, report: Path) -> dict[str, Any]:
    """Run fermut on one layer and return its JSON report."""
    cmd = [
        "fermut", "run", "--no-cache", "--no-history", "--no-coverage", "--no-fail",
        "--python", sys.executable, f"{PACKAGE}/{layer}", "--tests", f"tests/unit/{layer}",
        "--diff-only", merge_base,
        # Derandomized: with a random profile a survivor could come and go between two runs.
        "--pytest-arg=--hypothesis-profile=gate",
        "--json", str(report),
    ]  # fmt: skip
    subprocess.run(cmd, capture_output=True, text=True, check=True)
    found: dict[str, Any] = json.loads(report.read_text())
    return found


def _survivor(mutant: dict[str, Any]) -> tuple[str, int, str]:
    file = Path(mutant["file"]).resolve().relative_to(Path.cwd().resolve()).as_posix()
    change = " ".join(f"{mutant['original']} -> {mutant['replacement']}".split())
    return file, mutant["line"], change


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: python -m tests.mutate_changed <base> <head>", file=sys.stderr)
        return 2
    base, head = argv[1], argv[2]
    merge_base = _git("merge-base", head, base)[0]
    files = _changed_files(merge_base, head)
    layers, untested = _split(files)
    survivors: list[tuple[str, int, str]] = []
    counts = dict.fromkeys(("killed", "survived", "timed_out", "errored"), 0)
    with tempfile.TemporaryDirectory() as tmp:
        for layer in layers:
            report = _mutate(layer, merge_base, Path(tmp, f"{layer}.json"))
            counts = {name: total + report["summary"][name] for name, total in counts.items()}
            outcomes = [o for o in report["outcomes"] if o["status"] == "survived"]
            survivors += [_survivor(o["mutant"]) for o in outcomes]
    for file, line, change in sorted(survivors):
        print(f"{file}:{line}: survivor: {change}")
    print(
        f"mutation: {len(files)} changed files, {counts['killed']} killed, {counts['survived']} survived, "
        f"{counts['timed_out'] + counts['errored']} undecided; untested: {', '.join(untested) or 'none'}",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
