"""`tools/roadmap/queue.py`: the startable items (`roadmap-lead` D-3; INV-1).

One Hypothesis property over generated roadmaps and change folders, then the named examples.
"""

import re
import tempfile
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from tools.roadmap import derive, queue

_GROUPS = [
    {"id": "critical", "title": "Critical", "kind": "epics"},
    {"id": "normal", "title": "Normal", "kind": "epics"},
    {"id": "deferred-epics", "title": "Deferred", "kind": "epics"},
]
_GATE = "- run 1, 2026-01-01: 9.5/10 pass\n"
_TWO_STAGES = "## 1. Stage 1\n\n- [ ] 1.1 a\n- [ ] 1.2 b\n\n## 2. Stage 2\n\n- [ ] 2.1 c\n"
_STARTED = (
    "## 1. Stage 1\n\n- [x] 1.1 a\n- [x] 1.2 b\n\n## 2. Stage 2\n\n- [ ] 2.1 c\n- [ ] 2.2 d\n"
)
_LAST_BOX = _STARTED.replace(
    "- [ ] 2.1 c\n- [ ] 2.2 d", "- [x] 2.1 c\n- [ ] 2.2 Regenerate and archive the change"
)
_DONE = "## 1. Stage 1\n\n- [x] 1.1 a\n"

STATES = (
    "candidate",
    "planned",
    "gated",
    "delivering",
    "delivering-no-task",
    "delivered-accept",
    "delivered-other",
    "archived",
)


def _note(next_text: str) -> str:
    return f"# Hand-over\n\n## Done\nx\n\n## Open\nnone\n\n## Next\n{next_text}\n\n## Prompt\np\n"


def _build(repo: Path, specs: list[tuple[str, str, str, list[str]]]) -> dict:
    """Write the folders and the roadmap of `specs` = (id, state, group, starts_after); return the doc."""
    base = repo / "openspec" / "changes"
    epics = []
    for id_, state, group, after in specs:
        epics.append({"id": id_, "summary": "S", "starts_after": after, "group": group})
        if state == "archived":
            folder = base / "archive" / f"2026-01-01-{id_}"
        elif state == "candidate":
            continue
        else:
            folder = base / id_
        folder.mkdir(parents=True)
        (folder / "proposal.md").write_text("# P\n")
        if state == "archived":
            continue
        if state != "sliced":
            (folder / "design.md").write_text("# D\n")
        tasks = {
            "delivering": _STARTED,
            "delivering-no-task": _STARTED,
            "delivered-accept": _DONE,
            "delivered-other": _DONE,
        }.get(state, _TWO_STAGES)
        (folder / "tasks.md").write_text(tasks)
        if state == "gated":
            (folder / "evidence").mkdir()
            (folder / "evidence" / "clarity-gate.md").write_text(_GATE)
        notes = {
            "delivering": "Stage 2, task 2.1 first.",
            "delivering-no-task": "Stage 2, whatever.",
            "delivered-accept": "Accept the EPIC.",
            "delivered-other": "Docs, then archive.",
        }
        if state in notes:
            (folder / "handover.md").write_text(_note(notes[state]))
    return {
        "schema": "roadmap/1",
        "groups": _GROUPS,
        "initiatives": [{"id": "i", "title": "I", "epics": epics}],
    }


@st.composite
def roadmaps(draw):
    n = draw(st.integers(1, 6))
    specs = []
    for i in range(n):
        after = (
            draw(st.lists(st.sampled_from([f"e{j}" for j in range(i)]), unique=True)) if i else []
        )
        specs.append(
            (
                f"e{i}",
                draw(st.sampled_from(STATES)),
                draw(st.sampled_from([g["id"] for g in _GROUPS])),
                after,
            )
        )
    return specs


def _items(specs):
    with tempfile.TemporaryDirectory() as tmp:
        doc = _build(Path(tmp), specs)
        return queue.startable(Path(tmp), doc, derive.changes(Path(tmp)))


@given(roadmaps())
@settings(max_examples=150, deadline=None)
def test_inv1_items_are_exactly_the_startable_ones(specs):
    state = {s[0]: s for s in specs}
    archived = {s[0] for s in specs if s[1] == "archived"}
    result = _items(specs)
    expected = set()
    for id_, st_, group, after in specs:
        if st_ == "gated" and group != "deferred-epics" and set(after) <= archived:
            expected.add((id_, "ready"))
        if st_ == "delivering" and group != "deferred-epics" and set(after) <= archived:
            expected.add((id_, "next"))
        if st_ in ("delivered-accept", "delivered-other"):
            expected.add((id_, "close"))
    assert {(i.id, i.kind) for i in result.items} == expected
    assert len(result.items) == len(expected)
    assert set(result.delivering) == {
        s[0]
        for s in specs
        if s[1] in ("delivering", "delivering-no-task")
        and s[2] != "deferred-epics"
        and set(s[3]) <= archived
    }
    for item in result.items:
        assert state[item.id][1] != "archived"
        if item.kind == "ready":
            assert (item.stage, item.task) == (1, "1.1")
        if item.kind == "next":
            assert (item.stage, item.task) == (2, "2.1")
        if item.kind == "close":
            assert (item.stage, item.task) == ("close", "-")


def test_a_delivered_dependency_is_not_ready():
    specs = [("a", "delivered-other", "normal", []), ("b", "gated", "normal", ["a"])]
    assert [(i.id, i.kind) for i in _items(specs).items] == [("a", "close")]


def test_a_delivered_epic_is_offered_whatever_its_next_says():
    """#750: hand-overs whose Next read "Archive:", "The close:" or "Docs stage decided" got no item."""
    for next_text in (
        "Archive: accepted, no docs owed.",
        "The close: write the report.",
        "Docs stage decided.",
    ):
        with tempfile.TemporaryDirectory() as tmp:
            doc = _build(Path(tmp), [("a", "delivered-other", "normal", [])])
            (Path(tmp) / "openspec/changes/a/handover.md").write_text(_note(next_text))
            items = queue.startable(Path(tmp), doc, derive.changes(Path(tmp))).items
        assert [i.line() for i in items] == ["a close - close"], next_text


def test_a_gated_epic_after_an_archived_one_is_ready():
    specs = [("a", "archived", "normal", []), ("b", "gated", "normal", ["a"])]
    assert [(i.id, i.kind) for i in _items(specs).items] == [("b", "ready")]


def test_the_close_item_prints_its_line():
    [item] = _items([("a", "delivered-accept", "normal", [])]).items
    assert item.line() == "a close - close"


def _with_tasks(repo: Path, tasks: str, next_text: str | None = None) -> queue.Queue:
    """The queue of one gated EPIC `a` with `tasks`, and a hand-over note when `next_text` is given."""
    doc = _build(repo, [("a", "gated", "normal", [])])
    folder = repo / "openspec/changes/a"
    (folder / "tasks.md").write_text(tasks)
    if next_text is not None:
        (folder / "handover.md").write_text(_note(next_text))
    return queue.startable(repo, doc, derive.changes(repo))


def test_a_gated_epic_with_a_task_ticked_at_planning_is_ready_not_delivering(tmp_path):
    """#748: contracts-in-code had its spike 1.1 ticked at planning and no hand-over yet; read as
    delivering it held the live cap. Its item is its first open task."""
    tasks = "## Roadmap\n\n- [ ] 2.1 → 2.2\n\n" + _STARTED.replace("- [x] 1.2 b", "- [ ] 1.2 b")
    result = _with_tasks(tmp_path, tasks)
    assert [i.line() for i in result.items] == ["a 1 1.2 ready"]
    assert result.delivering == []


def test_a_first_stage_done_at_planning_starts_at_the_next_one(tmp_path):
    result = _with_tasks(tmp_path, _STARTED)
    assert [i.line() for i in result.items] == ["a 2 2.1 ready"]
    assert result.delivering == []


@pytest.mark.parametrize(
    "next_text",
    [
        "Accept the EPIC: the owner reads the report.",
        "Acceptance, the close and the archive.",
        "Archive: the change is accepted.",
        "The close: write the report.",
        "**Close-out** after the archive.",
        "1. Docs stage, then the archive.",
        "Spec sync and archive.",
        # openings found in this repository's own notes
        "Close: write evidence/acceptance-report.md and open the close PR.",
        "The EPIC close (accept, docs, archive).",
        "EPIC close: acceptance report.",
        "On accept: the docs stage, then the archive.",
        "The archive PR, then the close-out.",
        "Merge the archive PR #950, then the close-out.",
        "The owner accepted. Archive the change.",
        "Accepted 2026-12-20, no docs owed.",
        "Docs owed, then the archive.",
        "Close the EPIC: accept, docs, archive.",
    ],
)
def test_a_built_epic_with_an_open_box_is_closed_when_its_next_names_a_close_step(
    tmp_path, next_text
):
    """#765: the last task also names the archive, so it stays open; the note says that the build is done."""
    result = _with_tasks(tmp_path, _LAST_BOX, next_text)
    assert [i.line() for i in result.items] == ["a close - close"]
    assert result.delivering == ["a"]


@pytest.mark.parametrize(
    "next_text",
    [
        "Answer the question.",
        "Close stage 2 first.",
        "Accepted findings of stage 1 first.",
        "Closed questions, then the archive.",
        "Close the review findings, then go on.",
        "Close the stage: open its PR.",
    ],
)
def test_an_epic_in_its_build_is_not_closed(tmp_path, next_text):
    assert _with_tasks(tmp_path, _LAST_BOX, next_text).items == []


def test_a_stage_nobody_started_is_not_closed_unless_it_is_the_close(tmp_path):
    next_text = "Accept the demo with the owner, then go on."
    assert _with_tasks(tmp_path / "build", _STARTED, next_text).items == []
    closing = _STARTED.replace("2.1 c", "2.1 Accept the EPIC").replace(
        "2.2 d", "2.2 Archive the change"
    )
    assert [i.line() for i in _with_tasks(tmp_path / "close", closing, next_text).items] == [
        "a close - close"
    ]


@pytest.mark.parametrize(
    "title,lines",
    [
        ("Close", ["a close - close"]),
        ("Stage 2: the close", ["a close - close"]),
        ("Acceptance (waits for nothing)", ["a close - close"]),
        ("Stage 2: the acceptance tests", []),
        ("Close remaining gaps", []),
    ],
)
def test_an_untouched_stage_headed_as_the_close_is_the_close(tmp_path, title, lines):
    headed = re.sub(r"^## 2\..*$", f"## 2. {title}", _STARTED, flags=re.M)
    assert [i.line() for i in _with_tasks(tmp_path, headed, "Accept the EPIC.").items] == lines


def test_a_close_step_that_names_an_open_task_is_that_task(tmp_path):
    assert [
        i.line() for i in _with_tasks(tmp_path, _STARTED, "Accept the EPIC, task 2.1.").items
    ] == ["a 2 2.1 next"]


def test_a_deferred_gated_epic_is_not_ready():
    assert _items([("a", "gated", "deferred-epics", [])]).items == []


def test_items_follow_group_then_yaml_order():
    specs = [
        ("a", "gated", "normal", []),
        ("b", "gated", "critical", []),
        ("c", "gated", "normal", []),
    ]
    assert [i.id for i in _items(specs).items] == ["b", "a", "c"]


def test_a_started_epic_goes_before_a_ready_one_of_an_earlier_group():
    """#747, P-0015: a started EPIC is finished before stage 1 of another one."""
    specs = [
        ("a", "gated", "critical", []),
        ("b", "delivering", "normal", []),
        ("c", "delivered-accept", "normal", []),
    ]
    assert [(i.id, i.kind) for i in _items(specs).items] == [
        ("b", "next"),
        ("c", "close"),
        ("a", "ready"),
    ]
