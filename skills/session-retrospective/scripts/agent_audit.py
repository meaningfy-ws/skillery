#!/usr/bin/env python3
"""Audit what the platform put in front of the model, from Claude Code's local transcripts.

Usage: agent_audit.py listing [--root ~/.claude/projects] [--bundles bundles.yaml]

listing  finds the newest main session (a subagent transcript is not one), reads the skill listing
         the platform injected in it and prints counts and skill names, never conversation text:
         the skills listed with a description, those listed with a name only, the two totals and
         the character total of the listing. With --bundles, a skill whose prefix is a bundle name
         of that file is marked (ours).

Usage: agent_audit.py agents [--days n | --session id ...] [--inventory path] [--root ...] [--json]

agents   one row per agent type and a total, for the last 7 days (default) or the named main sessions:
         runs and models; writes by Bash, Edit/Write and Serena; sandbox bypasses; rules at start, in
         the brief or none; warnings per rule (`[role-rule: <id>]`); Opus runs outside their role.
         Last line: `warnings <n> of <spawns> spawns (<p> %)`, counting only the `spawn-model` and
         `sandbox-bypass` markers; other markers are listed per agent, not counted. Without a readable --inventory the Opus
         column prints `n/a` and the reason. Counts and names only, never prompt or command text.

Exit 0 with data, 1 when no transcript (or no listing) is found. Stdlib only, read-only.
Unparseable lines and unknown record types are counted on stderr.
"""

import argparse
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

BUNDLE_RE = re.compile(r"^  - name: (\S+)", re.M)
SKILL_LISTING = "skill_listing"  # the attachment type of the injected listing
ASSISTANT = "assistant"  # record types
USER = "user"
TEXT = "text"  # content block types
TOOL_USE = "tool_use"
BASH = "Bash"
SUBAGENT_START = "SubagentStart"
OPUS = "opus"
LEAD = "lead"  # the row of the warnings in main sessions
PREFIX_SEP = ":"  # between a plugin's name and a skill's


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
            if (
                found["listing"] is None
                and isinstance(att, dict)
                and att.get("type") == SKILL_LISTING
            ):
                found["listing"] = att.get("content") or ""
                found["date"] = (r.get("timestamp") or "")[:10]
            if not found["model"] and r.get("type") == ASSISTANT and isinstance(msg, dict):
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
            print(
                f"  {n}" + (" (ours)" if PREFIX_SEP in n and n.split(PREFIX_SEP)[0] in ours else "")
            )

    print(f"session: {path.stem}\ndate: {s['date']}\nmodel: {s['model']}")
    show("with description", described)
    show("name only", name_only)
    print(f"total: {len(described) + len(name_only)}\ncharacters: {len(s['listing'])}")
    return 0


# --- agents: how the subagents of the audited sessions ran (agent-runtime D-12, plan-tables T-4) ---
# A count, not a guard: the shapes that make a Bash call a write.
BASH_WRITE_RES = [
    re.compile(r"\bsed\s+(?:-\w*i|--in-place)"),
    re.compile(r"\bperl\s+-\w*i"),
    re.compile(r"\btee\b"),
    re.compile(r"(?<![>=<-])>{1,2}(?!&)\s*(?!/dev/null\b)[^\s&|;>]"),
]
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
SERENA_WRITES = {
    "replace_symbol_body",
    "insert_after_symbol",
    "insert_before_symbol",
    "replace_content",
    "rename_symbol",
    "safe_delete_symbol",
    "create_text_file",
}
MARKER_RE = re.compile(r"\[role-rule: ([\w-]+)\]")
COUNTED_RULES = ("spawn-model", "sandbox-bypass")  # the rules the switch to deny is measured on
RULES_BLOCK = "Rules (rules-first):"
RULES_HEADING_RE = re.compile(r"^#+\s*Rules\b", re.M | re.I)
ROLE_LINE_RE = re.compile(r"role: ([\w-]+)")
KNOWN_TYPES = {
    "user",
    "assistant",
    "attachment",
    "system",
    "ai-title",
    "pr-link",
    "cost-state",
    "api-request",
    "last-prompt",
    "mode",
    "permission-mode",
    "session-owner",
    "atis-latch",
    "file-history-snapshot",
    "file-history-delta",
    "api-request-shape",
    "api-request-blob",
    "api-request-route",
    "tools-used",
    "queue-operation",
    "relocated",
    "worktree-state",
    "frame-link",
    "artifact-comment-monitor",
    "artifact-autoreact-ledger",
    "fork-context-ref",
    "summary",
    "custom-title",
    "derived-from",
    "data-flow-records",
    "data-flow-incomplete",
}


def is_bash_write(command):
    return any(rx.search(command) for rx in BASH_WRITE_RES)


def text_of(content):
    """A message content (string or blocks) -> its text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == TEXT
        )
    return ""


def read_run(path):
    """-> dict(model, brief, writes, bypasses, rules_start, warnings, unknown, bad): counts from one transcript."""
    run = {
        "model": "",
        "brief": None,
        "writes": {"bash": 0, "edit_write": 0, "serena": 0},
        "bypasses": 0,
        "rules_start": False,
        "warnings": Counter(),
        "unknown": Counter(),
        "bad": 0,
    }
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                r = None
            if not isinstance(r, dict):
                run["bad"] += 1
                continue
            typ, att, msg = r.get("type"), r.get("attachment"), r.get("message")
            if typ not in KNOWN_TYPES:
                run["unknown"][str(typ)] += 1
            if isinstance(att, dict):
                count_attachment(run, att)
            if typ == USER and run["brief"] is None and isinstance(msg, dict):
                run["brief"] = text_of(msg.get("content"))
            if typ == ASSISTANT and isinstance(msg, dict):
                run["model"] = run["model"] or msg.get("model") or ""
                for block in msg.get("content") or []:
                    if isinstance(block, dict) and block.get("type") == TOOL_USE:
                        count_call(run, block.get("name") or "", block.get("input") or {})
    return run


def count_attachment(run, att):
    run["warnings"].update(MARKER_RE.findall(json.dumps(att.get("content"))))
    if att.get("hookEvent") == SUBAGENT_START and RULES_BLOCK in json.dumps(att.get("content")):
        run["rules_start"] = True


def count_call(run, name, inp):
    if name == BASH and isinstance(inp, dict):
        run["writes"]["bash"] += is_bash_write(str(inp.get("command", "")))
        run["bypasses"] += inp.get("dangerouslyDisableSandbox") is True
    elif name in EDIT_TOOLS:
        run["writes"]["edit_write"] += 1
    elif name.startswith("mcp__serena__") and name[len("mcp__serena__") :] in SERENA_WRITES:
        run["writes"]["serena"] += 1


def role_of(agent_type, bundles):
    """-> (name shown, name to look up or None): our prefix is dropped, another plugin's stays and is unlisted."""
    prefix, sep, rest = agent_type.partition(":")
    if not sep:
        return agent_type, agent_type
    return (rest, rest) if prefix in bundles else (agent_type, None)


def opus_outside(run, agent, brief, roles):
    """True when an Opus run is not covered by the row of its agent or by a `role:` line of its brief."""
    if OPUS not in run["model"].lower():
        return False
    if agent is not None:
        if any(r.get("model") == OPUS and agent in r.get("agents", []) for r in roles.values()):
            return False
        first = ROLE_LINE_RE.match((brief or "").lstrip())
        row = roles.get(first.group(1)) if first else None
        if row and row.get("model") == OPUS and agent in row.get("played_by", []):
            return False
    return True


def blank_row():
    return {
        "runs": 0,
        "models": Counter(),
        "writes": {"bash": 0, "edit_write": 0, "serena": 0},
        "bypasses": 0,
        "rules": {"start": 0, "brief": 0, "none": 0},
        "warnings": Counter(),
        "opus_outside": 0,
    }


def add_run(row, run):
    row["runs"] += 1
    row["models"][run["model"] or "unknown"] += 1
    for k, v in run["writes"].items():
        row["writes"][k] += v
    row["bypasses"] += run["bypasses"]
    row["warnings"].update(run["warnings"])
    if run["rules_start"]:
        row["rules"]["start"] += 1
    elif RULES_HEADING_RE.search(run["brief"] or ""):
        row["rules"]["brief"] += 1
    else:
        row["rules"]["none"] += 1


def merge_rows(rows):
    total = blank_row()
    for row in rows:
        total["runs"] += row["runs"]
        total["models"].update(row["models"])
        for k in total["writes"]:
            total["writes"][k] += row["writes"][k]
        total["bypasses"] += row["bypasses"]
        total["warnings"].update(row["warnings"])
        for k in total["rules"]:
            total["rules"][k] += row["rules"][k]
        total["opus_outside"] += row["opus_outside"]
    return total


def select_files(root, days, sessions, now=None):
    """-> (main sessions, subagent transcripts) in the window, or of the named sessions."""
    cutoff = (now or time.time()) - days * 86400

    def keep(p, sid):
        return (sid in sessions) if sessions else p.stat().st_mtime >= cutoff

    mains = [p for p in Path(root).glob("*/*.jsonl") if keep(p, p.stem)]
    subs = [
        p for p in Path(root).glob("*/*/subagents/agent-*.jsonl") if keep(p, p.parent.parent.name)
    ]
    return sorted(mains), sorted(subs)


def read_meta(sub):
    try:
        meta = json.loads(sub.with_suffix(".meta.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    return str(meta.get("agentType") or "general-purpose") if isinstance(meta, dict) else ""


def load_inventory(path):
    """-> (inventory or None, reason it is missing)."""
    if not path:
        return None, "no --inventory given"
    try:
        inv = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(inv.get("roles"), dict):
            raise ValueError("no roles")
        return inv, ""
    except (OSError, ValueError, AttributeError) as e:
        return None, f"cannot read {Path(path).name}: {type(e).__name__}"


def audit_agents(mains, subs, inv):
    """-> report dict: rows per agent type (plus `lead` for warnings in main sessions), total, Opus runs outside."""
    bundles = set((inv or {}).get("bundles", []))
    roles = (inv or {}).get("roles", {})
    rows, outside, unknown, bad = {}, [], Counter(), 0
    lead = blank_row()
    for path in mains:
        run = read_run(path)
        lead["warnings"].update(run["warnings"])
        unknown.update(run["unknown"])
        bad += run["bad"]
    for path in subs:
        run = read_run(path)
        unknown.update(run["unknown"])
        bad += run["bad"]
        shown, looked = role_of(read_meta(path) or "general-purpose", bundles)
        add_run(rows.setdefault(shown, blank_row()), run)
        if inv and opus_outside(run, looked, run["brief"], roles):
            rows[shown]["opus_outside"] += 1
            outside.append({"agent": shown, "id": path.stem.removeprefix("agent-")})
    if lead["warnings"]:
        rows[LEAD] = lead
    total = merge_rows(rows.values())
    spawns = sum(r["runs"] for name, r in rows.items() if name != LEAD)
    warnings = sum(total["warnings"][rule] for rule in COUNTED_RULES)
    line = f"warnings {warnings} of {spawns} spawns ({(100 * warnings / spawns if spawns else 0):.1f} %)"
    return {
        "rows": rows,
        "total": total,
        "opus_outside": outside,
        "spawns": spawns,
        "warnings": warnings,
        "line": line,
        "unknown": unknown,
        "bad": bad,
    }


def render_agents(rep, note):
    def cells(name, r):
        opus = "n/a" if note else str(r["opus_outside"])
        return [
            name,
            str(r["runs"]),
            ",".join(f"{m}={n}" for m, n in sorted(r["models"].items())) or "-",
            str(r["writes"]["bash"]),
            str(r["writes"]["edit_write"]),
            str(r["writes"]["serena"]),
            str(r["bypasses"]),
            str(r["rules"]["start"]),
            str(r["rules"]["brief"]),
            str(r["rules"]["none"]),
            ",".join(f"{k}={v}" for k, v in sorted(r["warnings"].items())) or "-",
            opus,
        ]

    head = [
        "agent",
        "runs",
        "models",
        "bash",
        "edit/write",
        "serena",
        "bypasses",
        "rules:start",
        "rules:brief",
        "rules:none",
        "warnings",
        "opus outside role",
    ]
    table = (
        [head]
        + [cells(n, r) for n, r in sorted(rep["rows"].items())]
        + [cells("total", rep["total"])]
    )
    widths = [max(len(row[i]) for row in table) for i in range(len(head))]
    lines = [
        "  ".join(c.ljust(w) for c, w in zip(row, widths, strict=False)).rstrip() for row in table
    ]
    if note:
        lines.append(f"opus outside role: n/a ({note})")
    lines += [f"opus outside role: {o['agent']} {o['id']}" for o in rep["opus_outside"]]
    return lines + [rep["line"]]


def agents(args):
    mains, subs = select_files(args.root, args.days if args.days is not None else 7, args.session)
    if not mains and not subs:
        print(f"no transcript matches under {args.root}", file=sys.stderr)
        return 1
    inv, note = load_inventory(args.inventory)
    rep = audit_agents(mains, subs, inv)
    if rep["bad"]:
        print(f"warning: {rep['bad']} unparseable lines", file=sys.stderr)
    if rep["unknown"]:
        print(
            "warning: unknown record types: "
            + ", ".join(f"{t}={n}" for t, n in sorted(rep["unknown"].items())),
            file=sys.stderr,
        )
    if args.json:
        rows = {
            n: dict(r, opus_outside="n/a" if note else r["opus_outside"])
            for n, r in rep["rows"].items()
        }
        total = dict(rep["total"], opus_outside="n/a" if note else rep["total"]["opus_outside"])
        out = {
            "rows": rows,
            "total": total,
            "opus_outside": rep["opus_outside"],
            "opus_note": note,
            "spawns": rep["spawns"],
            "warnings": rep["warnings"],
            "line": rep["line"],
        }
        print(json.dumps(out, indent=1))
    else:
        print("\n".join(render_agents(rep, note)))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("agents", help="how the subagents of the last days or of named sessions ran")
    q.add_argument("--root", default=str(Path.home() / ".claude/projects"))
    q.add_argument("--inventory", help="role-inventory.json; without it the Opus column prints n/a")
    q.add_argument("--json", action="store_true")
    pick = q.add_mutually_exclusive_group()
    pick.add_argument("--days", type=float, help="sessions touched in the last n days (default 7)")
    pick.add_argument("--session", nargs="+", help="main session ids")
    q.set_defaults(run=agents)
    p = sub.add_parser("listing", help="the skill listing of the newest main session")
    p.add_argument("--root", default=str(Path.home() / ".claude/projects"))
    p.add_argument("--bundles", help="bundles.yaml; marks the skills whose prefix is a bundle name")
    p.set_defaults(run=listing)
    args = ap.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
