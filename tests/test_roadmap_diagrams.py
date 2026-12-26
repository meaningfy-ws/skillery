"""The Mermaid texts of the roadmap page, written from the view."""

import re
from datetime import date

import pytest

from tests.test_roadmap import _change, _doc, _epic, _issue
from tools.roadmap import derive as roadmap
from tools.roadmap import diagrams


def test_dependency_graph_pinned(tmp_path):
    _change(tmp_path, "a", archived="2026-01-02")
    doc = _doc(issues=[_issue()])  # the issue names no initiative: a "General" section
    doc["initiatives"] = [
        {
            "id": "one",
            "title": 'The "first"',
            "group": "normal",
            "epics": [_epic("a"), _epic("b", after=["a"]), _epic("d", group="critical")],
        },
        {"id": "none", "title": "No EPICs", "group": "normal", "epics": []},
        {
            "id": "two",
            "title": "Second",
            "group": "normal",
            "epics": [_epic("c", after=["a", "b"])],
        },
    ]
    view = roadmap.view(tmp_path, doc, roadmap.changes(tmp_path))

    assert diagrams.dependency_graph(view) == "\n".join(
        [
            "flowchart LR",
            "  subgraph g0[\"The 'first'\"]",
            '    n0["d<br/>candidate"]',  # groups in order, then the implemented EPICs
            '    n1["b<br/>candidate"]',
            '    n2["a<br/>archived 2026-01-02"]',
            "  end",
            '  subgraph g1["Second"]',
            '    n3["c<br/>candidate"]',
            "  end",
            "  n2 --> n1",
            "  n2 --> n3",
            "  n1 --> n3",
        ]
    )


# ---------- the Gantt (D-2, DEC-4, DEC-8) ----------

_BAR = re.compile(r"  (\S+) · (.*) :(?:(done|active), )?t\d+, (\d{4}-\d{2}-\d{2}), (\d+)d")
_SIZES = [None, "TINY", "SMALL", "MEDIUM", "LARGE", "VERY LARGE", "HUGE"]
_UNITS = dict(zip(_SIZES, [1, 1, 2, 3, 5, 8, 13], strict=False))


def _tasks(*stages):
    """A tasks.md with one numbered section per string; `x` is a ticked task, `.` an open one."""
    return "".join(
        f"## {n}. S\n" + "".join(f"- [{'x' if t == 'x' else ' '}] t\n" for t in flags)
        for n, flags in enumerate(stages, 1)
    )


def _gantt(repo, *lanes):
    """The Gantt of a tree; each lane is (title, EPICs)."""
    doc = _doc()
    doc["groups"].append({"id": "deferred-epics", "title": "Deferred", "kind": "epics"})
    doc["initiatives"] = [
        {"id": t.lower(), "title": t, "group": "normal", "epics": list(e)} for t, e in lanes
    ]
    return diagrams.epic_gantt(roadmap.view(repo, doc, roadmap.changes(repo)))


def _bars(text):
    """Per EPIC id: its label, its tag, the units before it and its length."""
    return {
        m[1]: (m[2], m[3], (date.fromisoformat(m[4]) - date(2001, 1, 1)).days, int(m[5]))
        for m in map(_BAR.fullmatch, text.splitlines())
        if m
    }


def test_gantt_example_1_pinned(tmp_path):
    _change(tmp_path, "a", tasks=_tasks("x", "x", "x"), archived="2026-01-02")
    _change(tmp_path, "b", tasks=_tasks("x", "."))

    text = _gantt(
        tmp_path,
        ("One", [_epic("a", appetite="MEDIUM")]),
        (
            "Two",
            [_epic("b", after=["a"], appetite="SMALL"), _epic("c", after=["b"], appetite="LARGE")],
        ),
    )

    assert text == "\n".join(
        [
            "gantt",
            "  dateFormat YYYY-MM-DD",
            "  axisFormat %-j",
            "  tickInterval 1day",
            "  todayMarker off",
            "  section One",
            "  a · archived 2026-01-02 :done, t0, 2001-01-01, 6d",
            "  section Two",
            "  b · delivering stage 2 of 2 :active, t1, 2001-01-07, 4d",
            "  c · candidate :t2, 2001-01-11, 5d",
        ]
    )


def test_gantt_example_2_waits_for_the_longest_dependency(tmp_path):
    _change(tmp_path, "a", tasks=_tasks("."))
    _change(tmp_path, "e", tasks=_tasks(".", ".", ".", ".", "."))
    epics = [
        _epic("a", appetite="LARGE"),
        _epic("d", after=["a", "e"]),
        _epic("e", appetite="LARGE"),
    ]

    bars = _bars(_gantt(tmp_path, ("One", epics)))

    assert [bars[i][2:] for i in "ade"] == [(0, 6), (10, 1), (0, 10)]  # d starts in unit 11


def _length(repo, size, stages, archived=None):
    extra = {"appetite": size} if size else {}
    if stages:
        _change(repo, "a", tasks=_tasks(*["."] * stages), archived=archived)
    return _bars(_gantt(repo, ("One", [_epic("a", **extra)])))["a"][3]


@pytest.mark.parametrize("path", ["create", "update", "replace", "delete", "bulk", "internal"])
def test_length_follows_both(tmp_path, path):
    """INV-6."""

    def length(name, size, stages, archived=None):
        return _length(tmp_path / name, size, stages, archived)

    if path == "create":  # a candidate with only an appetite
        assert (length("m", "MEDIUM", 0), length("l", "LARGE", 0)) == (3, 5)
    elif path == "update":  # a stage added
        assert (length("two", "MEDIUM", 2), length("three", "MEDIUM", 3)) == (5, 6)
    elif path == "replace":  # the next larger appetite
        assert (length("m", "MEDIUM", 3), length("l", "LARGE", 3)) == (6, 8)
    elif path == "delete":  # a stage removed
        assert (length("three", "LARGE", 3), length("two", "LARGE", 2)) == (8, 7)
    elif path == "bulk":  # an archived EPIC keeps its length
        assert (length("open", "LARGE", 2), length("shut", "LARGE", 2, archived="2026-01-02")) == (
            7,
            7,
        )
    else:  # every size with 0 to 6 stages
        for size in _SIZES:
            for stages in range(7):
                assert length(f"{size}-{stages}", size, stages) == _UNITS[size] + stages


def test_no_appetite_and_no_stages_give_one_unit(tmp_path):
    assert _bars(_gantt(tmp_path, ("One", [_epic("a")])))["a"][3] == 1


def test_a_section_0_and_a_section_without_tasks_are_stages(tmp_path):
    _change(tmp_path, "a", tasks="## 0. Setup\n- [ ] t\n## 1. Empty\n## Open todos\n- [ ] no\n")

    assert _bars(_gantt(tmp_path, ("One", [_epic("a", appetite="TINY")])))["a"][3] == 3


def test_a_lane_holds_an_epic_that_overrides_its_group(tmp_path):
    text = _gantt(tmp_path, ("One", [_epic("a"), _epic("b", group="critical")]), ("None", []))

    assert [line for line in text.splitlines() if "section" in line] == ["  section One"]
    assert list(_bars(text)) == ["b", "a"]


def test_tags_and_the_deferred_mark(tmp_path):
    _change(tmp_path, "done-all", tasks=_tasks("x"))
    _change(tmp_path, "waiting", tasks=_tasks("x", "."))
    _change(tmp_path, "deferred-started", tasks=_tasks("x", "."))
    epics = [
        _epic("done-all"),
        _epic("waiting", after=["done-all"]),
        _epic("deferred-new", group="deferred-epics"),
        _epic("deferred-started", group="deferred-epics"),
    ]

    text = _gantt(tmp_path, ("One", epics))
    bars = _bars(text)

    assert {i: bar[:2] for i, bar in bars.items()} == {
        "done-all": ("delivered", "active"),
        "waiting": ("waiting for done-all, stage 2 of 2", None),
        "deferred-new": ("candidate, deferred", None),
        "deferred-started": ("deferred, stage 2 of 2", None),
    }
    assert [bars[i][0].count("deferred") for i in ("deferred-new", "deferred-started")] == [1, 1]


@pytest.mark.parametrize(
    ("last", "ticks"),
    [
        ("SMALL", ["  tickInterval 1day"]),  # 13 + 13 + 2 = 28 units
        ("MEDIUM", ["  tickInterval 1week", "  weekday monday"]),  # 29
    ],
)
def test_tick_lines_follow_the_longest_chain(tmp_path, last, ticks):
    epics = [
        _epic("a", appetite="HUGE"),
        _epic("b", after=["a"], appetite="HUGE"),
        _epic("c", after=["b"], appetite=last),
    ]

    lines = _gantt(tmp_path, ("One", epics)).splitlines()

    assert lines[3 : lines.index("  todayMarker off")] == ticks


@pytest.mark.parametrize("path", ["create", "update", "replace", "delete", "bulk", "internal"])
def test_dependencies_respected(tmp_path, path):
    """INV-4. Each EPIC is listed before what it waits for."""
    a, b, c = (
        _epic("a", appetite="MEDIUM"),
        _epic("b", appetite="SMALL"),
        _epic("c", appetite="LARGE"),
    )

    def starts():
        return {i: bar[2] for i, bar in _bars(_gantt(tmp_path, ("One", [c, b, a]))).items()}

    if path == "create":  # a dependency added
        assert starts()["b"] == 0
        b["starts_after"] = ["a"]
        assert starts()["b"] == 3
    elif path == "update":  # a stage added to a dependency
        b["starts_after"] = ["a"]
        _change(tmp_path, "a", tasks=_tasks(".", "."))
        assert starts()["b"] == 5
        _change(tmp_path, "a", tasks=_tasks(".", ".", "."))
        assert starts()["b"] == 6
    elif path == "replace":  # a dependency swapped
        b["starts_after"] = ["a"]
        assert starts()["b"] == 3
        b["starts_after"] = ["c"]
        assert starts()["b"] == 5
    elif path == "delete":  # a dependency removed
        b["starts_after"] = ["a"]
        assert starts()["b"] == 3
        b["starts_after"] = []
        assert starts()["b"] == 0
    elif path == "bulk":  # a chain of three
        b["starts_after"], c["starts_after"] = ["a"], ["b"]
        assert starts() == {"a": 0, "b": 3, "c": 5}
    else:  # two dependencies of unequal end
        c["starts_after"] = ["b", "a"]
        assert starts() == {"a": 0, "b": 0, "c": 3}
