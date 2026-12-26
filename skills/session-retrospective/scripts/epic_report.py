#!/usr/bin/env python3
"""Turn session_digest.py output into per-epic and waste-signal tables.

Usage: epic_report.py DIGEST_DIR [--evidence FILE ...]
       (writes epics.tsv, phases.tsv, time.tsv, rounds.tsv, review-cost.tsv, signals.txt there)

Review cost (review-restructure D-5): per epic, stage, role, lens and risk flag, the runs, units, cost,
findings, accepted and critical, with recall per lens and RECALL MISS / SKIP MISS lines in signals.txt.
A worker round's units and cost come from its agent, shared between the lens rows of that run; old ids
L1-L5 are reported as security, correctness and design. `--evidence` adds the `result:` lines of
Markdown files under `<epic>/evidence/` that no transcript round already has.

Cost per epic is an ESTIMATE: each session's recorded cost is shared out by weighted tokens
(input 1, cache write 2, cache read 0.1, output 5); the model price difference is ignored.
Phase and stage come from the lead's latest mark line; before the first mark, and after an archive or
release skill, phase is a guess from the last skill loaded and the row is labelled `guessed:`.
A subagent keeps the mark in force when it started. Rounds come from result lines (rounds.tsv).
"""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # the digest script beside this one
from session_digest import KV_RE, RESULT_RE, fresh, git_root_of, lines_outside_fences

OLD_LENS = {
    "L1": "security",
    "L2": "correctness",
    "L3": "design",
    "L4": "design",
    "L5": "design",
}  # D-4
INPUTS = ("sessions.jsonl", "agents.jsonl", "events.jsonl")
ROLES = [
    ("review", r"review|lens|\bL[1-5]\b|critic"),
    ("verify", r"verif|check|audit|validat|second|gate|score|cold read"),
    ("build", r"build|implement|fix|stage \d|task \d|write|draft|refactor|migrat"),
    ("explore", r"explor|research|investigat|find|survey|read|inventory|map|analys|diagnos"),
    ("plan", r"plan|shape|design|epic|proposal"),
]
TYPE_ROLE = {
    "code-reviewer": "review",
    "implementer": "build",
    "Explore": "explore",
    "Plan": "plan",
    "epic-planner": "plan",
    "infra-reviewer": "review",
}
SKILL_PHASE = [
    (
        "shape",
        r"brainstorm|epic-planning|opsx:propose|opsx:explore|openspec-propose|openspec-explore|clarity-gate|test-strategy|bdd-gherkin|architecture|conceptual",
    ),
    (
        "deliver",
        r"epic-delivery|opsx:apply|openspec-apply|test-driven|subagent-driven|executing-plans|cosmic-python|debugging",
    ),
    ("review", r"code-review|requesting-code-review|receiving-code-review|verification"),
    ("release", r"release|git-workflow|commit|finishing"),
    ("archive", r"archive|spec-stewardship|opsx:sync|sync-specs"),
]
SPAN_END = r"spec-stewardship|opsx:archive|openspec-archive|meaningfy-release"  # only these end a mark's span (a commit skill does not)
TIME_PART = {
    "llm": "model",
    "bash": "tool",
    "tool": "tool",
    "file": "tool",
    "skill": "tool",
    "ask": "ask",
    "prompt": "idle",
}  # no dispatch: the subagent's own events carry its time
LLM = "llm"  # event kinds
MARK = "mark"
MARK_BAD = "mark-bad"
RESULT = "result"
PROMPT = "prompt"
BASH = "bash"
ASK = "ask"
DISPATCH = "dispatch"
COMPACT = "compact"
FILE = "file"
SKILL = "skill"
READ = "Read"  # the tool of a file event
RISK_RECORDED = " risk=recorded"  # in the text of a mark line
LATE = "late"  # roles of a result line
REVIEWER = "reviewer"
NO_VALUE = "-"  # a field with no value


def role_of(a):
    t = a["type"].split(":")[-1]
    if t in TYPE_ROLE:
        return TYPE_ROLE[t]
    text = a["description"] + " " + a["prompt"][:300]
    return next((r for r, pat in ROLES if re.search(pat, text, re.I)), "other")


def units(e):
    return e["tin"] + 2 * e["cw"] + 0.1 * e["cr"] + 5 * e["out"]


def session_units(events):
    su = Counter()
    for e in events:
        if e["kind"] == LLM:
            su[e["session"]] += units(e)
    return su


def usd_of(e, cost, su):
    """The share of its session's recorded cost that one llm event carries."""
    return cost[e["session"]] * units(e) / su[e["session"]] if su[e["session"]] else 0


def load_inputs(folder):
    """The three digest tables; exit 2 naming the first file that is missing."""
    for name in INPUTS:
        if not (folder / name).is_file():
            print(
                f"epic_report: missing {folder / name}; run session_digest.py first",
                file=sys.stderr,
            )
            sys.exit(2)
    return [[json.loads(line) for line in open(folder / n, encoding="utf-8")] for n in INPUTS]


def _blank_epic():
    return {
        "usd": 0.0,
        "main_usd": 0.0,
        "sub_usd": 0.0,
        "cr": 0,
        "cw": 0,
        "out": 0,
        "calls": 0,
        "sessions": set(),
        "first": "9",
        "last": "",
        "bash_s": 0.0,
        "bash_n": 0,
        "bash_err": 0,
        "ask_s": 0.0,
        "ask_n": 0,
        "roles": Counter(),
        "cmd_s": Counter(),
        "cmd_n": Counter(),
        "phase_usd": Counter(),
        "prompts": 0,
        "compact": 0,
        "time": defaultdict(Counter),
    }


@dataclass
class _Tally:
    """What aggregate carries from one event to the next."""

    agent_role: dict
    cost: dict
    sess_units: Counter
    epics: defaultdict = field(default_factory=lambda: defaultdict(_blank_epic))
    guess: dict = field(default_factory=dict)
    read_paths: Counter = field(default_factory=Counter)
    cmd_repeat: Counter = field(default_factory=Counter)
    lead: dict = field(default_factory=dict)  # session -> the lead's mark in force
    spawn: dict = field(default_factory=dict)  # (session, agent) -> the mark in force at its spawn
    rounds: list = field(default_factory=list)
    rounds_by_key: dict = field(default_factory=dict)
    bad_marks: int = 0


def aggregate(sessions, agents, events):
    """Per-(repo, epic) totals, plus the repeated-command and repeated-read counters."""
    t = _Tally(
        agent_role={(a["session"], a["agent"]): role_of(a) for a in agents},
        cost={s["session"]: s["cost_usd"] for s in sessions},
        sess_units=session_units(events),
    )
    for e in events:
        _add_event(t, e)
    for a in agents:
        mark = t.spawn.get((a["session"], a["agent"]))
        t.epics[(a["repo"], mark[0] if mark else a["epic"] or "(no epic)")]["roles"][
            role_of(a)
        ] += 1
    return (
        sorted(t.epics.items(), key=lambda kv: -kv[1]["usd"]),
        t.cost,
        t.cmd_repeat,
        t.read_paths,
        t.rounds,
        t.bad_marks,
    )


def _mark_in_force(t, e):
    """The mark an event falls under; a lead's mark or skill moves what is in force first."""
    sid, k = e["session"], e["kind"]
    if e["agent"]:  # a subagent keeps what was in force at its spawn, for its whole life (D-2)
        return t.spawn.setdefault((sid, e["agent"]), t.lead.get(sid))
    if k == MARK:
        t.lead[sid] = (e["name"], e["phase"], e["stage"], RISK_RECORDED in e["text"])
    elif k in ("skill", "slash"):
        g = next((p for p, pat in SKILL_PHASE if re.search(pat, e["name"], re.I)), None)
        t.guess[sid] = g or t.guess.get(sid, "unmarked")
        if re.search(SPAN_END, e["name"], re.I):  # the mark's span ends; back to the guess (DEC-4)
            t.lead[sid] = None
    return t.lead.get(sid)


def _add_event(t, e):
    sid, k = e["session"], e["kind"]
    mark = _mark_in_force(t, e)
    epic = mark[0] if mark else e["epic"] or "(no epic)"
    ph, stage = (mark[1], mark[2]) if mark else ("guessed:" + t.guess.get(sid, "unmarked"), "-")
    if k == MARK_BAD:
        t.bad_marks += 1
    elif k == RESULT:
        add_round(t.rounds, t.rounds_by_key, e, epic, bool(mark and mark[3]))
    x = t.epics[(e["repo"], epic)]
    x["sessions"].add(sid)
    if e["ts"]:
        x["first"], x["last"] = min(x["first"], e["ts"]), max(x["last"], e["ts"])
    who = ph + "/" + t.agent_role.get((sid, e["agent"]), "other") if e["agent"] else ph
    if k in TIME_PART:
        x["time"][(who, stage)][TIME_PART[k]] += max(
            e.get("idle_s" if k == PROMPT else "dur_s") or 0, 0
        )
    _count_event(t, x, e, (who, stage))


def _count_event(t, x, e, where):
    sid, k = e["session"], e["kind"]
    if k == LLM:
        usd = usd_of(e, t.cost, t.sess_units)
        x["usd"] += usd
        x["sub_usd" if e["agent"] else "main_usd"] += usd
        x["cr"] += e["cr"]
        x["cw"] += e["cw"]
        x["out"] += e["out"]
        x["calls"] += 1
        x["phase_usd"][where] += usd
    elif k == BASH:
        x["bash_s"] += e["dur_s"] or 0
        x["bash_n"] += 1
        x["bash_err"] += e["err"]
        x["cmd_s"][e["name"]] += e["dur_s"] or 0
        x["cmd_n"][e["name"]] += 1
        t.cmd_repeat[(sid, e["agent"], e["text"])] += 1
    elif k == ASK:
        x["ask_s"] += e["dur_s"] or 0
        x["ask_n"] += 1
    elif k == DISPATCH and not e["agent"]:
        pass
    elif k == PROMPT:
        x["prompts"] += 1
    elif k == COMPACT:
        x["compact"] += 1
    elif k == FILE and e["name"] == READ:
        t.read_paths[(sid, e["agent"], e["text"])] += 1


def add_round(rounds, by_key, e, epic, risk=False):
    """D-3: a worker line (accepted=-) opens round n of its key; a lead line (a number) fills the latest open round.
    D-5: a late line (lead only) is a round of its own, keyed on its source; `critical` defaults to `accepted`
    and is capped at it (`capped` marks the cap for the warnings)."""
    kv, late = e["kv"], e["name"] == LATE
    if late and e["agent"]:
        return
    key = (e["session"], e["stage"], e["name"], kv.get("lens", "-"), kv.get("source", "-"))
    acc, same = kv.get("accepted", "-"), by_key.setdefault(key, [])
    crit, capped = "-", False
    if acc.isdigit():
        want = int(kv["critical"]) if kv.get("critical", "").isdigit() else int(acc)
        crit, capped = str(min(want, int(acc))), want > int(acc)
    fields = {
        "findings": kv.get("findings", "-"),
        "accepted": acc,
        "verdict": kv.get("verdict", "-"),
        "critical": crit,
        "capped": capped,
    }

    def new(lead):
        return {
            "repo": e["repo"],
            "epic": epic,
            "session": e["session"],
            "stage": e["stage"],
            "role": e["name"],
            "lens": key[3],
            "round": len(same) + 1,
            **fields,
            "lead": lead,
            "agent": e["agent"],
            "source": key[4],
            "risk": risk,
        }

    if e["agent"] and acc == NO_VALUE:
        same.append(new(False))
        rounds.append(same[-1])
    elif not e["agent"] and acc.isdigit():
        if any(
            r["lead"] and all(r[k] == v for k, v in fields.items()) for r in same
        ):  # a repeat in a PR edit
            return
        open_round = next((r for r in reversed(same) if r["accepted"] == NO_VALUE), None)
        if open_round:
            open_round.update({k: v for k, v in fields.items() if v != NO_VALUE}, lead=True)
        else:
            same.append(new(True))
            rounds.append(same[-1])


ROUND_COLS = (
    "repo",
    "epic",
    "session",
    "stage",
    "role",
    "lens",
    "round",
    "findings",
    "accepted",
    "verdict",
)


def write_tables(folder, rows, rounds=()):
    with fresh(folder / "rounds.tsv") as f:
        f.write("\t".join(ROUND_COLS) + "\n")
        for r in rounds:
            f.write("\t".join(str(r[c]) for c in ROUND_COLS) + "\n")
    with fresh(folder / "epics.tsv") as f:
        f.write(
            "repo\tepic\tfirst\tlast\tsessions\test_usd\tmain_usd\tsub_usd\tcalls\tcache_read_M\tcache_write_M\tout_M\tprompts\tcompactions\t"
            "bash_n\tbash_h\tbash_err\task_n\task_wait_h\tagents\troles\ttop_cmds_by_time\n"
        )
        for (repo, epic), x in rows:
            cmds = "; ".join(
                f"{c} {x['cmd_n'][c]}x {s / 60:.0f}m" for c, s in x["cmd_s"].most_common(5)
            )
            f.write(
                "\t".join(
                    map(
                        str,
                        [
                            repo,
                            epic,
                            x["first"][:10],
                            x["last"][:10],
                            len(x["sessions"]),
                            round(x["usd"]),
                            round(x["main_usd"]),
                            round(x["sub_usd"]),
                            x["calls"],
                            round(x["cr"] / 1e6),
                            round(x["cw"] / 1e6, 1),
                            round(x["out"] / 1e6, 2),
                            x["prompts"],
                            x["compact"],
                            x["bash_n"],
                            round(x["bash_s"] / 3600, 1),
                            x["bash_err"],
                            x["ask_n"],
                            round(x["ask_s"] / 3600, 1),
                            sum(x["roles"].values()),
                            dict(x["roles"].most_common()),
                            cmds,
                        ],
                    )
                )
                + "\n"
            )
    with fresh(folder / "phases.tsv") as f:
        f.write("repo\tepic\tphase\tstage\test_usd\n")
        for (repo, epic), x in rows:
            for (ph, stage), usd in x["phase_usd"].most_common():
                if usd >= 1:
                    f.write(f"{repo}\t{epic}\t{ph}\t{stage}\t{usd:.0f}\n")


def write_time(folder, rows):
    """time.tsv: hours per epic (repos merged, archive date dropped), phase with role, and stage."""
    total = defaultdict(Counter)
    for (_repo, epic), x in rows:
        for (who, stage), parts in x["time"].items():
            total[(re.sub(r"^\d{4}-\d{2}-\d{2}-", "", epic), stage, who)].update(parts)
    with fresh(folder / "time.tsv") as f:
        f.write("epic\tphase\tstage\tmodel_h\ttool_h\task_h\tidle_h\n")
        for (epic, stage, who), parts in sorted(total.items()):
            if any(parts.values()):
                f.write(
                    "\t".join(
                        [
                            epic,
                            who,
                            stage,
                            *(f"{parts[p] / 3600:.2f}" for p in ("model", "tool", "ask", "idle")),
                        ]
                    )
                    + "\n"
                )


def agent_usage(sessions, agents, events):
    """(session, agent) -> (weighted units, estimated cost): units from agents.jsonl, cost from the agent's llm events."""
    cost, su, usd = (
        {s["session"]: s["cost_usd"] for s in sessions},
        session_units(events),
        Counter(),
    )
    for e in events:
        if e["kind"] == LLM and e["agent"]:
            usd[(e["session"], e["agent"])] += usd_of(e, cost, su)
    return {
        (a["session"], a["agent"]): (
            units({"tin": a["in"], "cw": a["cache_write"], "cr": a["cache_read"], "out": a["out"]}),
            usd[(a["session"], a["agent"])],
        )
        for a in agents
    }


def evidence_rounds(files):
    """Rounds from the `result:` lines outside fences of evidence files; the epic is the folder holding `evidence/`."""
    rounds, by_key = [], {}
    for f in map(Path, files):
        epic = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", f.resolve().parent.parent.name)
        for line in lines_outside_fences(f.read_text(encoding="utf-8")):
            if RESULT_RE.match(line):
                kv = {k: v.strip("`\"'") for k, v in KV_RE.findall(line)}
                add_round(
                    rounds,
                    by_key,
                    {
                        "repo": "-",
                        "session": "evidence:" + epic,
                        "agent": "",
                        "stage": kv["stage"],
                        "name": kv["role"],
                        "kv": kv,
                    },
                    epic,
                )
    return rounds


def _num(v):
    return int(v) if v.isdigit() else 0


def _ident(r):
    return (r["epic"], r["stage"], r["role"], r["lens"], r["source"])


def _who(r):
    return (r["session"], r["agent"])


def _lenses(r):
    return list(dict.fromkeys(OLD_LENS.get(t, t) for t in r["lens"].split("+")))


def _where(r):
    return f"{r['epic']} stage={r['stage']} role={r['role']} lens={'+'.join(_lenses(r))}"


def cost_rows(rounds, usage, evidence=()):
    """One row per (round, new lens id). A run's units and cost are shared by the rows of its agent; the counts of
    a split old group sit on its first id. An evidence row with a transcript twin is dropped; warnings are counted.
    `gaps` names the runs whose 0 is not a measured 0: no lead count, or tokens but no recorded cost."""

    def expand(rs):
        parts = [(r, i, lens) for r in rs for i, lens in enumerate(_lenses(r))]
        n = Counter(_who(r) for r, _, _ in parts if _who(r) in usage)
        return [
            {
                **{c: r[c] for c in ("epic", "stage", "role", "source", "risk")},
                "lens": lens,
                "units": usage[_who(r)][0] / n[_who(r)] if _who(r) in usage else None,
                "usd": usage[_who(r)][1] / n[_who(r)] if _who(r) in usage else None,
                **{c: _num(r[c]) if i == 0 else 0 for c in ("findings", "accepted", "critical")},
            }
            for r, i, lens in parts
        ]

    rows = expand(rounds)
    twins = {_ident(r) for r in rows}
    rows += [r for r in expand(evidence) if _ident(r) not in twins]
    warn = sum(r["capped"] for r in [*rounds, *evidence])
    warn += sum(r["role"] != LATE and _who(r) not in usage for r in rounds)
    gaps = ["NO COUNT: " + _where(r) for r in rounds if r["accepted"] == NO_VALUE]
    gaps += [
        "NO COST: " + _where(r)
        for r in rounds
        if usage.get(_who(r), (0, 0))[0] and not usage[_who(r)][1]
    ]
    return rows, warn + len(gaps), gaps


REVIEW_COLS = (
    "epic",
    "stage",
    "role",
    "lens",
    "risk",
    "runs",
    "units",
    "cost",
    "findings",
    "accepted",
    "critical",
)


def review_table(rows):
    """Rows summed per epic, stage, role, lens and risk flag; units and cost stay `-` while no row has them."""
    agg = {}
    for r in rows:
        a = agg.setdefault(
            (r["epic"], r["stage"], r["role"], r["lens"], "risk" if r["risk"] else "-"),
            {"runs": 0, "units": None, "usd": None, "findings": 0, "accepted": 0, "critical": 0},
        )
        a["runs"] += 1
        for c in ("units", "usd"):
            a[c] = a[c] if r[c] is None else (a[c] or 0) + r[c]
        for c in ("findings", "accepted", "critical"):
            a[c] += r[c]
    return [
        [
            *k,
            a["runs"],
            "-" if a["units"] is None else round(a["units"]),
            "-" if a["usd"] is None else f"{a['usd']:.2f}",
            a["findings"],
            a["accepted"],
            a["critical"],
        ]
        for k, a in sorted(agg.items())
    ]


def write_review(folder, table):
    with fresh(folder / "review-cost.tsv") as f:
        f.write("\t".join(REVIEW_COLS) + "\n")
        for row in table:
            f.write("\t".join(map(str, row)) + "\n")


def review_lines(rows, warn, gaps):
    """The REVIEW COST block of signals.txt: totals, recall per epic and lens, the miss and gap lines, the warning count."""
    out = ["\nREVIEW COST: per epic runs, units, cost, findings, accepted, critical"]
    for epic in sorted({r["epic"] for r in rows}):
        rs = [r for r in rows if r["epic"] == epic]
        u, c = (
            [r["units"] for r in rs if r["units"] is not None],
            [r["usd"] for r in rs if r["usd"] is not None],
        )
        out.append(
            f"  {epic} runs={len(rs)} units={round(sum(u)) if u else '-'} cost={f'{sum(c):.2f}' if c else '-'} findings={sum(r['findings'] for r in rs)} "
            f"accepted={sum(r['accepted'] for r in rs)} critical={sum(r['critical'] for r in rs)}"
        )
        for lens in sorted(
            {r["lens"] for r in rs if r["role"] in ("reviewer", "late") and r["lens"] != NO_VALUE}
        ):
            got, late = (
                sum(r["critical"] for r in rs if r["lens"] == lens and r["role"] == role)
                for role in ("reviewer", "late")
            )
            out.append(
                f"  recall epic={epic} lens={lens} "
                + (f"{got / (got + late):.2f} ({got}/{got + late})" if got + late else "-")
            )
    covered = defaultdict(set)
    for r in rows:
        if r["role"] == REVIEWER:
            covered[(r["epic"], r["stage"])].add(r["lens"])
    for r in sorted(
        (r for r in rows if r["role"] == LATE and r["critical"]),
        key=lambda r: (r["epic"], r["stage"], r["lens"], r["source"]),
    ):
        seen = covered.get((r["epic"], r["stage"]))
        where = f"{r['epic']} stage={r['stage']} lens={r['lens']} source={r['source']}"
        if not seen:
            out.append("SKIP MISS: " + where)
        elif r["lens"] in ("correctness", "design") and r["lens"] in seen:
            out.append("RECALL MISS: " + where)
    return [*out, *gaps, f"warnings: {warn}"]


@dataclass
class _Signals:
    """What signals.txt is written from."""

    sessions: list
    agents: list
    events: list
    rows: list
    cost: dict
    cmd_repeat: Counter
    read_paths: Counter
    rounds: Iterable = ()
    bad_marks: int = 0
    review: Iterable = ()


def _med(v):
    return sorted(v)[len(v) // 2] if v else 0


def _signal_cost(p, s):
    tot = sum(s.cost.values())
    p(f"TOTAL recorded cost ${tot:.0f} over {len(s.sessions)} sessions, {len(s.agents)} subagents")
    ph = Counter()
    for _, x in s.rows:
        for (name, _stage), usd in x["phase_usd"].items():
            ph[name] += usd
    p("\nEST. COST BY PHASE/ROLE (all repos)")
    for k, v in ph.most_common(25):
        p(f"  {v:7.0f}  {f'{100 * v / tot:4.1f}%' if tot else '   -'}  {k}")
    guessed, spent = sum(v for k, v in ph.items() if k.startswith("guessed:")), sum(ph.values())
    p(f"guessed share of cost: {f'{100 * guessed / spent:.0f}%' if spent else '-'}")
    p(f"malformed mark lines: {s.bad_marks}")


def _signal_rounds(p, rounds):
    p("\nREVIEW ROUNDS BY ROLE: rounds, findings, accepted (rounds with a lead count)")
    for role in sorted({r["role"] for r in rounds}):
        rs = [r for r in rounds if r["role"] == role]

        def num(key, rs=rs):
            return sum(int(r[key]) for r in rs if r[key].isdigit())

        p(
            f"  {role:9} rounds={len(rs):3} findings={num('findings'):4} accepted={num('accepted'):4}"
        )


def _signal_context(p, sessions, agents):
    p(
        "\nFIXED CONTEXT: tokens in the FIRST call (instructions + tools + skills listing), median by repo"
    )
    by = defaultdict(list)
    for s in sessions:
        if s["main"]["first_ctx"]:
            by[("main", s["repo"])].append(s["main"]["first_ctx"])
    for a in agents:
        if a["first_ctx"]:
            by[("sub:" + a["type"].split(":")[-1], a["repo"])].append(a["first_ctx"])
    for k, v in sorted(by.items(), key=lambda kv: -len(kv[1]))[:40]:
        p(f"  {k[0]:28} {k[1]:24} n={len(v):4} median={_med(v):7} max={max(v):7}")


def _signal_roles(p, agents):
    p("\nSUBAGENTS BY ROLE: count, median duration, median total input per agent, median calls")
    br = defaultdict(list)
    for a in agents:
        br[role_of(a)].append(a)
    for r, v in sorted(br.items(), key=lambda kv: -len(kv[1])):
        p(
            f"  {r:8} n={len(v):4} dur_med={_med([a['dur_s'] or 0 for a in v]) / 60:5.1f}m calls_med={_med([a['calls'] for a in v]):3} "
            f"input_med={_med([a['in'] + a['cache_read'] + a['cache_write'] for a in v]) / 1e6:5.2f}M prompt_med={_med([a['prompt_chars'] for a in v])} report_med={_med([a['report_chars'] for a in v])}"
        )


def _signal_commands(p, s):
    cs, cn, ce = Counter(), Counter(), Counter()
    for e in s.events:
        if e["kind"] == BASH:
            cs[e["name"]] += e["dur_s"] or 0
            cn[e["name"]] += 1
            ce[e["name"]] += e["err"]
    p("\nCOMMANDS BY TOTAL TIME: hours, runs, mean s, errors")
    for c, secs in cs.most_common(30):
        p(f"  {secs / 3600:6.1f}h {cn[c]:6} {secs / cn[c]:7.1f}s err={ce[c]:5}  {c}")
    p("\nSAME COMMAND RE-RUN IN ONE AGENT (top 25)")
    for (sid, ag, cmd), n in s.cmd_repeat.most_common(25):
        p(f"  {n:4}x {sid[:8]} {ag[:6] or 'main':6} {cmd[:140]!r}")
    p("\nSAME FILE READ REPEATEDLY BY ONE AGENT (top 20)")
    for (sid, ag, path), n in s.read_paths.most_common(20):
        p(f"  {n:4}x {sid[:8]} {ag[:6] or 'main':6} {path[-110:]}")
    sk = Counter(e["name"] for e in s.events if e["kind"] == SKILL)
    p("\nSKILLS LOADED")
    for k, v in sk.most_common(30):
        p(f"  {v:4} {k}")


def write_signals(folder, s):
    with fresh(folder / "signals.txt") as f:
        p = partial(print, file=f)
        _signal_cost(p, s)
        _signal_rounds(p, s.rounds)
        _signal_context(p, s.sessions, s.agents)
        _signal_roles(p, s.agents)
        _signal_commands(p, s)
        for line in s.review:
            p(line)


def main(digest_dir, evidence=()):
    folder = Path(digest_dir)
    tree = git_root_of(folder)
    if tree:  # the report writes beside the digest, so the digest's rule holds here too (D-5)
        print(
            f"digest folder is inside a git working tree: {tree}; move it outside", file=sys.stderr
        )
        sys.exit(2)
    for f in evidence:  # every input is checked before anything is written
        if not Path(f).is_file():
            print(f"epic_report: evidence file not found: {f}", file=sys.stderr)
            sys.exit(2)
    sessions, agents, events = load_inputs(folder)
    rows, cost, cmd_repeat, read_paths, rounds, bad_marks = aggregate(sessions, agents, events)
    spent, warn, gaps = cost_rows(
        rounds, agent_usage(sessions, agents, events), evidence_rounds(evidence)
    )
    write_tables(folder, rows, rounds)
    write_time(folder, rows)
    write_review(folder, review_table(spent))
    write_signals(
        folder,
        _Signals(
            sessions,
            agents,
            events,
            rows,
            cost,
            cmd_repeat,
            read_paths,
            rounds,
            bad_marks,
            review_lines(spent, warn, gaps),
        ),
    )
    print(
        f"{len(rows)} epic rows -> {folder}/epics.tsv, phases.tsv, time.tsv, rounds.tsv, review-cost.tsv, signals.txt"
    )


def cli(argv=None):
    ap = argparse.ArgumentParser(
        description="Per-epic cost and waste signals from a session_digest.py folder."
    )
    ap.add_argument("digest", help="the digest folder")
    ap.add_argument(
        "--evidence",
        nargs="+",
        default=[],
        metavar="FILE",
        help="Markdown files whose result lines are counted",
    )
    a = ap.parse_args(argv)
    main(a.digest, a.evidence)


if __name__ == "__main__":
    cli()
