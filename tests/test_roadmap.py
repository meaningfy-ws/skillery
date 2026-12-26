"""Roadmap file (openspec/roadmap.yaml): schema, graph, positions, Starts-after copy.

INV-1 to INV-5 of openspec/changes/roadmap-spine/design.md.
"""

import ast
import copy
from dataclasses import dataclass
from pathlib import Path

import pytest
import yaml

from tools.roadmap import derive as roadmap

REPO = Path(__file__).resolve().parents[1]
SCHEMA = REPO / "openspec" / "schemas" / "roadmap-schema.yaml"


_GROUPS = [
    {"id": "critical", "title": "Critical", "kind": "epics"},
    {"id": "normal", "title": "Normal", "kind": "epics"},
    {"id": "tickets", "title": "Tickets", "kind": "issues"},
]


def _doc(*epics, issues=None, **extra):
    """One initiative whose EPICs default to the group `normal`."""
    doc = {
        "schema": "roadmap/1",
        "groups": [dict(g) for g in _GROUPS],
        "initiatives": [
            {"id": "init", "title": "Init", "group": "normal", "epics": list(epics), **extra}
        ],
    }
    if issues is not None:
        doc["issues"] = issues
    return doc


def _epic(id_="alpha", after=(), **extra):
    return {"id": id_, "summary": "S", "starts_after": list(after), **extra}


# ---------- 1.2 schema (INV-1) ----------


def _schema_errors(doc):
    return roadmap.schema_errors(doc)


def test_valid_document_passes():
    assert (
        _schema_errors(_doc(_epic(appetite="LARGE"), notes=["n"], branch="b")) == []
    )  # an initiative's branch is typed


def test_schema_rejects_a_typed_epic_branch_and_names_the_entry():
    """D-5: an EPIC's branch is derived, so the file may not type one."""
    (error,) = _schema_errors(_doc(_epic(), _epic("beta", branch="feature/beta")))
    assert "initiatives/0/epics/1" in error
    assert "'branch'" in error


def test_schema_rejects_an_id_with_a_trailing_newline():
    (error,) = _schema_errors(_doc(_epic("alpha\n")))
    assert "initiatives/0/epics/0/id" in error


def test_schema_file_is_draft_2020_12():
    assert yaml.safe_load(SCHEMA.read_text())["$schema"].endswith("2020-12/schema")


@pytest.mark.parametrize(
    "mutate",
    [
        # create: a new entry with a typed position
        lambda d: d["initiatives"][0]["epics"].append(_epic("beta", state="gated")),
        # update: a score added to an existing entry
        lambda d: d["initiatives"][0]["epics"][0].update(score=9),
        # replace: summary renamed to status
        lambda d: d["initiatives"][0]["epics"][0].update(
            status=d["initiatives"][0]["epics"][0].pop("summary")
        ),
        # bulk: whole file rewritten with typed keys at every level
        lambda d: d.update(
            date="2026-01-01", initiatives=[{**d["initiatives"][0], "position": "x"}]
        ),
    ],
    ids=["create", "update", "replace", "bulk"],
)
def test_schema_rejects_typed_position(mutate):
    doc = _doc(_epic())
    mutate(doc)
    assert _schema_errors(doc), "a typed position must be refused"


def test_schema_rejects_typed_position_delete_case_passes():
    epic = _epic(state="gated")
    del epic["state"]
    assert _schema_errors(_doc(epic)) == []


@pytest.mark.parametrize(
    "edit",
    [
        lambda d: d["initiatives"][0]["epics"][0].update(appetite="ENORMOUS"),
        lambda d: d["initiatives"][0]["epics"][0].update(id="Bad Id"),
        lambda d: d.update(schema="roadmap/2"),
        lambda d: d["initiatives"][0]["epics"][0].pop("starts_after"),
    ],
    ids=["appetite", "id", "schema-tag", "missing-starts-after"],
)
def test_schema_rejects_malformed(edit):
    doc = _doc(_epic())
    edit(doc)
    assert _schema_errors(doc)


def test_schema_accepts_all_six_sizes():
    for size in ["TINY", "SMALL", "MEDIUM", "LARGE", "VERY LARGE", "HUGE"]:
        assert _schema_errors(_doc(_epic(appetite=size))) == []


def test_schema_copy_independent_of_input():
    doc = _doc(_epic())
    before = copy.deepcopy(doc)
    _schema_errors(doc)
    assert doc == before


# ---------- priority groups: defined in the file, named by EPICs and issues ----------


def _issue(id_="fix-it", group="tickets", **extra):
    return {"id": id_, "title": "Fix it", "group": group, **extra}


def test_valid_groups_and_issues_pass():
    doc = _doc(_epic("a"), _epic("b", group="critical"), issues=[_issue(number=12)])
    doc["repository"] = "owner/name"
    assert roadmap.validate(doc) == []


@pytest.mark.parametrize(
    "edit",
    [
        lambda d: d.pop("groups"),
        lambda d: d["groups"].append({"id": "x", "title": "X", "kind": "tasks"}),
        lambda d: d["issues"][0].update(status="open"),
        lambda d: d["issues"][0].update(number=0),
        lambda d: d["issues"][0].pop("title"),
        lambda d: d.update(repository="not a repo"),
    ],
    ids=["no-groups", "bad-kind", "typed-status", "number-zero", "no-title", "bad-repository"],
)
def test_schema_rejects_malformed_groups_and_issues(edit):
    doc = _doc(_epic(), issues=[_issue()])
    edit(doc)
    assert roadmap.schema_errors(doc)


def test_an_epic_group_overrides_the_initiative_default():
    assert (
        roadmap.epic_group(
            _doc(_epic("a", group="critical"))["initiatives"][0], _epic("a", group="critical")
        )
        == "critical"
    )
    assert roadmap.epic_group({"group": "normal"}, _epic("a")) == "normal"


def test_epic_without_any_group_is_an_error():
    doc = _doc(_epic("a"))
    del doc["initiatives"][0]["group"]
    (err,) = roadmap.validate(doc)
    assert "a" in err
    assert "no group" in err
    assert "fix:" in err


def test_unknown_group_is_named():
    errs = roadmap.validate(_doc(_epic("a", group="ghost"), issues=[_issue(group="phantom")]))
    assert len(errs) == 2
    assert "ghost" in errs[0] + errs[1]
    assert "phantom" in errs[0] + errs[1]


def test_an_epic_in_an_issues_group_is_an_error():
    (err,) = roadmap.validate(_doc(_epic("a", group="tickets")))
    assert "a" in err
    assert "tickets" in err
    assert "issues" in err


def test_an_issue_in_an_epics_group_is_an_error():
    (err,) = roadmap.validate(_doc(_epic("a"), issues=[_issue(group="normal")]))
    assert "fix-it" in err
    assert "normal" in err
    assert "epics" in err


def test_an_issue_may_name_its_initiative():
    assert roadmap.validate(_doc(_epic("a"), issues=[_issue(initiative="init")])) == []


def test_an_issue_of_an_unknown_initiative_is_an_error():
    (err,) = roadmap.validate(_doc(_epic("a"), issues=[_issue(initiative="ghost")]))
    assert "fix-it" in err
    assert "ghost" in err
    assert "initiative" in err
    assert "fix:" in err


def test_duplicate_group_and_issue_ids_are_errors():
    doc = _doc(_epic("a"), issues=[_issue("x"), _issue("x")])
    doc["groups"].append(dict(_GROUPS[0]))
    errs = roadmap.validate(doc)
    assert len(errs) == 2
    assert any("group" in e and "critical" in e for e in errs)
    assert any("x" in e for e in errs)


def test_an_issue_id_may_not_reuse_an_epic_id():
    (err,) = roadmap.validate(_doc(_epic("a"), issues=[_issue("a")]))
    assert "duplicate id a" in err


# ---------- 1.3 load, validate, waves (INV-3) ----------


def _two_inits(*groups):
    return {
        "schema": "roadmap/1",
        "groups": [dict(g) for g in _GROUPS],
        "initiatives": [
            {"id": f"i{n}", "title": "T", "group": "normal", "epics": g}
            for n, g in enumerate(groups)
        ],
    }


def test_load_reads_yaml(tmp_path):
    (tmp_path / "openspec").mkdir()
    (tmp_path / "openspec" / "roadmap.yaml").write_text(yaml.safe_dump(_doc(_epic())))
    assert roadmap.load(tmp_path) == _doc(_epic())


def test_load_unparseable_is_an_error(tmp_path):
    (tmp_path / "openspec").mkdir()
    (tmp_path / "openspec" / "roadmap.yaml").write_text("a: [unclosed")
    with pytest.raises(roadmap.RoadmapError):
        roadmap.load(tmp_path)


def test_validate_clean_document():
    assert roadmap.validate(_doc(_epic("a"), _epic("b", ["a"]))) == []


def test_graph_errors_unknown_dependency():  # create
    errs = roadmap.validate(_doc(_epic("a", ["ghost"])))
    assert len(errs) == 1
    assert "ghost" in errs[0]
    assert "a" in errs[0]


def test_graph_errors_cycle_names_its_path():  # update
    errs = roadmap.validate(_doc(_epic("a", ["b"]), _epic("b", ["a"])))
    assert len(errs) == 1
    assert "a → b → a" in errs[0]


def test_graph_errors_self_cycle():
    errs = roadmap.validate(_doc(_epic("a", ["a"])))
    assert len(errs) == 1
    assert "a → a" in errs[0]


def test_graph_errors_renamed_id_leaves_dangling_reference():  # replace
    errs = roadmap.validate(_doc(_epic("renamed"), _epic("b", ["old"])))
    assert len(errs) == 1
    assert "old" in errs[0]


def test_graph_errors_removed_dependency_target():  # delete
    errs = roadmap.validate(_doc(_epic("b", ["gone"])))
    assert "gone" in errs[0]


def test_graph_errors_duplicate_across_initiatives():  # bulk
    errs = roadmap.validate(_two_inits([_epic("a")], [_epic("a")]))
    assert len(errs) == 1
    assert "duplicate" in errs[0]
    assert "a" in errs[0]


def test_graph_errors_duplicate_initiative_ids():
    doc = _two_inits([_epic("a")], [_epic("b")])
    doc["initiatives"][1]["id"] = "i0"
    errs = roadmap.validate(doc)
    assert len(errs) == 1
    assert "duplicate" in errs[0]
    assert "i0" in errs[0]


def test_graph_errors_initiative_id_equal_to_an_epic_id():
    doc = _two_inits([_epic("a")], [_epic("b")])
    doc["initiatives"][1]["id"] = "a"
    errs = roadmap.validate(doc)
    assert len(errs) == 1
    assert "duplicate" in errs[0]
    assert "a" in errs[0]


def test_graph_errors_schema_failure_skips_graph_checks():
    errs = roadmap.validate(_doc(_epic("a", ["a"], state="x")))
    assert errs
    assert all("→" not in e for e in errs)


def test_graph_errors_missing_jsonschema_gives_one_error(monkeypatch):
    import sys

    monkeypatch.setitem(sys.modules, "jsonschema", None)
    errs = roadmap.validate(_doc(_epic("a", ["a"])))
    assert len(errs) == 1
    assert "requirements-dev.txt" in errs[0]


def test_waves_one_plus_deepest_dependency():
    doc = _two_inits([_epic("a"), _epic("b", ["a"])], [_epic("c", ["b", "a"]), _epic("d")])
    assert roadmap.waves(doc) == {"a": 1, "b": 2, "c": 3, "d": 1}


# ---------- 1.4 changes, position, appetite (INV-4, D-2 to D-4) ----------


@dataclass(frozen=True)
class _Parts:
    design: bool = False
    tasks: str | None = None
    gate: str | None = None
    archived: str | None = None


def _change(repo, id_, proposal="# P\n", **parts):
    given = _Parts(**parts)
    base = Path(repo) / "openspec" / "changes"
    folder = base / "archive" / f"{given.archived}-{id_}" if given.archived else base / id_
    folder.mkdir(parents=True, exist_ok=True)
    if proposal is not None:
        (folder / "proposal.md").write_text(proposal)
    if given.design:
        (folder / "design.md").write_text("# D\n")
    if given.tasks is not None:
        (folder / "tasks.md").write_text(given.tasks)
    if given.gate is not None:
        (folder / "evidence").mkdir(exist_ok=True)
        (folder / "evidence" / "clarity-gate.md").write_text(given.gate)
    return folder


def _pos(repo, id_):
    return roadmap.position(repo, id_, roadmap.changes(repo))


def test_position_candidate_without_folder(tmp_path):
    assert _pos(tmp_path, "nothing").label == "candidate"


def test_position_folder_without_proposal_is_not_a_change(tmp_path):
    _change(tmp_path, "stage-sessions", proposal=None)
    (tmp_path / "openspec/changes/stage-sessions/deviations.md").write_text("x")
    assert _pos(tmp_path, "stage-sessions").label == "candidate"


def test_position_sliced_then_shaped(tmp_path):
    _change(tmp_path, "a", proposal="# P\n## Why\n")
    _change(tmp_path, "b", proposal="# P\n## No-gos\n- x\n")
    assert _pos(tmp_path, "a").label == "sliced"
    assert _pos(tmp_path, "b").label == "shaped"


def test_position_planned_and_unread_gate_log(tmp_path):
    _change(tmp_path, "a", design=True, tasks="## 1. S\n- [ ] 1.1 x\n")
    assert _pos(tmp_path, "a").label == "planned"
    assert _pos(tmp_path, "a").note is None
    _change(tmp_path, "b", design=True, tasks="## 1. S\n- [ ] 1.1 x\n", gate="no verdict here\n")
    pos = _pos(tmp_path, "b")
    assert (pos.label, pos.note) == ("planned", "gate log unread")


@pytest.mark.parametrize(
    "gate, score",
    [
        # lint-contract: run line with prose between the score and the verdict
        (
            "- run 1, 2026-12-15, 8.85/10, fail (item 10)\n- run 2, 2026-12-15, 9.3/10 on the five listed gaps (inline), pass. Fixes: x\n",
            "9.3",
        ),
        # skill-types: planner inline, score after a colon
        (
            "- run 1, 2026-12-15, 8.8/10, fail\n- run 2, 2026-12-15, planner inline, on those gaps only (R-0005): 9/10, pass\n",
            "9",
        ),
        # agent-contract: prefixed with "Gate run 2:"
        (
            "- Gate run 1: run 1, 2026-12-15, 8.8/10, fail\n- Gate run 2: run 2, 2026-12-15, 9.3/10, pass, by the planner\n",
            "9.3",
        ),
        # evidence-scope: unprefixed lines
        ("run 1, 2026-12-05, 8.5/10, fail\nrun 2, 2026-12-12, 9.1/10, pass (inline)\n", "9.1"),
        # a gap check repeats the run and the score it follows: no new score
        (
            "- run 1, 2026-12-25, 8.7/10, fail\n- run 1, 2026-12-25, gap check of 8.7/10: 4 of 4 gaps closed, pass\n",
            "8.7",
        ),
        # a gap check with an open gap the owner accepted
        (
            "- run 1, 2026-12-25, 8.7/10, fail\n- run 1, 2026-12-25, gap check of 8.7/10: 3 of 4 gaps closed, fail\n\nAccepted gaps: item 3 (DEC-9)\n",
            "8.7",
        ),
        # a gated PLAN revised later
        (
            "- run 1, 2026-12-25, 9.1/10, pass\n- run 1, 2026-12-26, change check of 9.1/10: 2 of 2 parts sound, pass\n",
            "9.1",
        ),
        # a TINY PLAN gets one unscored pass over the checklist
        ("- run 1, 2026-12-26, unscored: 14 of 14 items hold, pass\n", "unscored"),
        (
            "- run 1, 2026-12-26, unscored: 14 of 14 items hold, pass\n"
            "- run 1, 2026-12-27, change check of unscored: 1 of 1 parts sound, pass\n",
            "unscored",
        ),
    ],
    ids=[
        "lint-contract",
        "skill-types",
        "agent-contract",
        "unprefixed",
        "gap-check",
        "accepted-gap",
        "change-check",
        "tiny-unscored",
        "tiny-change-check",
    ],
)
def test_position_gated_real_forms(tmp_path, gate, score):
    _change(tmp_path, "a", design=True, tasks="## 1. S\n- [ ] 1.1 x\n", gate=gate)
    assert _pos(tmp_path, "a").label == f"gated {score}"


def test_position_last_run_fail_is_not_gated(tmp_path):
    _change(
        tmp_path,
        "a",
        design=True,
        tasks="## 1. S\n- [ ] 1.1 x\n",
        gate="run 1, 2026-12-15, 8.0/10, fail\n",
    )
    assert _pos(tmp_path, "a").label == "planned"


def test_position_failed_unscored_pass_is_not_gated(tmp_path):
    gate = "run 1, 2026-12-26, unscored: 12 of 14 items hold, fail\n"
    _change(tmp_path, "a", design=True, tasks="## 1. S\n- [ ] 1.1 x\n", gate=gate)
    assert (_pos(tmp_path, "a").label, _pos(tmp_path, "a").note) == ("planned", None)


def test_position_failed_gap_check_is_not_gated(tmp_path):
    gate = "run 1, 2026-12-25, 8.7/10, fail\nrun 1, 2026-12-25, gap check of 8.7/10: 3 of 4 gaps closed, fail\n"
    _change(tmp_path, "a", design=True, tasks="## 1. S\n- [ ] 1.1 x\n", gate=gate)
    assert _pos(tmp_path, "a").label == "planned"


def test_position_last_run_fail_with_accepted_dec_gap_is_gated(tmp_path):
    gate = (
        "run 2, 2026-12-15, 8.9/10, fail\n\nAccepted gaps: the item 12 residual (DEC-4)\nwrapped\n"
    )
    _change(tmp_path, "a", design=True, tasks="## 1. S\n- [ ] 1.1 x\n", gate=gate)
    assert _pos(tmp_path, "a").label == "gated 8.9"
    gate = "run 2, 2026-12-15, 8.9/10, fail\n\nAccepted gaps: none yet.\n"
    _change(tmp_path, "b", design=True, tasks="## 1. S\n- [ ] 1.1 x\n", gate=gate)
    assert _pos(tmp_path, "b").label == "planned"


def test_position_accepted_gap_of_an_earlier_run_does_not_gate_a_later_fail(tmp_path):
    gate = "run 1, 2026-12-15, 7/10, fail\nAccepted gaps: item 3 (DEC-3)\n\nrun 2, 2026-12-15, 8.0/10, fail\n"
    _change(tmp_path, "a", design=True, tasks="## 1. S\n- [ ] 1.1 x\n", gate=gate)
    assert _pos(tmp_path, "a").label == "planned"


def test_position_accepted_gap_after_the_last_run_gates_it_not_an_earlier_one(tmp_path):
    gate = "run 1, 2026-12-15, 7/10, fail\nAccepted gaps: none\n\nrun 2, 2026-12-15, 8.0/10, fail\n\nAccepted gaps: item 3 (DEC-3)\n"
    _change(tmp_path, "a", design=True, tasks="## 1. S\n- [ ] 1.1 x\n", gate=gate)
    assert _pos(tmp_path, "a").label == "gated 8.0"


def test_position_delivering_stage_with_zero_based_headings(tmp_path):
    tasks = "## 0. Pilot\n- [x] 0.1 a\n- [x] 0.2 b\n## 1. Next\n- [x] 1.1 c\n- [ ] 1.2 d\n## 2. Last\n- [ ] 2.1 e\n"
    _change(tmp_path, "a", design=True, tasks=tasks)
    assert _pos(tmp_path, "a").label == "delivering stage 2 of 3"


def test_position_planning_ticks_of_a_gated_epic_are_not_delivery(tmp_path):
    """#748: without a hand-over note no stage has merged."""
    gate, tasks = "run 1, 2026-12-01: 9.2/10 pass\n", "## 1. S\n- [x] 1.1 spike\n- [ ] 1.2 y\n"
    _change(tmp_path, "a", design=True, tasks=tasks, gate=gate)
    assert _pos(tmp_path, "a").label == "gated 9.2"
    (tmp_path / "openspec/changes/a/handover.md").write_text("## Next\ntask 1.2\n")
    assert _pos(tmp_path, "a").label == "delivering stage 1 of 1"


def test_position_ignores_inline_checkbox_and_checked_open_todos(tmp_path):
    tasks = (
        "## 1. Stage\n- [ ] 1.1 x\n- [ ] 1.2 y\n"
        "## Open todos\n- [x] OT-1 answered\n"
        "## Roadmap\nStage 1 [x] done soon\n- [x] a roadmap line\n"
    )
    _change(tmp_path, "a", design=True, tasks=tasks)
    assert _pos(tmp_path, "a").label == "planned"


def test_position_delivered_when_every_numbered_task_is_checked(tmp_path):
    tasks = "## 1. S\n- [x] 1.1 a\n## 2. T\n- [X] 2.1 b\n## Open todos\n- [ ] OT-1 open\n"
    _change(tmp_path, "a", design=True, tasks=tasks)
    assert _pos(tmp_path, "a").label == "delivered"


def test_position_tasks_without_numbered_sections_never_deliver(tmp_path):
    _change(tmp_path, "a", design=True, tasks="# Tasks\n- [x] a\n- [x] b\n")
    assert _pos(tmp_path, "a").label == "planned"


def test_position_archived_wins(tmp_path):
    _change(tmp_path, "a", design=True, tasks="## 1. S\n- [x] 1.1 a\n", archived="2026-06-18")
    assert _pos(tmp_path, "a").label == "archived 2026-06-18"


def test_position_archive_folder_matches_the_whole_id(tmp_path):
    _change(tmp_path, "a-b", archived="2026-06-18")
    assert _pos(tmp_path, "b").label == "candidate"
    assert _pos(tmp_path, "a-b").label == "archived 2026-06-18"


# appetite (D-4)


@pytest.mark.parametrize(
    "bold, size",
    [
        ("**MEDIUM, in gated batches.** Each batch", "MEDIUM"),
        ("**LARGE** (DEC-14; sliced as MEDIUM). Four", "LARGE"),
        ("**VERY LARGE.** many", "VERY LARGE"),
        ("**LARGE.** A new", "LARGE"),
        ("**Several** things move", None),
    ],
)
def test_appetite_from_proposal_bold(tmp_path, bold, size):
    _change(tmp_path, "a", proposal=f"# P\n## Appetite\n\n{bold}\n\n## Next\n**HUGE**\n")
    assert roadmap.appetite(tmp_path, {"id": "a"}, roadmap.changes(tmp_path)) == (size, [])


_TEMPLATE_COMMENT = (
    "<!-- One size: TINY / SMALL / MEDIUM / LARGE / VERY LARGE / HUGE. Never days or weeks. -->"
)


@pytest.mark.parametrize(
    "body, size",
    [
        ("MEDIUM. One page out of two", "MEDIUM"),
        ("**MEDIUM.** bold", "MEDIUM"),
        ("*SMALL* italic", "SMALL"),
        ("`LARGE` backticked", "LARGE"),
        ("**`HUGE`** both", "HUGE"),
        ("VERY LARGE: many", "VERY LARGE"),
        (f"{_TEMPLATE_COMMENT}\n\nTINY, one line", "TINY"),
        ("<!--\n**HUGE** in a comment\n-->\n**SMALL**", "SMALL"),
        ("This is **MEDIUM**.", "MEDIUM"),
        ("Size: **LARGE**", "LARGE"),
        ("This is MEDIUM.", None),
        ("MEDIUMS are not a size", None),
    ],
)
def test_appetite_is_read_with_or_without_bold(tmp_path, body, size):
    """D-11: the size word that starts the text, else the first bold text."""
    _change(tmp_path, "a", proposal=f"# P\n## Appetite\n\n{body}\n\n## Next\nHUGE\n")
    assert roadmap.appetite(tmp_path, {"id": "a"}, roadmap.changes(tmp_path)) == (size, [])


def test_appetite_absent_section_falls_back_to_yaml(tmp_path):
    _change(tmp_path, "context-economy", proposal="# P\n## Why\n")
    got = roadmap.appetite(
        tmp_path, {"id": "context-economy", "appetite": "SMALL"}, roadmap.changes(tmp_path)
    )
    assert got == ("SMALL", [])
    assert roadmap.appetite(tmp_path, {"id": "context-economy"}, roadmap.changes(tmp_path)) == (
        None,
        [],
    )


def test_appetite_typed_in_both_is_an_error(tmp_path):
    _change(tmp_path, "a", proposal="# P\n## Appetite\n**LARGE.** x\n")
    size, errs = roadmap.appetite(
        tmp_path, {"id": "a", "appetite": "LARGE"}, roadmap.changes(tmp_path)
    )
    assert size == "LARGE"
    assert len(errs) == 1
    assert "remove it from the yaml" in errs[0]


# lookup and listing (INV-4)


def test_changes_open_and_archived_both_is_an_error(tmp_path):
    _change(tmp_path, "a")
    _change(tmp_path, "a", archived="2026-06-18")
    errs = roadmap.changes(tmp_path).errors
    assert len(errs) == 1
    assert "a" in errs[0]
    assert "archive" in errs[0]


def test_changes_archived_twice_is_an_error_naming_both_folders(tmp_path):
    _change(tmp_path, "a", archived="2026-06-18")
    _change(tmp_path, "a", archived="2026-07-01")
    (error,) = roadmap.changes(tmp_path).errors
    assert "2026-06-18-a" in error
    assert "2026-07-01-a" in error


def test_changes_listed_create_folder_without_entry(tmp_path):
    _change(tmp_path, "new-one")
    errs = roadmap.listing_errors(_doc(_epic("a")), roadmap.changes(tmp_path))
    assert len(errs) == 1
    assert "new-one" in errs[0]
    assert "add an entry" in errs[0]


def test_changes_listed_replace_renamed_folder(tmp_path):
    _change(tmp_path, "renamed")
    errs = roadmap.listing_errors(_doc(_epic("old")), roadmap.changes(tmp_path))
    assert len(errs) == 1
    assert "renamed" in errs[0]


def test_changes_listed_delete_entry_removed(tmp_path):
    _change(tmp_path, "a")
    _change(tmp_path, "b")
    errs = roadmap.listing_errors(_doc(_epic("a")), roadmap.changes(tmp_path))
    assert len(errs) == 1
    assert "b" in errs[0]


def test_changes_listed_bulk_archived_entry_stays_listed(tmp_path):
    _change(tmp_path, "a", archived="2026-06-18")
    assert roadmap.listing_errors(_doc(_epic("a")), roadmap.changes(tmp_path)) == []


def test_changes_listed_internal_folder_without_proposal_ignored(tmp_path):
    _change(tmp_path, "stage-sessions", proposal=None)
    assert roadmap.listing_errors(_doc(_epic("a")), roadmap.changes(tmp_path)) == []


def test_changes_listed_update_keeps_the_id(tmp_path):
    _change(tmp_path, "a", proposal="# P\n## No-gos\n")
    assert roadmap.listing_errors(_doc(_epic("a")), roadmap.changes(tmp_path)) == []


# ---------- 1.5 starts_after_line and the D-5 check (INV-5) ----------

_WRAPPED = (
    "# P\n\n**Starts after:** `skill-types` archived and `workflow-contract` archived. `agent-contract` and\n"
    "`orca-binding` also edit `tools/repo_lint/registry.yaml`: all start.\n\nMore prose `lint-contract` archived\n"
)
_BLOCKQUOTE = (
    "# P\n> concern running and approving model runs). This change keeps its batch\n"
    "> suites and runs them on that runner. **Starts after:** `scenario-runner` archived. The PLAN is\n"
    "> re-derived then; `other` archived is on this line too.\n\nafter `x` archived\n"
)


def test_starts_after_line_forms():
    assert roadmap.starts_after_line("# P\n\n**Starts after:** none\n\ntext\n") == []
    assert roadmap.starts_after_line("**Starts after:** `lint-contract` archived\n") == [
        "lint-contract"
    ]
    assert roadmap.starts_after_line(_WRAPPED) == ["skill-types", "workflow-contract"]
    assert roadmap.starts_after_line(_BLOCKQUOTE) == ["scenario-runner", "other"]
    assert roadmap.starts_after_line("# P\n\nno such line\n") is None


def _epic_with_line(tmp_path, id_, line):
    _change(tmp_path, id_, proposal=f"# P\n\n{line}\n\ntext\n" if line is not None else "# P\n")


def _copy_errors(tmp_path, *epics):
    return roadmap.starts_after_errors(tmp_path, _doc(*epics), roadmap.changes(tmp_path))


def test_starts_after_copy_agrees(tmp_path):  # holds
    _epic_with_line(tmp_path, "a", "**Starts after:** `x` archived and `y` archived")
    assert _copy_errors(tmp_path, _epic("a", ["y", "x"])) == []


def test_starts_after_copy_create_new_proposal_disagrees(tmp_path):
    _epic_with_line(tmp_path, "a", "**Starts after:** `x` archived")
    errs = _copy_errors(tmp_path, _epic("a", []))
    assert len(errs) == 1
    assert "x" in errs[0]
    assert "[]" in errs[0]
    assert "a" in errs[0]


def test_starts_after_copy_update_yaml_edited(tmp_path):
    _epic_with_line(tmp_path, "a", "**Starts after:** none")
    errs = _copy_errors(tmp_path, _epic("a", ["lint-contract"]))
    assert len(errs) == 1
    assert "lint-contract" in errs[0]
    assert "align the yaml or the line" in errs[0]


def test_starts_after_copy_replace_dependency_renamed_in_yaml_only(tmp_path):
    _epic_with_line(tmp_path, "a", "**Starts after:** `old` archived")
    errs = _copy_errors(tmp_path, _epic("a", ["new"]))
    assert len(errs) == 1
    assert "old" in errs[0]
    assert "new" in errs[0]


def test_starts_after_copy_delete_line_removed_is_unchecked(tmp_path):
    _epic_with_line(tmp_path, "a", None)
    assert _copy_errors(tmp_path, _epic("a", ["x"])) == []


def test_starts_after_copy_bulk_every_entry_checked(tmp_path):
    _epic_with_line(tmp_path, "a", "**Starts after:** none")
    _epic_with_line(tmp_path, "b", "**Starts after:** `a` archived")
    _epic_with_line(tmp_path, "c", "**Starts after:** none")
    errs = _copy_errors(tmp_path, _epic("c", ["a"]), _epic("b", ["a"]), _epic("a"))
    assert len(errs) == 1
    assert "c" in errs[0]


def test_starts_after_copy_internal_wrapped_and_blockquote_forms(tmp_path):
    _change(tmp_path, "dependency-lint", proposal=_WRAPPED)
    _change(tmp_path, "evaluate-catalogue", proposal=_BLOCKQUOTE)
    assert (
        _copy_errors(
            tmp_path,
            _epic("dependency-lint", ["skill-types", "workflow-contract"]),
            _epic("evaluate-catalogue", ["scenario-runner", "other"]),
        )
        == []
    )


def test_starts_after_copy_candidate_and_archived(tmp_path):
    _change(tmp_path, "done", proposal="**Starts after:** `x` archived\n", archived="2026-06-18")
    errs = _copy_errors(tmp_path, _epic("done", []), _epic("cand", ["x"]))
    assert len(errs) == 1
    assert "done" in errs[0]


def test_changes_archive_dir_itself_is_not_a_change(tmp_path):
    _change(tmp_path, "a", archived="2026-06-18")
    assert "archive" not in roadmap.changes(tmp_path).open


# ---------- 2.2 drift_errors and main (INV-1, INV-2) ----------

_TASKS = "## 1. A\n\n- [x] 1.1 a\n\n## 2. B\n\n- [ ] 2.1 b\n"


def _write_yaml(repo, doc):
    path = Path(repo) / "openspec" / "roadmap.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(doc, sort_keys=False))
    return path


def _repo(tmp_path):
    """A tree with one open change, one candidate, and a fresh page."""
    _change(tmp_path, "alpha", tasks=_TASKS)
    _write_yaml(tmp_path, _doc(_epic("alpha"), _epic("cand", ["alpha"])))
    assert roadmap.main(tmp_path) == 0
    return tmp_path


def _stale_only(errors):
    return (
        len(errors) == 1
        and "docs/development/roadmap.html" in errors[0]
        and "make roadmap" in errors[0]
    )


def test_drift_errors_clean_tree(tmp_path):
    assert roadmap.drift_errors(_repo(tmp_path)) == []


def test_drift_errors_missing_page_is_stale(tmp_path):
    repo = _repo(tmp_path)
    (repo / roadmap.HTML_PAGE).unlink()
    assert _stale_only(roadmap.drift_errors(repo))


def _create(repo):
    _write_yaml(repo, _doc(_epic("alpha"), _epic("cand", ["alpha"]), _epic("extra")))


def _update(repo):
    (repo / "openspec/changes/alpha/tasks.md").write_text(_TASKS.replace("- [ ]", "- [x]"))


def _replace(repo):
    _write_yaml(repo, _doc(_epic("alpha"), _epic("renamed", ["alpha"])))


def _delete(repo):
    _write_yaml(repo, _doc(_epic("alpha")))


def _bulk(repo):
    archive = repo / "openspec/changes/archive"
    archive.mkdir()
    (repo / "openspec/changes/alpha").rename(archive / "2026-02-03-alpha")


@pytest.mark.parametrize(
    "mutate", [_create, _update, _replace, _delete, _bulk], ids=lambda f: f.__name__[1:]
)
def test_stale_page_named(tmp_path, mutate):
    repo = _repo(tmp_path)
    mutate(repo)
    assert _stale_only(roadmap.drift_errors(repo))


def _internal(repo):
    """The renderer itself: nothing in the tree changes."""


@pytest.mark.parametrize(
    "mutate", [_create, _update, _replace, _delete, _bulk, _internal], ids=lambda f: f.__name__[1:]
)
def test_pure(tmp_path, monkeypatch, mutate):
    """INV-1: after each write path two runs give the same page, with no clock, network, process or git."""
    import socket
    import subprocess
    import time

    repo = _repo(tmp_path)
    mutate(repo)

    def boom(*args, **kwargs):
        raise AssertionError("clock, network or process read")

    monkeypatch.setattr(time, "time", boom)
    monkeypatch.setattr(socket, "socket", boom)
    monkeypatch.setattr(subprocess, "Popen", boom)
    assert not (repo / ".git").exists()
    first = roadmap.render_html(repo, roadmap.load(repo))
    assert roadmap.render_html(repo, roadmap.load(repo)) == first


def test_no_module_of_the_package_reads_the_date():
    calls = [
        f"{path.name}:{node.lineno}"
        for path in sorted((REPO / "tools" / "roadmap").glob("*.py"))
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
        if isinstance(node, ast.Call)
        and getattr(node.func, "attr", getattr(node.func, "id", "")) in {"now", "today"}
    ]
    assert calls == []


def test_stale_page_internal_renderer_edited(tmp_path):
    repo = _repo(tmp_path)
    page = repo / roadmap.HTML_PAGE
    page.write_text(page.read_text().replace("<title>", "<title>!", 1))
    assert _stale_only(roadmap.drift_errors(repo))


def test_drift_errors_reports_source_errors(tmp_path):
    _change(tmp_path, "unlisted")
    _write_yaml(tmp_path, _doc(_epic("alpha")))
    errors = roadmap.drift_errors(tmp_path)
    assert any("unlisted" in e and "add an entry" in e for e in errors)


def test_drift_errors_reads_changes_errors(tmp_path):
    _change(tmp_path, "alpha")
    _change(tmp_path, "alpha", archived="2026-01-01")
    _write_yaml(tmp_path, _doc(_epic("alpha")))
    assert any("both open" in e for e in roadmap.drift_errors(tmp_path))


def test_drift_errors_reports_appetite_and_copy_errors(tmp_path):
    _change(
        tmp_path,
        "alpha",
        proposal="# P\n\n**Starts after:** `x` archived\n\n## Appetite\n\n**MEDIUM.**\n",
    )
    _write_yaml(tmp_path, _doc(_epic("alpha", appetite="SMALL")))
    errors = roadmap.drift_errors(tmp_path)
    assert any("appetite" in e for e in errors)
    assert any("Starts after" in e for e in errors)


def test_drift_errors_unreadable_file_is_one_error(tmp_path):
    assert len(roadmap.drift_errors(tmp_path)) == 1


def test_main_never_writes_source(tmp_path):
    repo = _repo(tmp_path)
    source = repo / roadmap.ROADMAP_FILE
    before = source.read_bytes()
    assert roadmap.main(repo) == 0
    assert source.read_bytes() == before


def test_main_source_error_exits_1_and_writes_nothing(tmp_path, capsys):
    _change(tmp_path, "unlisted")
    _write_yaml(tmp_path, _doc(_epic("alpha")))
    assert roadmap.main(tmp_path) == 1
    assert not (tmp_path / roadmap.HTML_PAGE).exists()
    assert "unlisted" in capsys.readouterr().out


def _untitled(id_="alpha"):
    return {"id": id_, "starts_after": []}


def test_a_shaped_epic_without_summary_renders(tmp_path):
    _change(tmp_path, "alpha", proposal="# EPIC: One title\n")
    _write_yaml(tmp_path, _doc(_untitled()))
    assert roadmap.main(tmp_path) == 0
    assert "One title" in (tmp_path / roadmap.HTML_PAGE).read_text(encoding="utf-8")


@pytest.mark.parametrize("proposal", [None, "# P\n"], ids=["candidate", "untitled-change"])
def test_an_epic_with_neither_title_nor_summary_is_an_error(tmp_path, capsys, proposal):
    if proposal:
        _change(tmp_path, "alpha", proposal=proposal)
    _write_yaml(tmp_path, _doc(_untitled()))
    assert roadmap.main(tmp_path) == 1
    assert not (tmp_path / roadmap.HTML_PAGE).exists()
    assert "alpha has no `# EPIC:` title and no summary" in capsys.readouterr().out


def test_real_repo_generation_is_noop():
    """INV-2 internal: the committed page equals a fresh render, and every open change is listed."""
    assert roadmap.drift_errors(REPO) == []
    doc = roadmap.load(REPO)
    assert (REPO / roadmap.HTML_PAGE).read_text(encoding="utf-8") == roadmap.render_html(REPO, doc)


def test_real_repo_candidates_after_roadmap_spine():
    epics = {e["id"]: e for i in roadmap.load(REPO)["initiatives"] for e in i["epics"]}
    assert (
        epics["roadmap-dates"]["starts_after"] == []
    )  # the owner's order, roadmap-lead DEC-15, 2026-12-16
    # shaped 2026-12-16: the appetite now comes from its proposal, not the yaml
    assert "appetite" not in epics["roadmap-dates"]
    assert roadmap.appetite(REPO, epics["roadmap-dates"], roadmap.changes(REPO))[0] == "MEDIUM"


def test_main_stale_page_is_rewritten(tmp_path):
    repo = _repo(tmp_path)
    _update(repo)
    assert roadmap.main(repo) == 0
    assert roadmap.drift_errors(repo) == []
