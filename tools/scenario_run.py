#!/usr/bin/env python3
"""Scenario runner: `run --change <id> --approval <id> --scenario <folder> [--runs N] [--keep <dir>]`.

Runs a scenario's sessions under a dated approval in
`openspec/changes/<id>/inputs/approvals.md`, locally and never in CI, and appends the records to
`openspec/changes/<id>/evidence/scenario-runs.jsonl`. Exit 0: every run `ok`; 1: a run not `ok`;
2: refused, nothing ran (or the login is unusable). `--keep <dir>` copies each run's work (no `.git`),
`git log --stat` and transcript to `<dir>/<run_id>`, scanned for the login, after the login is removed;
`<dir>` inside the repository is refused; the final record's `kept` is the path, or null.

Also, with no model run: `compare --change <id> --scenario <folder> [--accept <change>:DEC-n]` (exit 0
for `PASS` and `NO-BASELINE`, 1 otherwise), `accept` (same arguments; writes the scenario's
`baseline.json` from an allowed verdict; exit 2 when refused) and `affected [--root <folder>]` (lists
the scenarios whose covered content differs from the baseline; exit 0) and `upload --change <id>
--scenario <folder>` (final records to Langfuse as one experiment; exit 2 when refused).
"""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.scenarios import commands, upload
from tools.scenarios.run import DEFAULT_LOGIN, Deps, run_command

RUN, COMPARE, ACCEPT, UPLOAD, AFFECTED = "run", "compare", "accept", "upload", "affected"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="scenario_run", description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="run a scenario under an approval")
    run.add_argument(
        "--change", required=True, help="the change id; fixes the approvals and evidence paths"
    )
    run.add_argument("--approval", required=True, help="the approval row id, e.g. A-1")
    run.add_argument("--scenario", required=True, type=Path, help="the scenario folder")
    run.add_argument("--runs", type=int, default=1, help="how many runs (default 1)")
    run.add_argument("--login", type=Path, default=DEFAULT_LOGIN, help="the login file to copy")
    run.add_argument(
        "--keep",
        type=Path,
        help="keep each run's work and transcript in <dir>/<run_id>, "
        "scanned for the login; a folder outside the repository",
    )
    for name, text in (
        ("compare", "give the verdict of a scenario's latest runs against its baseline"),
        ("accept", "write a scenario's baseline from an allowed verdict"),
    ):
        step = sub.add_parser(name, help=text)
        step.add_argument("--change", required=True, help="the change id; fixes the evidence path")
        step.add_argument(
            "--scenario",
            required=True,
            type=Path,
            action="append" if name == ACCEPT else "store",
            help="the scenario folder" + ("; exactly one per call" if name == ACCEPT else ""),
        )
        step.add_argument(
            "--accept",
            metavar="CHANGE:DEC-N",
            help="a decision, in that change, naming the scenario, that accepts a cost rise",
        )
    affected_cmd = sub.add_parser(
        "affected", help="list the scenarios whose covered content differs from the baseline"
    )
    affected_cmd.add_argument(
        "--root", type=Path, help="the scenarios folder (default tests/scenarios)"
    )
    upload_cmd = sub.add_parser(
        "upload", help="send a scenario's final records to Langfuse as an experiment"
    )
    upload_cmd.add_argument(
        "--change", required=True, help="the change id; fixes the evidence path"
    )
    upload_cmd.add_argument("--scenario", required=True, type=Path, help="the scenario folder")
    return parser


def main(argv: Sequence[str] | None = None, deps: Deps | None = None) -> int:
    args = build_parser().parse_args(argv)
    deps = deps or Deps(login=getattr(args, "login", DEFAULT_LOGIN))
    if args.command == RUN and getattr(args, "keep", None) is not None:
        deps.keep = args.keep
    if args.command == COMPARE:
        return commands.compare_command(args.change, args.scenario, args.accept, deps)
    if args.command == ACCEPT:
        return commands.accept_command(args.change, args.scenario, args.accept, deps)
    if args.command == UPLOAD:
        return upload.upload_command(args.change, args.scenario, deps)
    if args.command == AFFECTED:
        return commands.affected_command(args.root, deps)
    return run_command(args.change, args.approval, args.scenario, args.runs, deps)


if __name__ == "__main__":
    sys.exit(main())
