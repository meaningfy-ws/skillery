"""Markdown and JSON from a Report (D-2). No logic of the checks."""
import json
from dataclasses import asdict

CUT = 10  # flags shown per (check, change) in Markdown
HEADER_CUT = 120
CHANGE_KEYS = ("id", "shaped", "last_touch", "ticks", "last_run", "recommended", "position", "header")
FLAG_KEYS = ("check", "change", "evidence", "detail")


def _change(change):
    row = asdict(change)
    row["ticks"] = f"{row.pop('ticked')}/{row.pop('tasks')}"
    return {key: row[key] for key in CHANGE_KEYS}


def _sorted_flags(report):
    return sorted(report.flags, key=lambda f: (f.check, f.change))  # stable: a service may order its own group


def as_json(report):
    data = {
        "changes": [_change(c) for c in report.changes],
        "flags": [asdict(f) for f in _sorted_flags(report)],
        "skips": [asdict(s) for s in sorted(report.skips)],
        "trace_lines": {"with_trace": report.trace_lines[0], "commits": report.trace_lines[1]},
    }
    return json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def _cell(value):
    return (str(value) or "—").replace("|", "\\|")


def _table(keys, rows):
    out = ["| " + " | ".join(keys) + " |", "|" + "---|" * len(keys)]
    out += ["| " + " | ".join(_cell(row[k]) for k in keys) + " |" for row in rows]
    return out


def _cut_header(row):
    text = row["header"]
    return {**row, "header": text[:HEADER_CUT] + "…" if len(text) > HEADER_CUT else text}


def markdown(report):
    out = ["# Portfolio facts", "", "## Skipped", ""]
    out += [f"- {s.check}: {s.reason}" for s in sorted(report.skips)] or ["- none"]
    out += ["", f"Trace lines: {report.trace_lines[0]} of {report.trace_lines[1]} commits", "", "## Changes", ""]
    out += _table(CHANGE_KEYS, [_cut_header(_change(c)) for c in report.changes])
    shown, count, more = [], {}, {}
    for flag in _sorted_flags(report):
        group = (flag.check, flag.change)
        count[group] = count.get(group, 0) + 1
        if count[group] <= CUT:
            shown.append(asdict(flag))
        else:
            more[group] = more.get(group, 0) + 1
    out += ["", "## Flags", ""] + _table(FLAG_KEYS, shown)
    out += [f"\n{check} {change}: and {n} more (--json)" for (check, change), n in more.items()]
    return "\n".join(out) + "\n"
