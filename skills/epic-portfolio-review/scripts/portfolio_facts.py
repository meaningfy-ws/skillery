#!/usr/bin/env python3
"""Print the portfolio facts of a spine repository: one row per open change and the flags of PF-1 to PF-8.

Read-only. The entrypoint only wires the layers of design.md D-11: arguments, adapters, service, render.
Exit 0 when a report prints, 2 on no `openspec/changes/` or bad arguments.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from portfolio import render  # noqa: E402
from portfolio.adapters.git import GitAdapter  # noqa: E402
from portfolio.adapters.roadmap import RoadmapAdapter  # noqa: E402
from portfolio.adapters.spine import SpineAdapter  # noqa: E402
from portfolio.services.report import build_report  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--repo", default=".", help="the repository to read (default: the current folder)"
    )
    parser.add_argument(
        "--json", action="store_true", help="print JSON, with every flag and every column in full"
    )
    args = parser.parse_args(argv)
    repo = Path(args.repo)
    if not (repo / "openspec" / "changes").is_dir():
        print(f"portfolio_facts: no openspec/changes/ under {repo}", file=sys.stderr)
        return 2
    report = build_report(SpineAdapter(repo), GitAdapter(repo), RoadmapAdapter(repo))
    sys.stdout.write(render.as_json(report) if args.json else render.markdown(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
