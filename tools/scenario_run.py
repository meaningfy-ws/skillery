#!/usr/bin/env python3
"""Scenario runner: `run --change <id> --approval <id> --scenario <folder> [--runs N]`.

Runs a scenario's sessions under a dated approval in
`openspec/changes/<id>/inputs/approvals.md`, locally and never in CI, and appends the records to
`openspec/changes/<id>/evidence/scenario-runs.jsonl`. Exit 0: every run `ok`; 1: a run not `ok`;
2: refused, nothing ran (or the login is unusable).
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.scenarios.run import DEFAULT_LOGIN, Deps, run_command  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="scenario_run", description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="run a scenario under an approval")
    run.add_argument("--change", required=True, help="the change id; fixes the approvals and evidence paths")
    run.add_argument("--approval", required=True, help="the approval row id, e.g. A-1")
    run.add_argument("--scenario", required=True, type=Path, help="the scenario folder")
    run.add_argument("--runs", type=int, default=1, help="how many runs (default 1)")
    run.add_argument("--login", type=Path, default=DEFAULT_LOGIN, help="the login file to copy")
    return parser


def main(argv=None, deps: Deps | None = None) -> int:
    args = build_parser().parse_args(argv)
    deps = deps or Deps(login=args.login)
    return run_command(args.change, args.approval, args.scenario, args.runs, deps)


if __name__ == "__main__":
    sys.exit(main())
