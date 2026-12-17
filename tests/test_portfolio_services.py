"""The portfolio facts services and renderers on in-memory fakes (epic-portfolio-review D-2, D-11)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "skills/epic-portfolio-review/scripts"))

from portfolio import render  # noqa: E402
from portfolio.models import Change, Flag, Line, Report, Skip  # noqa: E402
from portfolio.services.report import build_report  # noqa: E402


class FakeSpine:
    """Rows per change id; every port method answers from them."""

    def __init__(self, **rows):
        self.rows = rows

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
        return []

    def archived(self):
        return []

    def skill_names(self):
        return []

    def agent_names(self):
        return []

    def mod_names(self):
        return []


class FakeHistory:
    def shaped(self, change):
        return "2026-12-01"

    def last_touch(self, change):
        return "2026-12-02"

    def trace_commits(self, change):
        return []

    def trace_count(self):
        return 4, 26

    def deleted_lines(self, path, issue):
        return []


class FakeRoadmap:
    def issues(self):
        return []

    def position(self, change):
        return "wave 1"


def a_report():
    spine = FakeSpine(
        b={},
        a={"header": [Line("a/proposal.md", 1, "# EPIC: a"), Line("a/proposal.md", 2, "not yet gated")],
           "ticks": {"1.1": True, "1.2": False},
           "last_run": Line("a/evidence/clarity-gate.md", 3, "run 1, 2026-12-01, 9.0/10, pass"),
           "recommended": [Line("a/design.md", 4, "by recommendation")]})
    return build_report(spine, FakeHistory(), FakeRoadmap())


def test_report_columns():
    report = a_report()
    assert [c.id for c in report.changes] == ["a", "b"]
    assert report.changes[0] == Change(
        id="a", shaped="2026-12-01", last_touch="2026-12-02", ticked=1, tasks=2,
        last_run="run 1, 2026-12-01, 9.0/10, pass", recommended=1, position="wave 1",
        header="# EPIC: a not yet gated")
    assert report.trace_lines == (4, 26) and report.flags == () and report.skips == ()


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
    report = Report(changes=a_report().changes, flags=(Flag("PF-1", "a", "a/proposal.md:2", "gated"),),
                    skips=(Skip("PF-5", "no roadmap file"),), trace_lines=(4, 26))
    data = json.loads(render.as_json(report))
    markdown = render.markdown(report)
    assert sorted(tables(markdown)["Changes"]) == sorted(data["changes"][0])  # JSON keys are sorted (D-2)
    assert sorted(tables(markdown)["Flags"]) == sorted(data["flags"][0])
    assert set(data) == {"changes", "flags", "skips", "trace_lines"}
    assert "PF-5" in markdown and "no roadmap file" in markdown and "4 of 26" in markdown
    assert render.as_json(report) == render.as_json(report) and render.as_json(report).endswith("}\n")


def test_markdown_cut_keeps_evidence():
    flags = tuple(Flag("PF-4", "orca-binding", f"openspec/changes/archive/2026-12-{n:02d}-s{n}", f"s{n}")
                  for n in range(1, 13))
    report = Report(changes=a_report().changes, flags=flags)
    markdown = render.markdown(report)
    shown = [line for line in markdown.splitlines() if line.startswith("| PF-4")]
    assert len(shown) == 10 and all("archive/2026-12-" in line for line in shown)
    assert "and 2 more (--json)" in markdown
    assert len(json.loads(render.as_json(report))["flags"]) == 12
    assert all(f["evidence"] for f in json.loads(render.as_json(report))["flags"])


def test_markdown_cuts_the_header_at_120_characters_and_json_does_not():
    change = Change(id="a", header="x" * 200)
    report = Report(changes=(change,))
    assert "x" * 120 + "…" in render.markdown(report) and "x" * 121 not in render.markdown(report)
    assert json.loads(render.as_json(report))["changes"][0]["header"] == "x" * 200
