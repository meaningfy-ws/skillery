"""The HTML roadmap page (docs/development/roadmap.html): stages, view, presentation, drift.

Derived from openspec/roadmap.yaml and the change folders only, like the markdown page (INV-1,
INV-2, INV-6 of the roadmap-spine change): no typed state, same tree gives the same bytes.
"""

from pathlib import Path

import pytest

from tests.test_roadmap import _change, _doc, _epic, _issue, _pos, _repo, _write_yaml
from tools.roadmap import derive as roadmap, page as roadmap_page

REPO = Path(__file__).resolve().parents[1]

_TASKS = (
    "## 1. Stage 1: the core (DEC-1, 2)\n\n- [x] 1.1 a\n- [x] 1.2 b\n\n"
    "## 2. Stage 2: the spike\n\n- [x] 2.1 c\n- [ ] 2.2 d\n\n"
    "## 3. Stage 3: the close\n\n- [ ] 3.1 e\n\n"
    "## Verification\n\n- [ ] not a stage\n"
)


# ---------- stages: read from tasks.md ----------


def test_stages_title_without_prefix_and_decision_suffix(tmp_path):
    _change(tmp_path, "alpha", tasks=_TASKS)
    got = roadmap.stages(tmp_path, "alpha", roadmap.changes(tmp_path))
    assert [(s.number, s.title, s.done, s.total) for s in got] == [
        (1, "the core", 2, 2),
        (2, "the spike", 1, 2),
        (3, "the close", 0, 1),
    ]


@pytest.mark.parametrize(
    "heading",
    [
        "## 1. Stage 1: the core (DEC-1, 2)",
        "## 1. Stage 1: the core ([DEC-4..9, 13](proposal.md#key-decisions))",
        "## 1. the core",
        "## 1. Stage 1: the core (`proposal.md#key-decisions` DEC-2, 6, 10)",
        "## 1. Stage 1: the core (`design.md#decisions` D-6)",
    ],
)
def test_stage_title_drops_number_prefix_and_decision_references(heading):
    assert roadmap._stage_title(heading) == "the core"


def test_stage_title_keeps_a_trailing_parenthesis_that_is_not_a_decision():
    assert roadmap._stage_title("## 2. Stage 2: the spike (on approval A-1)") == "the spike (on approval A-1)"


def test_stages_of_an_archived_change(tmp_path):
    _change(tmp_path, "old", tasks="## 1. A\n\n- [x] 1.1 a\n", archived="2026-01-02")
    got = roadmap.stages(tmp_path, "old", roadmap.changes(tmp_path))
    assert [(s.number, s.done, s.total) for s in got] == [(1, 1, 1)]


@pytest.mark.parametrize("id_", ["nothing", "no-tasks"])
def test_stages_none_without_a_task_list(tmp_path, id_):
    _change(tmp_path, "no-tasks")
    assert roadmap.stages(tmp_path, id_, roadmap.changes(tmp_path)) == []


def test_stage_complete_agrees_with_position_an_empty_stage_is_complete():
    assert roadmap.Stage(1, "t", 1, 1).complete
    assert roadmap.Stage(1, "t", 0, 0).complete
    assert not roadmap.Stage(1, "t", 1, 2).complete


def test_empty_stage_never_leaves_a_delivered_epic_unfinished(tmp_path):
    _change(tmp_path, "alpha", tasks="## 1. A\n\n- [x] 1.1 a\n\n## 2. B\n\nno tasks yet\n")
    assert _pos(tmp_path, "alpha").label == "delivered"
    assert _states(_view(tmp_path, _doc(_epic("alpha"))), "alpha") == ["done", "done"]


@pytest.mark.parametrize(
    ("heading", "title"),
    [
        ("## 1. (DEC-1)", "Stage 1"),
        ("## 2. Stage 2 - the spike", "the spike"),
        ("## 3. Stage 3. the close", "the close"),
        ("## 4. Stage 4: the end (DEC-1) (DEC-2)", "the end (DEC-1)"),
    ],
)
def test_stage_title_odd_headings(heading, title):
    assert roadmap._stage_title(heading) == title


# ---------- view: states of the chips ----------


def _view(tmp_path, doc):
    return roadmap.view(tmp_path, doc, roadmap.changes(tmp_path))


def _states(view, id_):
    return [chip.state for chip in next(e for e in view.epics if e.id == id_).chips]


def test_view_delivering_epic_has_done_build_wait(tmp_path):
    _change(tmp_path, "alpha", tasks=_TASKS)
    assert _states(_view(tmp_path, _doc(_epic("alpha"))), "alpha") == ["done", "build", "wait"]


def test_view_archived_epic_is_all_done(tmp_path):
    _change(tmp_path, "old", tasks="## 1. A\n\n- [x] 1.1 a\n", archived="2026-01-02")
    assert _states(_view(tmp_path, _doc(_epic("old"))), "old") == ["done"]


def test_view_archived_chips_carry_no_task_count(tmp_path):
    _change(tmp_path, "old", tasks="## 1. A\n\n- [ ] 1.1 never ticked\n", archived="2026-01-02")
    (chip,) = _view(tmp_path, _doc(_epic("old"))).epics[0].chips
    assert (chip.state, chip.detail) == ("done", "")


def test_view_gated_epic_with_finished_dependencies_is_ready(tmp_path):
    _change(tmp_path, "base", tasks="## 1. A\n\n- [x] 1.1 a\n", archived="2026-01-02")
    _change(tmp_path, "next", design=True, tasks="## 1. A\n\n- [ ] 1.1 a\n\n## 2. B\n\n- [ ] 2.1 b\n",
            gate="run 1, 2026-12-01: 9.2/10 pass\n")
    doc = _doc(_epic("base"), _epic("next", ["base"]))
    assert _states(_view(tmp_path, doc), "next") == ["ready", "wait"]


def test_view_gated_epic_behind_an_open_dependency_waits(tmp_path):
    _change(tmp_path, "base", tasks="## 1. A\n\n- [ ] 1.1 a\n")
    _change(tmp_path, "next", design=True, tasks="## 1. A\n\n- [ ] 1.1 a\n", gate="run 1, 2026-12-01: 9.2/10 pass\n")
    doc = _doc(_epic("base"), _epic("next", ["base"]))
    assert _states(_view(tmp_path, doc), "next") == ["wait"]


def test_view_candidate_is_one_waiting_chip_with_its_position(tmp_path):
    view = _view(tmp_path, _doc(_epic("cand")))
    (chip,) = view.epics[0].chips
    assert (chip.state, chip.title) == ("wait", "candidate")


def test_view_counts(tmp_path):
    _change(tmp_path, "alpha", tasks=_TASKS)
    _change(tmp_path, "old", tasks="## 1. A\n\n- [x] 1.1 a\n", archived="2026-01-02")
    view = _view(tmp_path, _doc(_epic("alpha"), _epic("old"), _epic("cand")))
    assert (view.stages_done, view.stages_total, view.stages_building) == (2, 4, 1)
    assert (view.epics_total, view.epics_archived) == (3, 1)


# ---------- notes derived from the change folders ----------


def _handover(folder, done):
    (folder / "handover.md").write_text(f"# Hand-over: x\n\n## Done\n{done}\n\n## Next\nLater.\n")


def test_state_is_the_first_paragraph_of_done(tmp_path):
    _handover(_change(tmp_path, "alpha", tasks=_TASKS), "Stage 1 shipped\nacross two lines.\n\nSecond paragraph.")
    assert _view(tmp_path, _doc(_epic("alpha"))).epics[0].state == "Stage 1 shipped across two lines."


def test_state_is_cut_at_a_word_with_an_ellipsis(tmp_path):
    _handover(_change(tmp_path, "alpha", tasks=_TASKS), "word " * 200)
    state = _view(tmp_path, _doc(_epic("alpha"))).epics[0].state
    assert len(state) <= 281 and state.endswith("word…")


@pytest.mark.parametrize("handover", [None, "# H\n\n## Next\nonly next\n", "# H\n\n## Done\n\n## Next\nx\n"])
def test_state_is_empty_without_a_done_paragraph(tmp_path, handover):
    folder = _change(tmp_path, "alpha", tasks=_TASKS)
    if handover:
        (folder / "handover.md").write_text(handover)
    assert _view(tmp_path, _doc(_epic("alpha"))).epics[0].state == ""


def test_state_of_an_archived_epic_comes_from_its_archive_folder(tmp_path):
    _handover(_change(tmp_path, "old", tasks="## 1. A\n\n- [x] 1.1 a\n", archived="2026-01-02"), "It ended well.")
    assert _view(tmp_path, _doc(_epic("old"))).epics[0].state == "It ended well."


def test_log_is_the_archive_newest_first(tmp_path):
    for date, id_ in (("2026-01-02", "older"), ("2026-03-04", "newer"), ("2026-03-04", "also")):
        _change(tmp_path, id_, archived=date)
    doc = _doc(_epic("older"), _epic("newer"), _epic("also"))
    log = _view(tmp_path, doc).log
    assert [(e.date, e.id) for e in log] == [("2026-03-04", "also"), ("2026-03-04", "newer"), ("2026-01-02", "older")]
    assert log[0].summary == "S" and log[0].href == "../../openspec/changes/archive/2026-03-04-also/"


def test_log_lists_an_archived_change_the_roadmap_does_not(tmp_path):
    _change(tmp_path, "gone", archived="2026-01-02")
    (entry,) = _view(tmp_path, _doc(_epic("alpha"))).log
    assert (entry.id, entry.summary) == ("gone", "")


def test_log_and_state_reach_the_page_escaped(tmp_path):
    _handover(_change(tmp_path, "alpha", tasks=_TASKS), "<b>x</b> `code`")
    _change(tmp_path, "old", archived="2026-01-02")
    page = roadmap_page.render_html(_view(tmp_path, _doc(_epic("alpha"), _epic("old", summary="<i>y</i>"))))
    assert "&lt;b&gt;x&lt;/b&gt; <code>code</code>" in page
    assert "2026-01-02" in page and "&lt;i&gt;y&lt;/i&gt;" in page and "<i>y</i>" not in page


def test_page_without_archive_has_no_log(tmp_path):
    assert "Archive log" not in _html(tmp_path)


# ---------- presentation ----------


def _html(tmp_path, doc=None):
    _change(tmp_path, "alpha", tasks=_TASKS)
    doc = doc or _doc(_epic("alpha"), _epic("cand", ["alpha"]))
    return roadmap_page.render_html(_view(tmp_path, doc))


def test_page_names_every_epic_chip_and_wave(tmp_path):
    page = _html(tmp_path)
    for text in ("alpha", "cand", "the spike", "Wave 1", "Wave 2", 'class="chip build"', 'class="chip done"'):
        assert text in page


def test_page_links_relative_to_the_page(tmp_path):
    assert 'href="../../openspec/changes/alpha/proposal.md"' in _html(tmp_path)


def test_page_escapes_what_the_yaml_carries(tmp_path):
    doc = _doc(_epic("alpha"), notes=["a <script>x</script> & `code`"])
    doc["initiatives"][0]["epics"][0]["summary"] = '<img src="x">'
    page = _html(tmp_path, doc)
    assert "<script>x</script>" not in page and "<img" not in page
    assert "&lt;script&gt;x&lt;/script&gt; &amp; <code>code</code>" in page


def test_page_escapes_stage_titles_ids_branches_and_appetites(tmp_path):
    _change(tmp_path, "alpha", proposal="# P\n\n## Appetite\n\n**LARGE.** x\n", tasks="## 1. <b>bold</b> & more\n\n- [ ] 1.1 a\n")
    doc = _doc(_epic("alpha"), branch="<i>b</i>")
    doc["initiatives"][0]["title"] = "<u>T</u>"
    page = roadmap_page.render_html(_view(tmp_path, doc))
    assert "&lt;b&gt;bold&lt;/b&gt; &amp; more" in page
    assert "&lt;i&gt;b&lt;/i&gt;" in page and "&lt;u&gt;T&lt;/u&gt;" in page
    for raw in ("<b>bold</b>", "<i>b</i>", "<u>T</u>"):
        assert raw not in page


def test_page_is_self_contained(tmp_path):
    page = _html(tmp_path)
    assert "<script src" not in page and "http://" not in page and "https://" not in page
    assert "<link" not in page and "@import" not in page


def _grouped(tmp_path):
    """Two initiatives. `init`: a critical EPIC, a normal one, an implemented one, a deferred one and a
    ticket. `other`: one EPIC and a deferred issue. A ticket with no initiative."""
    _change(tmp_path, "old", tasks="## 1. A\n\n- [x] 1.1 a\n", archived="2026-01-02")
    _change(tmp_path, "alpha", tasks=_TASKS)
    doc = _doc(
        _epic("alpha", group="critical"), _epic("old"), _epic("beta"), _epic("later", group="deferred-epics"),
        issues=[
            _issue("fix-it", number=7, initiative="init"),
            _issue("park-it", group="deferred-issues", initiative="other"),
            _issue("loose"),
        ],
    )
    doc["groups"] += [
        {"id": "deferred-epics", "title": "Deferred EPICs", "kind": "epics"},
        {"id": "deferred-issues", "title": "Deferred issues", "kind": "issues"},
    ]
    doc["initiatives"].append({"id": "other", "title": "Other", "group": "normal", "epics": [_epic("gamma")]})
    return doc


def _ids(rows):
    return [r.id for r in rows]


def _section(view, id_):
    return next(s for s in view.sections if s.initiative and s.initiative.id == id_)


def test_view_has_a_section_per_initiative_then_a_general_one(tmp_path):
    view = _view(tmp_path, _grouped(tmp_path))
    assert [s.initiative and s.initiative.id for s in view.sections] == ["init", "other", None]


def test_view_has_no_general_section_without_a_loose_issue(tmp_path):
    doc = _grouped(tmp_path)
    doc["issues"] = [i for i in doc["issues"] if i["id"] != "loose"]
    assert [s.initiative.id for s in _view(tmp_path, doc).sections] == ["init", "other"]


def test_a_section_holds_its_epics_and_issues_by_group_in_file_order(tmp_path):
    section = _section(_view(tmp_path, _grouped(tmp_path)), "init")
    by = {g.id: g for g in section.groups}
    assert list(by) == ["critical", "normal", "tickets", "deferred-epics", "deferred-issues"]
    assert _ids(by["critical"].epics) == ["alpha"] and _ids(by["normal"].epics) == ["beta"]
    assert _ids(by["deferred-epics"].epics) == ["later"]
    assert _ids(by["tickets"].issues) == ["fix-it"] and by["deferred-issues"].issues == []


def test_an_initiative_never_shows_another_initiatives_rows(tmp_path):
    view = _view(tmp_path, _grouped(tmp_path))
    other = _section(view, "other")
    assert _ids([e for g in other.groups for e in g.epics]) == ["gamma"]
    assert _ids([i for g in other.groups for i in g.issues]) == ["park-it"]
    general = view.sections[-1]
    assert _ids([i for g in general.groups for i in g.issues]) == ["loose"]
    assert [e for g in general.groups for e in g.epics] == []


def test_an_archived_epic_is_implemented_in_its_own_section_and_leaves_its_group(tmp_path):
    view = _view(tmp_path, _grouped(tmp_path))
    section = _section(view, "init")
    assert _ids(section.implemented) == ["old"]
    assert "old" not in [e.id for g in section.groups for e in g.epics]
    assert _ids(_section(view, "other").implemented) == []
    assert (view.epics_total, view.epics_archived) == (5, 1)


def test_an_issue_links_to_github_only_with_a_repository_and_a_number(tmp_path):
    def hrefs(doc):
        return {i.id: i.href for s in _view(tmp_path, doc).sections for g in s.groups for i in g.issues}

    doc = _grouped(tmp_path)
    plain = hrefs(doc)
    doc["repository"] = "owner/name"
    assert set(plain.values()) == {None}
    assert hrefs(doc) == {"fix-it": "https://github.com/owner/name/issues/7", "park-it": None, "loose": None}


def test_page_nests_a_fold_per_group_inside_a_fold_per_initiative(tmp_path):
    page = roadmap_page.render_html(_view(tmp_path, _grouped(tmp_path)))
    assert page.index("<summary>Init") < page.index("<summary>Critical") < page.index("<summary>Other")
    for title in ("Critical", "Normal", "Tickets", "Deferred EPICs", "Deferred issues", "General"):
        assert f"<summary>{title}" in page
    assert page.count('<details class="grp init" open>') == 3  # init, other, general


def test_page_hides_the_groups_that_are_empty_in_an_initiative(tmp_path):
    page = roadmap_page.render_html(_view(tmp_path, _grouped(tmp_path)))
    other = page[page.index("<summary>Other") : page.index("<summary>General")]
    assert "<summary>Normal" in other and "<summary>Deferred issues" in other
    assert "<summary>Critical" not in other and "<summary>Tickets" not in other
    assert "No EPICs in this group" not in page and "No issues in this group" not in page


def test_the_implemented_group_of_an_initiative_is_collapsed(tmp_path):
    page = roadmap_page.render_html(_view(tmp_path, _grouped(tmp_path)))
    assert page.count('<details class="grp implemented">') == 1  # only `init` has an archived EPIC
    init = page[page.index("<summary>Init") : page.index("<summary>Other")]
    assert init.index("<summary>Deferred EPICs") < init.index("Implemented EPICs")


def test_issues_render_as_a_list_with_a_link_and_escaped_text(tmp_path):
    doc = _grouped(tmp_path)
    doc["repository"] = "owner/name"
    doc["issues"][1]["title"] = "<b>x</b>"
    page = roadmap_page.render_html(_view(tmp_path, doc))
    assert '<a href="https://github.com/owner/name/issues/7">#7</a>' in page
    assert "&lt;b&gt;x&lt;/b&gt;" in page and "<b>x</b>" not in page


def test_initiative_notes_and_branch_sit_in_its_fold_before_its_groups(tmp_path):
    doc = _grouped(tmp_path)
    doc["initiatives"][0].update(notes=["a note"], branch="feature/x")
    page = roadmap_page.render_html(_view(tmp_path, doc))
    assert page.index("<summary>Init") < page.index("a note") < page.index("<summary>Critical")
    assert "feature/x" in page


def test_page_has_the_two_controls(tmp_path):
    page = roadmap_page.render_html(_view(tmp_path, _grouped(tmp_path)))
    assert 'id="tall"' in page and "Expand all groups" in page
    assert 'id="tnone"' in page and "Collapse all groups" in page
    assert "tpast" not in page and "hide-past" not in page


# ---------- counts read as English ----------


def test_one_epic_and_one_issue_are_singular_and_many_are_plural(tmp_path):
    page = roadmap_page.render_html(_view(tmp_path, _grouped(tmp_path)))
    other = page[page.index("<summary>Other") : page.index("<summary>General")]
    assert "1 EPIC · " in other and "1 EPICs" not in page
    assert "1 issue<" in other and "1 issues" not in page
    assert "4 EPICs · " in page  # init: alpha, beta, later and the archived old


# ---------- groups on the markdown page ----------


def _markdown(tmp_path):
    return roadmap.render(tmp_path, _grouped(tmp_path))


def test_markdown_nests_a_heading_per_group_inside_each_initiative(tmp_path):
    page = _markdown(tmp_path)
    assert page.index("## Init") < page.index("### Critical") < page.index("### Normal") < page.index("## Other")
    for title in ("Critical", "Normal", "Tickets", "Deferred EPICs", "Deferred issues"):
        assert f"### {title}" in page
    assert "\n## Tickets" not in page and "\n## Critical" not in page  # a group is never a top-level heading


def test_markdown_hides_the_groups_that_are_empty_in_an_initiative(tmp_path):
    page = _markdown(tmp_path)
    other = page[page.index("## Other") : page.index("## General")]
    assert "### Normal" in other and "### Deferred issues" in other
    assert "### Critical" not in other and "### Tickets" not in other


def test_markdown_puts_each_epic_under_its_group_and_the_archived_ones_last(tmp_path):
    page = _markdown(tmp_path)
    init = page[page.index("## Init") : page.index("## Other")]
    assert init.index("### Critical") < init.index("`alpha`") < init.index("### Normal") < init.index("`beta`")
    assert init.index("`later`") < init.index("### Implemented EPICs") < init.index("`old`")
    assert "`gamma`" not in init


def test_markdown_lists_the_issues_in_their_group_and_loose_ones_under_general(tmp_path):
    page = _markdown(tmp_path)
    init = page[page.index("## Init") : page.index("## Other")]
    assert init.index("### Tickets") < init.index("- Fix it") < init.index("### Deferred")
    general = page[page.index("## General") : page.index("## Dependencies")]
    assert "### Tickets" in general and "- Fix it" in general and "| Wave |" not in general


def test_markdown_keeps_one_table_row_per_epic(tmp_path):
    doc = _grouped(tmp_path)
    page = roadmap.render(tmp_path, doc)
    ids = [e["id"] for init in doc["initiatives"] for e in init["epics"]]
    assert sorted(ids) == ["alpha", "beta", "gamma", "later", "old"]  # the fixture still holds them all
    for id_ in ids:  # no EPIC falls out of every group, none is listed twice
        assert page.count(f"| `{id_}` |") + page.count(f"[`{id_}`]") == 1, id_


def test_controls_are_hidden_until_the_script_runs(tmp_path):
    assert '<div class="bar" hidden>' in roadmap_page.render_html(_view(tmp_path, _grouped(tmp_path)))


def test_page_says_it_is_generated(tmp_path):
    assert "Generated by <code>make roadmap</code>" in _html(tmp_path)


def test_page_is_deterministic(tmp_path):
    assert _html(tmp_path) == _html(tmp_path)


# ---------- drift: the page is checked and written with the markdown page ----------


def test_main_writes_both_pages(tmp_path):
    repo = _repo(tmp_path)
    assert (repo / roadmap.PAGE).is_file() and (repo / roadmap.HTML_PAGE).is_file()
    assert roadmap.drift_errors(repo) == []


def test_missing_page_is_named_as_missing(tmp_path):
    repo = _repo(tmp_path)
    (repo / roadmap.HTML_PAGE).unlink()
    (error,) = roadmap.drift_errors(repo)
    assert f"{roadmap.HTML_PAGE} (missing)" in error and "make roadmap" in error
    assert roadmap.PAGE not in error


def test_stale_html_page_is_named(tmp_path):
    repo = _repo(tmp_path)
    (repo / "openspec/changes/alpha/tasks.md").write_text(_TASKS.replace("- [ ]", "- [x]"))
    (error,) = roadmap.drift_errors(repo)
    assert roadmap.PAGE in error and roadmap.HTML_PAGE in error


def test_a_source_error_writes_no_page(tmp_path):
    _change(tmp_path, "unlisted")
    _write_yaml(tmp_path, _doc(_epic("alpha")))
    assert roadmap.main(tmp_path) == 1
    assert not (tmp_path / roadmap.HTML_PAGE).exists()


def test_committed_html_page_is_fresh():
    assert roadmap.drift_errors(REPO) == []


# ---------- roadmap-status-label: deferred and waiting are not delivering ----------

_ONE_OPEN = "## 1. A\n\n- [x] 1.1 a\n\n## 2. B\n\n- [ ] 2.1 b\n"


def _deferred_doc(*epics):
    doc = _doc(*epics)
    doc["groups"].append({"id": "deferred-epics", "title": "Deferred EPICs", "kind": "epics"})
    return doc


def _row(view, id_):
    return next(e for e in view.epics if e.id == id_)


def test_a_deferred_epic_with_a_checked_task_reads_deferred_and_builds_nothing(tmp_path):
    _change(tmp_path, "park", tasks=_ONE_OPEN)
    row = _row(_view(tmp_path, _deferred_doc(_epic("park", group="deferred-epics"))), "park")
    assert row.position == "deferred, stage 2 of 2"
    assert [c.state for c in row.chips] == ["done", "wait"]


def test_an_epic_behind_an_unarchived_predecessor_reads_waiting(tmp_path):
    _change(tmp_path, "base", tasks="## 1. A\n\n- [ ] 1.1 a\n")
    _change(tmp_path, "next", tasks=_ONE_OPEN)
    row = _row(_view(tmp_path, _doc(_epic("base"), _epic("next", ["base"]))), "next")
    assert row.position == "waiting for base, stage 2 of 2"
    assert [c.state for c in row.chips] == ["done", "wait"]


def test_waiting_names_every_unarchived_predecessor_and_skips_archived_ones(tmp_path):
    _change(tmp_path, "done", tasks="## 1. A\n\n- [x] 1.1 a\n", archived="2026-01-02")
    _change(tmp_path, "b1", tasks="## 1. A\n\n- [ ] 1.1 a\n")
    _change(tmp_path, "b2", tasks="## 1. A\n\n- [ ] 1.1 a\n")
    _change(tmp_path, "next", tasks=_ONE_OPEN)
    doc = _doc(_epic("done"), _epic("b1"), _epic("b2"), _epic("next", ["done", "b1", "b2"]))
    assert _row(_view(tmp_path, doc), "next").position == "waiting for b1, b2, stage 2 of 2"


def test_an_epic_whose_predecessors_are_all_archived_still_reads_delivering(tmp_path):
    _change(tmp_path, "base", tasks="## 1. A\n\n- [x] 1.1 a\n", archived="2026-01-02")
    _change(tmp_path, "next", tasks=_ONE_OPEN)
    row = _row(_view(tmp_path, _doc(_epic("base"), _epic("next", ["base"]))), "next")
    assert (row.position, [c.state for c in row.chips]) == ("delivering stage 2 of 2", ["done", "build"])


def test_deferred_beats_waiting_and_archived_beats_deferred(tmp_path):
    _change(tmp_path, "base", tasks="## 1. A\n\n- [ ] 1.1 a\n")
    _change(tmp_path, "park", tasks=_ONE_OPEN)
    _change(tmp_path, "gone", tasks=_ONE_OPEN, archived="2026-01-02")
    doc = _deferred_doc(
        _epic("base"), _epic("park", ["base"], group="deferred-epics"), _epic("gone", ["base"], group="deferred-epics")
    )
    view = _view(tmp_path, doc)
    assert _row(view, "park").position == "deferred, stage 2 of 2"
    assert _row(view, "gone").position.startswith("archived")


def test_an_epic_with_no_checked_task_keeps_its_plain_position_even_when_deferred(tmp_path):
    _change(tmp_path, "park", design=True, tasks="## 1. A\n\n- [ ] 1.1 a\n", gate="run 1, 2026-12-01: 9.2/10 pass\n")
    row = _row(_view(tmp_path, _deferred_doc(_epic("park", group="deferred-epics"))), "park")
    assert row.position == "gated 9.2"


def test_the_markdown_page_and_gantt_do_not_mark_deferred_or_waiting_epics_active(tmp_path):
    _change(tmp_path, "base", tasks="## 1. A\n\n- [x] 1.1 a\n- [ ] 1.2 b\n")
    _change(tmp_path, "park", tasks=_ONE_OPEN)
    _change(tmp_path, "next", tasks=_ONE_OPEN)
    doc = _deferred_doc(_epic("base"), _epic("park", group="deferred-epics"), _epic("next", ["base"]))
    page = roadmap.render(tmp_path, doc, roadmap.changes(tmp_path))
    assert "| deferred, stage 2 of 2 |" in page and "| waiting for base, stage 2 of 2 |" in page
    assert "park · deferred, stage 2 of 2 :t" in page and "next · waiting for base, stage 2 of 2 :t" in page
    assert "base · delivering stage 1 of 1 :active" in page
