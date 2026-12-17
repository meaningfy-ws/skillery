"""The command line of the roadmap generator, for this repo and any repo with an openspec spine.

    skillery-roadmap [--repo PATH] [--format md|html|both] [--out FILE] [--base-url URL]

    skillery-roadmap next [--repo PATH] [--json]     # the items the lead may start now (roadmap-lead D-3)

Without `--out` each page goes to its usual place in the repo. With `--out` one file is written (one
format) and its links to the repo are rebased to where the file sits, or to `--base-url` when given.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Sequence

from . import derive, queue


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="skillery-roadmap", description="Generate the roadmap from openspec/roadmap.yaml.")
    p.add_argument("--repo", type=Path, help="the repo to read (default: the current directory)")
    p.add_argument("--format", choices=[*derive.FORMATS, "both"], default="both", help="which page (default: both)")
    p.add_argument("--out", type=Path, help="write this one file (needs --format md or html)")
    p.add_argument("--base-url", help="prefix for links into the repo, e.g. https://github.com/o/r/blob/main/")
    return p


def _next_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="skillery-roadmap next", description="Print the items the lead may start now.")
    p.add_argument("--repo", type=Path, help="the repo to read (default: the current directory)")
    p.add_argument("--json", action="store_true", help='print {"startable": [...], "delivering": [ids]}')
    return p


def _next(argv: Sequence[str]) -> int:
    """`next`: one line `<id> <stage> <task> <kind>` per item, or JSON. Writes nothing; a source error goes to stderr."""
    args = _next_parser().parse_args(argv)
    repo = args.repo or Path.cwd()
    doc, errors = derive._source_errors(repo)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    result = queue.startable(repo, doc, derive.changes(repo))
    if args.json:
        items = [{"id": i.id, "stage": i.stage, "task": i.task, "kind": i.kind} for i in result.items]
        print(json.dumps({"startable": items, "delivering": result.delivering}))
    else:
        for item in result.items:
            print(item.line())
    return 0


def run(argv: Sequence[str] | None = None) -> int:
    """Parse `argv`, write what was asked and return the exit code (1 on a source error, 2 on a bad call).

    An argv that starts with `next` goes to the queue; every other argv writes the pages.
    """
    argv = sys.argv[1:] if argv is None else list(argv)
    if argv[:1] == ["next"]:
        return _next(argv[1:])
    parser = _parser()
    args = parser.parse_args(argv)
    if args.out and args.format == "both":
        parser.error("--out writes one file: pick --format md or --format html")
    repo = args.repo or Path.cwd()
    formats = tuple(derive.FORMATS) if args.format == "both" else (args.format,)
    base = derive.DEFAULT_BASE
    if args.base_url:
        base = args.base_url if args.base_url.endswith("/") else args.base_url + "/"
    elif args.out:
        try:
            rel = os.path.relpath(repo.resolve(), args.out.resolve().parent)
        except ValueError:  # another drive on Windows: no relative path exists
            parser.error("--out is on another drive than the repo: pass --base-url")
        base = "" if rel == "." else rel.replace(os.sep, "/") + "/"
    return derive.main(repo, formats, args.out, base)


def main() -> int:
    """The `skillery-roadmap` entry point."""
    return run()
