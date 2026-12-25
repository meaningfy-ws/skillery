"""The portfolio facts services and renderers on in-memory fakes (epic-portfolio-review D-2, D-11)."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "skills/epic-portfolio-review/scripts"))

from portfolio import render  # noqa: E402
from portfolio.models import Change, Commit, Deletion, Flag, Issue, Line, Report, Skip, Unavailable  # noqa: E402
from portfolio.services import references, status, tickets  # noqa: E402
from portfolio.services.report import build_report  # noqa: E402


class FakeSpine:
    """Rows per change id; every port method answers from them."""

    def __init__(self, archive=(), names=(), agents=(), folders=(), **rows):
        self.rows, self.archive, self.names = rows, list(archive), list(names)
        self.agents, self.folders = list(agents), list(folders)

    def _row(self, change, key, default):
        return self.rows.get(change, {}).get(key, default)

    def changes(self):
        return sorted(self.rows)

    def header(self, change):
        return self._row(change, "header", [Line(f"{change}/proposal.md", 1, f"# EPIC: {change}")])

    def ticks(self, change):
        return self._row(change, "ticks", {})

    def last_run_line(self, change):
        return self._row(change, "last_run", None)

    def recommendation_lines(self, change):
        return self._row(change, "recommended", [])

    def scope_text(self, change):
        return self._row(change, "scope", [])

    def handover_next(self, change):
        return self._row(change, "next", [])

    def folders_without_proposal(self):
        return self.folders

    def archived(self):
        return self.archive

    def skill_names(self):
        return self.names

    def agent_names(self):
        return self.agents

    def mod_names(self):
        return []


class FakeHistory:
    def __init__(self, shaped=None, trace=None, deleted=None, broken=None):
        self._shaped, self._trace, self._deleted = shaped, trace or {}, deleted or {}
        self._broken = (
            broken  # a reason: every method then raises Unavailable, as the git adapter does
        )

    def _up(self):
        if self._broken:
            raise Unavailable(self._broken)

    def shaped(self, change):
        self._up()
        return "2026-12-01" if self._shaped is None else self._shaped.get(change)

    def last_touch(self, change):
        self._up()
        return "2026-12-02"

    def trace_commits(self, change):
        self._up()
        return self._trace.get(change, [])

    def trace_count(self):
        self._up()
        return 4, 26

    def deleted_lines(self, path, issue):
        self._up()
        return self._deleted.get((path, issue), [])


class FakeRoadmap:
    def __init__(self, issues=(), no_issues=None, no_position=None):
        self._issues, self._no_issues, self._no_position = list(issues), no_issues, no_position

    def issues(self):
        if self._no_issues:
            raise Unavailable(self._no_issues)
        return self._issues

    def position(self, change):
        if self._no_position:
            raise Unavailable(self._no_position)
        return "wave 1"


def a_report():
    spine = FakeSpine(
        b={},
        a={
            "header": [
                Line("a/proposal.md", 1, "# EPIC: a"),
                Line("a/proposal.md", 2, "not yet gated"),
            ],
            "ticks": {"1.1": True, "1.2": False},
            "last_run": Line("a/evidence/clarity-gate.md", 3, "run 1, 2026-12-01, 9.0/10, pass"),
            "recommended": [Line("a/design.md", 4, "by recommendation")],
        },
    )
    return build_report(spine, FakeHistory(), FakeRoadmap())


def test_report_columns():
    report = a_report()
    assert [c.id for c in report.changes] == ["a", "b"]
    assert report.changes[0] == Change(
        id="a",
        shaped="2026-12-01",
        last_touch="2026-12-02",
        ticked=1,
        tasks=2,
        last_run="run 1, 2026-12-01, 9.0/10, pass",
        recommended=1,
        position="wave 1",
        header="# EPIC: a not yet gated",
    )
    assert report.trace_lines == (4, 26) and report.skips == ()
    assert [(f.check, f.change) for f in report.flags] == [
        ("PF-1", "a")
    ]  # "not yet gated" over a passed gate


def tables(markdown):
    """Header cells of each Markdown table, by the heading above it."""
    found, heading = {}, None
    for line in markdown.splitlines():
        if line.startswith("## "):
            heading = line[3:]
        elif line.startswith("| ") and heading not in found:
            found[heading] = [c.strip() for c in line.strip("|").split("|")]
    return found


def test_markdown_and_json_carry_the_same_keys():
    report = Report(
        changes=a_report().changes,
        flags=(Flag("PF-1", "a", "a/proposal.md:2", "gated"),),
        skips=(Skip("PF-5", "no roadmap file"),),
        trace_lines=(4, 26),
    )
    data = json.loads(render.as_json(report))
    markdown = render.markdown(report)
    assert sorted(tables(markdown)["Changes"]) == sorted(
        data["changes"][0]
    )  # JSON keys are sorted (D-2)
    assert sorted(tables(markdown)["Flags"]) == sorted(data["flags"][0])
    assert set(data) == {"changes", "flags", "skips", "trace_lines"}
    assert "PF-5" in markdown and "no roadmap file" in markdown and "4 of 26" in markdown
    assert render.as_json(report) == render.as_json(report) and render.as_json(report).endswith(
        "}\n"
    )


def test_markdown_cut_keeps_evidence():
    flags = tuple(
        Flag("PF-4", "orca-binding", f"openspec/changes/archive/2026-12-{n:02d}-s{n}", f"s{n}")
        for n in range(1, 13)
    )
    report = Report(changes=a_report().changes, flags=flags)
    markdown = render.markdown(report)
    shown = [line for line in markdown.splitlines() if line.startswith("| PF-4")]
    assert len(shown) == 10 and all("archive/2026-12-" in line for line in shown)
    assert "and 2 more (--json)" in markdown
    assert len(json.loads(render.as_json(report))["flags"]) == 12
    assert all(f["evidence"] for f in json.loads(render.as_json(report))["flags"])


def flags_of(check, spine, history=None, roadmap=None):
    return check(spine, history or FakeHistory(), roadmap or FakeRoadmap())


def lines(path, *texts):
    return [Line(path, n, text) for n, text in enumerate(texts, 1)]


PASS = Line("gate.md", 3, "run 2, 2026-12-15, 9.0/10, pass (planner, inline)")
FAIL = Line("gate.md", 5, "run 1, 2026-12-15, 8.5/10, fail (gate-runner)")


def test_pf1_flags_a_header_behind_a_passed_gate():
    spine = FakeSpine(
        **{
            "dependency-lint": {
                "header": lines(
                    "dl/proposal.md",
                    "<!-- STATUS: SHAPED. Plan attack and",
                    "     gate run 1 wait for the lead -->",
                ),
                "last_run": PASS,
            },
            "evaluate-catalogue": {
                "header": lines("ec/proposal.md", "# EPIC", "", "text, not yet gated, more"),
                "last_run": PASS,
            },
            "control-clean": {
                "header": lines("cc/proposal.md", "# EPIC", "PLAN gated, gate passed"),
                "last_run": PASS,
            },
            "failed": {"header": lines("f/proposal.md", "# EPIC: not gated"), "last_run": FAIL},
            "no-log": {"header": lines("n/proposal.md", "# EPIC: not gated")},
        }
    )
    flags = flags_of(status.pf1, spine)
    assert [(f.check, f.change) for f in flags] == [
        ("PF-1", "dependency-lint"),
        ("PF-1", "evaluate-catalogue"),
    ]
    assert (
        flags[0].evidence == "dl/proposal.md:2; gate.md:3"
        and flags[1].evidence == "ec/proposal.md:3; gate.md:3"
    )
    assert (
        "gate run 1 wait" in flags[0].detail
        and "run 2, 2026-12-15, 9.0/10, pass" in flags[0].detail
    )


def test_pf1_reads_the_verdict_of_a_gap_check():
    for verdict, flagged in (
        ("4 of 4 gaps closed, pass", True),
        ("3 of 4 gaps closed, fail", False),
    ):
        run = Line("gate.md", 4, f"run 1, 2026-12-25, gap check of 8.7/10: {verdict}")
        spine = FakeSpine(
            **{"a": {"header": lines("a/proposal.md", "# EPIC: not gated"), "last_run": run}}
        )
        assert bool(flags_of(status.pf1, spine)) is flagged


def test_pf1_reads_the_unscored_pass_of_a_tiny_plan():
    for verdict, flagged in (
        ("14 of 14 items hold, pass", True),
        ("12 of 14 items hold, fail", False),
    ):
        run = Line("gate.md", 1, f"run 1, 2026-12-26, unscored: {verdict}")
        spine = FakeSpine(
            **{"a": {"header": lines("a/proposal.md", "# EPIC: not gated"), "last_run": run}}
        )
        assert bool(flags_of(status.pf1, spine)) is flagged


def test_pf2_flags_work_landed_in_an_open_folder():
    done = {"1.1": True, "1.2": True}
    spine = FakeSpine(
        **{
            "all-ticked": {
                "ticks": done,
                "scope": lines("at/tasks.md", "## 1. S", "- [x] 1.1 a", "- [x] 1.2 b"),
            },
            "roadmap-status-label": {"ticks": {"1.1": False}},
            "working": {"ticks": {"1.1": True, "1.2": False}},
            "no-tasks": {},
            "todos-only": {"ticks": {}},
        }
    )
    code = Commit("a1b2c3d4", "tools/roadmap/derive.py")
    history = FakeHistory(trace={"roadmap-status-label": [code], "working": [code], "no-tasks": []})
    flags = flags_of(status.pf2, spine, history)
    assert [(f.change, f.evidence) for f in flags] == [
        ("all-ticked", "at/tasks.md:3"),
        ("roadmap-status-label", "a1b2c3d4 tools/roadmap/derive.py"),
    ]
    assert "all 2 tasks ticked" in flags[0].detail and "a1b2c3d4" in flags[1].detail


def skip_spine():
    """One change that PF-1, PF-7 and PF-8 flag with no git and no roadmap, and PF-2's commit half would flag."""
    return FakeSpine(
        a={
            "header": lines("a/proposal.md", "not yet gated"),
            "last_run": PASS,
            "ticks": {"1.1": False},
            "scope": lines("a/design.md", "see agents/ghost.md"),
            "next": lines("a/handover.md", "Task 1.1"),
        },
        b={"ticks": {"1.1": True, "1.2": True}, "next": lines("b/handover.md", "Task 1.1")},
    )


def checks_run(report):
    return {f.check for f in report.flags}


def test_skips_are_listed():
    no_git = build_report(
        skip_spine(),
        FakeHistory(broken="no git repository"),
        FakeRoadmap(issues=[Issue("t", "`x.md`")]),
    )
    assert checks_run(no_git) == {
        "PF-1",
        "PF-2",
        "PF-7",
        "PF-8",
    }  # PF-2's tasks half still runs (b is all ticked)
    assert {(s.check, s.reason) for s in no_git.skips} == {
        ("PF-2", "commit half: no git repository"),
        ("PF-3", "no git repository"),
        ("PF-4", "no git repository"),
        ("PF-5", "no git repository"),
    }
    assert [(c.shaped, c.last_touch) for c in no_git.changes] == [("", ""), ("", "")]
    no_roadmap = build_report(
        skip_spine(),
        FakeHistory(),
        FakeRoadmap(
            no_issues="no openspec/roadmap.yaml", no_position="skillery_roadmap gave no position"
        ),
    )
    assert {(s.check, s.reason) for s in no_roadmap.skips} == {
        ("PF-5", "no openspec/roadmap.yaml"),
        ("position", "skillery_roadmap gave no position"),
    }
    assert {c.position for c in no_roadmap.changes} == {""} and "PF-3" not in {
        s.check for s in no_roadmap.skips
    }
    assert not build_report(skip_spine(), FakeHistory(), FakeRoadmap()).skips


def test_pf6_flags_a_folder_without_a_proposal():
    flags = flags_of(status.pf6, FakeSpine(folders=["stage-sessions"], a={}))
    assert [(f.check, f.change, f.evidence) for f in flags] == [
        ("PF-6", "stage-sessions", "openspec/changes/stage-sessions/")
    ]


def test_pf8_flags_a_hand_over_that_names_a_ticked_task():
    nxt = lines(
        "es/handover.md",
        "Task 1.5, the calibration, then 2.1 (not yet), see 4.2.1 and v1.50.",
        "Version 11.5 and 1.5.2 are no tasks; 1.5.",
        "Tasks 3.0a done, 3.0c to re-run.",
    )
    spine = FakeSpine(
        **{
            "evidence-scope": {
                "ticks": {"1.1": True, "1.5": True, "2.1": False, "3.0a": True, "3.0c": False},
                "next": nxt,
            },
            "control-clean": {"ticks": {"1.1": False}, "next": lines("cc/handover.md", "Task 1.1")},
        }
    )
    flags = flags_of(status.pf8, spine)
    assert [(f.change, f.evidence, f.detail.split()[-1]) for f in flags] == [
        ("evidence-scope", "es/handover.md:1", "1.5"),
        ("evidence-scope", "es/handover.md:2", "1.5"),
        ("evidence-scope", "es/handover.md:3", "3.0a"),
    ]  # a lettered task is its own task, 3.0c is not ticked


def test_pf7_flags_a_cited_agent_or_skill_that_does_not_exist():
    scope_ = lines(
        "es/design.md",
        "the `agents/verifier.md` agent and `skills/epic-delivery/SKILL.md` exist",
        "wire `tests/features/agents/checker.feature` to the planner",
        "New skill `skills/control-probe/` and it creates agents/helper.md",
        "a nested `skills/outer/inner/x.md` path reads outer",
        "the change itself skills/evidence-scope/ is no other name",
    )
    spine = FakeSpine(
        names=["epic-delivery"], agents=["verifier"], **{"evidence-scope": {"scope": scope_}}
    )
    flags = flags_of(references.pf7, spine)
    assert [(f.evidence, f.detail.split()[0]) for f in flags] == [
        ("es/design.md:2", "checker"),
        ("es/design.md:4", "outer"),
    ]


def test_pf7_skips_a_name_announced_as_new_on_any_line_of_the_change():
    scope_ = lines(
        "es/design.md",
        "New skill `skills/control-probe/` is added",
        "later `skills/control-probe/SKILL.md` reads it",
        "also `agents/ghost.md` is cited",
    )
    spine = FakeSpine(**{"evidence-scope": {"scope": scope_}})
    assert [(f.evidence, f.detail.split()[0]) for f in flags_of(references.pf7, spine)] == [
        ("es/design.md:3", "ghost")
    ]


def test_pf5_flags_a_ticket_a_later_commit_fixed():
    nav = Issue(
        "navigator-doc-stage-merge",
        "`docs/environment/navigator.md` still says a stage merge offers no "
        "fresh session (the code does).",
    )
    log = Issue(
        "changelog-session-highlight",
        "The `CHANGELOG.md` 4.1.0 highlight says one session per EPIC; it is one per stage.",
    )
    left = Issue(
        "stage-sessions-deviations-leftover",
        "The leftover `openspec/changes/stage-sessions/deviations.md` after its archive.",
    )
    skill = Issue(
        "epic-delivery-docs-review-set",
        "`epic-delivery` docs stage: say that the code review set is skipped.",
    )
    history = FakeHistory(
        deleted={
            ("docs/environment/navigator.md", nav.id): [
                Deletion("3e9267fd", "task) offers no fresh session. A merge alone")
            ],
            ("CHANGELOG.md", log.id): [
                Deletion(
                    "54f9b472",
                    "- roadmap: `make roadmap` also writes a page, a row per EPIC, a column per wave",
                )
            ],
            ("epic-delivery", skill.id): [
                Deletion("aaaaaaaa", "docs stage: say that the code review set is skipped")
            ],
        }
    )
    flags = flags_of(tickets.pf5, FakeSpine(), history, FakeRoadmap([nav, log, left, skill]))
    assert [(f.check, f.change, f.evidence) for f in flags] == [
        ("PF-5", "navigator-doc-stage-merge", "3e9267fd docs/environment/navigator.md")
    ]
    assert "offers no fresh session" in flags[0].detail


ARCHIVE = [
    ("delivery-economy", "2026-12-14"),
    ("workflow-engine", "2026-12-15"),
    ("agent-runtime", "2026-12-15"),
    ("hook-driven-sessions", "2026-12-16"),
    ("skill-types", "2026-12-16"),
    ("old-thing", "2026-11-01"),
    ("control-probe", "2026-12-14"),
]
SHAPED = {
    "evidence-scope": "2026-12-12",
    "orca-binding": "2026-12-15",
    "control-clean": "2026-12-15",
}


def scope(path, *texts):
    return {"scope": lines(path, *texts)}


def references_spine(**extra):
    return FakeSpine(
        archive=ARCHIVE,
        names=["control-probe"],
        **{
            "evidence-scope": scope(
                "es/design.md",
                "waits on delivery-economy and workflow-engine",
                "also delivery-economy again",
                "agent-runtime is a sibling",
                "see delivery-economy in `openspec/changes/archive/2026-12-14-delivery-economy/`",
                "old-thing is older than the shaping",
                "the skill control-probe is not a change",
            ),
            "orca-binding": scope(
                "ob/design.md", "skill-types is archived: `archive/2026-12-16-skill-types/`"
            ),
            "control-clean": scope(
                "cc/design.md",
                "hook-driven-sessions in `archive/2026-12-16-hook-driven-sessions/`",
                "skill-types, archived on 2026-12-16",
            ),
            **extra,
        },
    )


def test_pf3_names_an_archived_change_as_open():
    flags = flags_of(references.pf3, references_spine(), FakeHistory(SHAPED))
    assert all(f.check == "PF-3" and f.change == "evidence-scope" for f in flags)
    assert sorted((f.evidence, f.detail.split()[1]) for f in flags) == [
        ("es/design.md:1", "delivery-economy"),
        ("es/design.md:1", "workflow-engine"),
        ("es/design.md:2", "delivery-economy"),
        ("es/design.md:3", "agent-runtime"),
    ]


def test_pf4_lists_what_was_archived_since_shaping_and_never_named_newest_first():
    flags = flags_of(references.pf4, references_spine(), FakeHistory(SHAPED))
    assert [(f.change, f.evidence) for f in flags if f.change == "orca-binding"] == [
        ("orca-binding", "openspec/changes/archive/2026-12-16-hook-driven-sessions")
    ]
    es = [f.evidence for f in flags if f.change == "evidence-scope"]
    assert es == [
        "openspec/changes/archive/2026-12-16-hook-driven-sessions",
        "openspec/changes/archive/2026-12-16-skill-types",
    ]  # newest first; the skill name is no sibling
    assert not [f for f in flags if f.change == "control-clean"]


def test_control_clean_flags_neither_pf3_nor_pf4():
    for check in (references.pf3, references.pf4):
        assert not [
            f
            for f in flags_of(check, references_spine(), FakeHistory(SHAPED))
            if f.change == "control-clean"
        ]


def test_a_change_with_no_shaped_date_is_skipped_for_both():
    spine = references_spine()
    for check, name in ((references.pf3, "PF-3"), (references.pf4, "PF-4")):
        out = flags_of(check, spine, FakeHistory({"evidence-scope": "2026-12-12"}))
        skips = [s for s in out if isinstance(s, Skip)]
        assert {(s.check, s.reason.split(":")[0]) for s in skips} == {
            (name, "orca-binding"),
            (name, "control-clean"),
        }
        assert all("no shaped date" in s.reason for s in skips)


def test_markdown_shows_the_first_line_of_a_pf3_sibling_and_the_count():
    flags = tuple(
        Flag("PF-3", "c", f"c/design.md:{n}", "names delivery-economy (archived 2026-12-14)")
        for n in (1, 2, 3)
    )
    markdown = render.markdown(Report(flags=flags))
    assert (
        "c/design.md:1" in markdown
        and "c/design.md:2" not in markdown
        and "and 2 more (--json)" in markdown
    )
    assert len(json.loads(render.as_json(Report(flags=flags)))["flags"]) == 3


def test_markdown_cuts_the_header_at_120_characters_and_json_does_not():
    change = Change(id="a", header="x" * 200)
    report = Report(changes=(change,))
    assert "x" * 120 + "…" in render.markdown(report) and "x" * 121 not in render.markdown(report)
    assert json.loads(render.as_json(report))["changes"][0]["header"] == "x" * 200
