"""The HTML roadmap page (docs/development/roadmap.html): stages, view, presentation, drift.

Derived from openspec/roadmap.yaml and the change folders only, like the markdown page (INV-1,
INV-2, INV-6 of the roadmap-spine change): no typed state, same tree gives the same bytes.
"""

from pathlib import Path

import pytest

from tests.test_roadmap import _change, _doc, _epic, _pos, _repo, _write_yaml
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


def _past_html(tmp_path):
    _change(tmp_path, "old", tasks="## 1. A\n\n- [x] 1.1 a\n", archived="2026-01-02")
    _change(tmp_path, "alpha", tasks=_TASKS)
    return roadmap_page.render_html(_view(tmp_path, _doc(_epic("old"), _epic("alpha"))))


def test_page_has_the_three_controls(tmp_path):
    page = _past_html(tmp_path)
    assert 'id="tpast"' in page and "Show past EPICs (1)" in page
    assert 'id="tall"' in page and "Expand all groups" in page
    assert 'id="tnone"' in page and "Collapse all groups" in page


def test_controls_are_hidden_until_the_script_runs(tmp_path):
    assert '<div class="bar" hidden>' in _past_html(tmp_path)


def test_only_archived_epics_are_past(tmp_path):
    page = _past_html(tmp_path)
    assert page.count('<tr class="past">') == 1
    assert page.index('<tr class="past">') < page.index("alpha") < page.index("</table>")


def test_every_group_is_open_without_the_script(tmp_path):
    assert '<details class="grp" open>' in _past_html(tmp_path)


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
