"""The command line of the roadmap generator, for this repo and any repo with an openspec spine.

    skillery-roadmap [--repo PATH] [--format md|html|both] [--out FILE] [--base-url URL]

Without `--out` each page goes to its usual place in the repo. With `--out` one file is written (one
format) and its links to the repo are rebased to where the file sits, or to `--base-url` when given.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Sequence

from . import derive


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="skillery-roadmap", description="Generate the roadmap from openspec/roadmap.yaml.")
    p.add_argument("--repo", type=Path, help="the repo to read (default: the current directory)")
    p.add_argument("--format", choices=[*derive.FORMATS, "both"], default="both", help="which page (default: both)")
    p.add_argument("--out", type=Path, help="write this one file (needs --format md or html)")
    p.add_argument("--base-url", help="prefix for links into the repo, e.g. https://github.com/o/r/blob/main/")
    return p


def run(argv: Sequence[str] | None = None) -> int:
    """Parse `argv`, write what was asked and return the exit code (1 on a source error, 2 on a bad call)."""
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
