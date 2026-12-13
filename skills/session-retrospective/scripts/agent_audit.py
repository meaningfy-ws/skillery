#!/usr/bin/env python3
"""Audit what the platform put in front of the model, from Claude Code's local transcripts.

Usage: agent_audit.py listing [--root ~/.claude/projects] [--bundles bundles.yaml]

listing  finds the newest main session (a subagent transcript is not one), reads the skill listing
         the platform injected in it and prints counts and skill names, never conversation text:
         the skills listed with a description, those listed with a name only, the two totals and
         the character total of the listing. With --bundles, a skill whose prefix is a bundle name
         of that file is marked (ours).

Exit 0 with data, 1 when no transcript or no listing is found. Stdlib only, read-only.
Unparseable lines are counted on stderr. A later subcommand (`agents`) plugs into the same parser.
"""
import argparse
import json
import re
import sys
from pathlib import Path

BUNDLE_RE = re.compile(r"^  - name: (\S+)", re.M)


def newest_main_session(root):
    """The newest <root>/<project>/<session>.jsonl; <session>/subagents/ files are not main sessions."""
    files = [p for p in Path(root).glob("*/*.jsonl") if p.is_file()]
    return max(files, key=lambda p: p.stat().st_mtime, default=None)


def parse_listing(content):
    """'- name: description' and '- name' lines -> (names with a description, names without)."""
    described, name_only = [], []
    for line in content.splitlines():
        if not line.startswith("- "):
            continue
        name, sep, desc = line[2:].partition(": ")
        (described if sep and desc.strip() else name_only).append(name.strip())
    return described, name_only


def read_session(path):
    """-> dict(listing, date, model, bad): the first skill listing, the first model seen, bad-line count."""
    found = {"listing": None, "date": "", "model": "", "bad": 0}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                r = None
            if not isinstance(r, dict):
                found["bad"] += 1
                continue
            att, msg = r.get("attachment"), r.get("message")
            if found["listing"] is None and isinstance(att, dict) and att.get("type") == "skill_listing":
                found["listing"] = att.get("content") or ""
                found["date"] = (r.get("timestamp") or "")[:10]
            if not found["model"] and r.get("type") == "assistant" and isinstance(msg, dict):
                found["model"] = msg.get("model") or ""
    return found


def bundle_names(path):
    return set(BUNDLE_RE.findall(Path(path).read_text(encoding="utf-8")))


def listing(args):
    path = newest_main_session(args.root)
    if path is None:
        print(f"no transcript under {args.root}", file=sys.stderr)
        return 1
    s = read_session(path)
    if s["bad"]:
        print(f"warning: {s['bad']} unparseable lines", file=sys.stderr)
    if s["listing"] is None:
        print(f"no skill listing in {path.name}", file=sys.stderr)
        return 1
    ours = bundle_names(args.bundles) if args.bundles else set()
    described, name_only = parse_listing(s["listing"])

    def show(title, names):
        print(f"{title}: {len(names)}")
        for n in names:
            print(f"  {n}" + (" (ours)" if ":" in n and n.split(":")[0] in ours else ""))

    print(f"session: {path.stem}\ndate: {s['date']}\nmodel: {s['model']}")
    show("with description", described)
    show("name only", name_only)
    print(f"total: {len(described) + len(name_only)}\ncharacters: {len(s['listing'])}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("listing", help="the skill listing of the newest main session")
    p.add_argument("--root", default=str(Path.home() / ".claude/projects"))
    p.add_argument("--bundles", help="bundles.yaml; marks the skills whose prefix is a bundle name")
    p.set_defaults(run=listing)
    args = ap.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
