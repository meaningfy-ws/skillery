"""`tools/roadmap/queue.py`: the startable items (`roadmap-lead` D-3; INV-1).

One Hypothesis property over generated roadmaps and change folders, then the named examples.
"""

import tempfile
from pathlib import Path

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
_STARTED = "## 1. Stage 1\n\n- [x] 1.1 a\n- [x] 1.2 b\n\n## 2. Stage 2\n\n- [ ] 2.1 c\n- [ ] 2.2 d\n"
_DONE = "## 1. Stage 1\n\n- [x] 1.1 a\n"

STATES = ("candidate", "planned", "gated", "delivering", "delivering-no-task", "delivered-accept",
          "delivered-other", "archived")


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
        tasks = {"delivering": _STARTED, "delivering-no-task": _STARTED, "delivered-accept": _DONE,
                 "delivered-other": _DONE}.get(state, _TWO_STAGES)
        (folder / "tasks.md").write_text(tasks)
        if state == "gated":
            (folder / "evidence").mkdir()
            (folder / "evidence" / "clarity-gate.md").write_text(_GATE)
        notes = {"delivering": "Stage 2, task 2.1 first.", "delivering-no-task": "Stage 2, whatever.",
                 "delivered-accept": "Accept the EPIC.", "delivered-other": "Docs, then archive."}
        if state in notes:
            (folder / "handover.md").write_text(_note(notes[state]))
    return {"schema": "roadmap/1", "groups": _GROUPS, "initiatives": [{"id": "i", "title": "I", "epics": epics}]}


@st.composite
def roadmaps(draw):
    n = draw(st.integers(1, 6))
    specs = []
    for i in range(n):
        after = draw(st.lists(st.sampled_from([f"e{j}" for j in range(i)]), unique=True)) if i else []
        specs.append((f"e{i}", draw(st.sampled_from(STATES)), draw(st.sampled_from([g["id"] for g in _GROUPS])), after))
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
        s[0] for s in specs
        if s[1] in ("delivering", "delivering-no-task") and s[2] != "deferred-epics" and set(s[3]) <= archived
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
    for next_text in ("Archive: accepted, no docs owed.", "The close: write the report.", "Docs stage decided."):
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


def test_a_started_epic_without_a_note_resumes_at_its_first_open_task():
    """2026-12-21: contracts-in-code had its spike 1.1 ticked at planning and no hand-over yet; it held
    the live cap as delivering and got no item."""
    with tempfile.TemporaryDirectory() as tmp:
        doc = _build(Path(tmp), [("a", "gated", "normal", [])])
        roadmap_first = "## Roadmap\n\n- [ ] 2.1 → 2.2\n\n"
        (Path(tmp) / "openspec/changes/a/tasks.md").write_text(roadmap_first + _STARTED.replace("- [x] 1.2 b", "- [ ] 1.2 b"))
        result = queue.startable(Path(tmp), doc, derive.changes(Path(tmp)))
        assert [i.line() for i in result.items] == ["a 1 1.2 next"] and result.delivering == ["a"]
        (Path(tmp) / "openspec/changes/a/evidence/clarity-gate.md").unlink()  # not gated: nothing
        assert queue.startable(Path(tmp), doc, derive.changes(Path(tmp))).items == []


def test_a_deferred_gated_epic_is_not_ready():
    assert _items([("a", "gated", "deferred-epics", [])]).items == []


def test_items_follow_group_then_yaml_order():
    specs = [("a", "gated", "normal", []), ("b", "gated", "critical", []), ("c", "gated", "normal", [])]
    assert [i.id for i in _items(specs).items] == ["b", "a", "c"]


def test_a_started_epic_goes_before_a_ready_one_of_an_earlier_group():
    """#747, P-0015: a started EPIC is finished before stage 1 of another one."""
    specs = [("a", "gated", "critical", []), ("b", "delivering", "normal", []), ("c", "delivered-accept", "normal", [])]
    assert [(i.id, i.kind) for i in _items(specs).items] == [("b", "next"), ("c", "close"), ("a", "ready")]
