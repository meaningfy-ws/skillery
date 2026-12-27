"""Pins of epic_report.py: what it writes today, on the lines a cleaning changes."""

import importlib.util
import json
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/session-retrospective/scripts/epic_report.py"


def load():
    spec = importlib.util.spec_from_file_location("epic_report_present", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def event(kind, agent="", **extra):
    return {
        "ts": "2026-01-01T00:00:01Z",
        "session": "s1",
        "agent": agent,
        "kind": kind,
        "name": "",
        "text": "",
        "dur_s": None,
        "err": False,
        "epic": "",
        "repo": "demo",
        "tin": 1,
        "cw": 0,
        "cr": 0,
        "out": 1,
        **extra,
    }


def report(folder, events):
    sessions = [{"session": "s1", "repo": "demo", "cost_usd": 1.0, "main": {"first_ctx": 0}}]
    for name, records in (("sessions", sessions), ("agents", []), ("events", events)):
        (folder / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records))
    load().main(folder)


def test_the_signals_of_a_small_digest_are_written_in_this_order(tmp_path):
    read = event("file", name="Read", text="/work/demo/notes.md")
    report(
        tmp_path,
        [
            event("llm"),
            event("bash", name="make", text="make test", dur_s=7200, err=True),
            event("bash", name="make", text="make test", dur_s=3600),
            read,
            read,
            event("file", name="Edit", text="/work/demo/notes.md"),
            event("skill", name="epic-delivery"),
            event("prompt", idle_s=5),
        ],
    )
    assert (tmp_path / "signals.txt").read_text() == SIGNALS


def test_a_late_result_line_of_a_subagent_is_no_round(tmp_path):
    late = {"kv": {"accepted": "1", "source": "pr"}, "name": "late", "stage": "2"}
    report(tmp_path, [event("result", agent="a1", **late)])
    assert (tmp_path / "rounds.tsv").read_text().splitlines()[1:] == []
    report(tmp_path, [event("result", **late)])
    assert (tmp_path / "rounds.tsv").read_text().splitlines()[1:] == [
        "demo\t(no epic)\ts1\t2\tlate\t-\t1\t-\t1\t-"
    ]


SIGNALS = """\
TOTAL recorded cost $1 over 1 sessions, 0 subagents

EST. COST BY PHASE/ROLE (all repos)
        1  100.0%  guessed:unmarked
guessed share of cost: 100%
malformed mark lines: 0

REVIEW ROUNDS BY ROLE: rounds, findings, accepted (rounds with a lead count)

FIXED CONTEXT: tokens in the FIRST call (instructions + tools + skills listing), median by repo

SUBAGENTS BY ROLE: count, median duration, median total input per agent, median calls

COMMANDS BY TOTAL TIME: hours, runs, mean s, errors
     3.0h      2  5400.0s err=    1  make

SAME COMMAND RE-RUN IN ONE AGENT (top 25)
     2x s1 main   'make test'

SAME FILE READ REPEATEDLY BY ONE AGENT (top 20)
     2x s1 main   /work/demo/notes.md

SKILLS LOADED
     1 epic-delivery

REVIEW COST: per epic runs, units, cost, findings, accepted, critical
warnings: 0
"""
