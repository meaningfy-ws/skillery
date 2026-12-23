"""The HTML roadmap page (docs/development/roadmap.html): stages, view, presentation, drift.

Derived from openspec/roadmap.yaml and the change folders only, like the markdown page (INV-1,
INV-2, INV-6 of the roadmap-spine change): no typed state, same tree gives the same bytes.
"""

import re
from dataclasses import replace
from html import unescape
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
    assert 'title="• a &lt;script&gt;x&lt;/script&gt; &amp; code"' in page  # the notes are a tooltip: plain text


def test_page_escapes_stage_titles_ids_branches_and_appetites(tmp_path):
    _change(tmp_path, "alpha", proposal="# P\n\n## Appetite\n\n**LARGE.** x\n", tasks="## 1. <b>bold</b> & more\n\n- [ ] 1.1 a\n")
    doc = _doc(_epic("alpha"), branch="<i>b</i>")
    doc["initiatives"][0]["title"] = "<u>T</u>"
    page = roadmap_page.render_html(_view(tmp_path, doc))
    assert "&lt;b&gt;bold&lt;/b&gt; &amp; more" in page
    assert "&lt;i&gt;b&lt;/i&gt;" in page and "&lt;u&gt;T&lt;/u&gt;" in page
    for raw in ("<b>bold</b>", "<i>b</i>", "<u>T</u>"):
        assert raw not in page


# literals copied from openspec/changes/roadmap-dates/evidence/spike.md#library, not from page.py
_MERMAID_URL = "https://cdn.jsdelivr.net/npm/mermaid@11.17.2/dist/mermaid.min.js"
_MERMAID_SRI = "sha384-EOXBFmc3gx5mb+vn0vPvvGqACToJD24hhacX5Yx+8NUUQrHIle/Qi5Bg9o3zKwW2"


def test_the_only_external_resource_is_the_pinned_mermaid_script_before_the_pages_own(tmp_path):
    page = _html(tmp_path)
    tag = f'<script src="{_MERMAID_URL}" integrity="{_MERMAID_SRI}" crossorigin="anonymous"></script>'
    assert re.findall(r'<(?:script|link|img|iframe)\b[^>]*?\b(?:src|href)="([^"]*)"', page) == [_MERMAID_URL]
    assert page.count(tag) == 1
    assert page.index(tag) < page.index("<script>\n")
    assert "http://" not in page and "https://" not in page.replace(_MERMAID_URL, "")
    assert "<link" not in page and "@import" not in page and "url(" not in page


def test_the_script_calls_mermaid_only_when_it_loaded_and_sets_the_options():
    script = roadmap_page.JS_PATH.read_text(encoding="utf-8")
    assert script.count("mermaid.initialize") == 1
    assert script.index("if (window.mermaid)") < script.index("mermaid.initialize")
    for option in (
        "startOnLoad: true",
        "flowchart: { useMaxWidth: false }",
        "gantt: { leftPadding: 240, useWidth: 1200, useMaxWidth: false }",
    ):
        assert option in script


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


def test_initiative_notes_are_a_tooltip_on_its_heading_and_the_branch_sits_before_its_groups(tmp_path):
    doc = _grouped(tmp_path)
    doc["initiatives"][0].update(notes=["a note", "b `note`"], branch="feature/x")
    page = roadmap_page.render_html(_view(tmp_path, doc))
    assert '<summary title="• a note\n• b note">Init' in page
    assert page.index("<summary title") < page.index("feature/x") < page.index("<summary>Notes")
    fold = (
        '<details class="grp notes-fold"><summary>Notes</summary>'
        "<ul class=notes><li>a note</li><li>b <code>note</code></li></ul></details>"  # closed: a touch screen has no hover
    )
    assert page.count(fold) == 1
    assert page.index(fold) < page.index("<summary>Critical")


def test_an_initiative_without_notes_has_no_notes_fold(tmp_path):
    assert "notes-fold" not in _html(tmp_path)


@pytest.mark.parametrize("repository", ["owner/name", None], ids=["with-link", "without-link"])
def test_the_epic_cell_shows_the_branch_after_what_it_waits_for(tmp_path, repository):
    _change(tmp_path, "old", archived="2026-01-02")
    doc = _doc(_epic("alpha", ["old"]), _epic("old"))
    if repository:
        doc["repository"] = repository
    page = _html(tmp_path, doc)

    branch = "<code>feature/alpha</code>"
    if repository:
        branch = f'<a href="https://github.com/owner/name/pulls?q=is%3Apr+head%3Afeature%2Falpha">{branch}</a>'
    assert f"<small>after old</small><small>{branch}</small>" in page
    assert "feature/old" not in page  # archived: no branch


def test_the_branch_is_escaped(tmp_path):
    row = replace(_view(tmp_path, _doc(_epic("alpha"))).epics[0], branch="<i>b</i>", branch_href='x"y')
    cell = roadmap_page._epic_cell(row)
    assert '<small><a href="x&quot;y"><code>&lt;i&gt;b&lt;/i&gt;</code></a></small>' in cell


def test_a_narrow_window_keeps_the_summary():
    css = roadmap_page.CSS_PATH.read_text(encoding="utf-8")
    narrow = css[css.index("@media (max-width:700px)") :]
    assert ".ep p" not in narrow and ".chip small{display:none}" in narrow


def test_page_has_the_controls_at_the_top_and_again_at_the_bottom(tmp_path):
    page = roadmap_page.render_html(_view(tmp_path, _grouped(tmp_path)))
    assert page.count('class="tall"') == 2 and page.count('class="tnone"') == 2
    assert page.count("Expand all groups") == 2 and page.count("Collapse all groups") == 2
    assert 'id="tall"' not in page and 'id="tnone"' not in page  # an id may occur once
    assert page.index('class="bar"') < page.index("<summary") < page.rindex('class="bar"')
    assert "tpast" not in page and "hide-past" not in page


def test_page_puts_the_reading_key_above_the_groups(tmp_path):
    page = roadmap_page.render_html(_view(tmp_path, _grouped(tmp_path)))
    assert page.count('class="key"') == 1
    assert page.index('class="key"') < page.index("<summary")


def test_group_heading_shows_the_percentage_of_stages_done(tmp_path):
    page = roadmap_page.render_html(_view(tmp_path, _grouped(tmp_path)))
    assert '<b class="pct">' in page
    critical = page[page.index("<summary>Critical") : page.index("<summary>Normal")]
    assert '1 EPIC · 1/3 stages done · <b class="pct">33%</b>' in critical
    other = page[page.index("<summary>Other") : page.index("<summary>General")]
    assert '1 EPIC · 0/0 stages done</span>' in other  # no stages, no percentage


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


# ---------- the page names the repository ----------


def _titled(tmp_path, **top):
    _change(tmp_path, "alpha", tasks=_TASKS)
    doc = _doc(_epic("alpha"))
    doc.update(top)
    return roadmap_page.render_html(_view(tmp_path, doc))


def test_title_and_heading_name_the_repository_after_the_slash(tmp_path):
    page = _titled(tmp_path, repository="acme/widget")
    assert "<title>widget roadmap</title>" in page and "<h1>widget roadmap</h1>" in page


@pytest.mark.parametrize("repository, name", [("widget", "widget"), ("a/b/widget", "widget"), ("o/x&y", "x&amp;y")])
def test_title_without_a_slash_uses_the_whole_value_and_escapes(tmp_path, repository, name):
    page = _titled(tmp_path, repository=repository)
    assert f"<title>{name} roadmap</title>" in page and f"<h1>{name} roadmap</h1>" in page


def test_title_falls_back_to_roadmap_without_a_repository(tmp_path):
    page = _titled(tmp_path)
    assert "<title>roadmap</title>" in page and "<h1>roadmap</h1>" in page
    assert "skillery" not in page


# ---------- the derived branch (D-5) ----------


@pytest.mark.parametrize("repository", ["owner/name", None], ids=["with-repository", "without"])
def test_an_epic_row_derives_its_branch_until_it_is_archived(tmp_path, repository):
    _change(tmp_path, "alpha", tasks=_TASKS)
    _change(tmp_path, "old", archived="2026-01-02")
    doc = _doc(_epic("alpha"), _epic("cand"), _epic("old"))
    if repository:
        doc["repository"] = repository
    view = _view(tmp_path, doc)

    pulls = "https://github.com/owner/name/pulls?q=is%3Apr+head%3Afeature%2F"
    for id_ in ("alpha", "cand"):  # open and candidate
        row = _row(view, id_)
        assert (row.branch, row.branch_href) == (f"feature/{id_}", pulls + id_ if repository else None)
    assert (_row(view, "old").branch, _row(view, "old").branch_href) == (None, None)


# ---------- the diagrams (D-3) ----------

_DRAWN_BY = "Shown as text? The page loads Mermaid from the network to draw it."
_GANTT_SAYS = (
    "Bars show order and size, not time. A bar is as long as its appetite (TINY 1, SMALL 2, MEDIUM 3, "
    "LARGE 5, VERY LARGE 8, HUGE 13, none 1) plus its number of stages."
)


def _diagram_texts(page):
    """The Mermaid texts of the page as the browser hands them over: graph first, then Gantt."""
    return [unescape(text) for text in re.findall(r'<pre class="mermaid">(.*?)</pre>', page, re.S)]


@pytest.mark.parametrize("loose", [True, False], ids=["with-general", "without-general"])
def test_the_diagrams_are_two_open_folds_between_the_last_section_and_the_log(tmp_path, loose):
    doc = _grouped(tmp_path)
    if not loose:
        doc["issues"] = [i for i in doc["issues"] if i["id"] != "loose"]
    page = roadmap_page.render_html(_view(tmp_path, doc))
    last = "<summary>General" if loose else "<summary>Other"
    assert page.count('<details class="grp diagram" open>') == 2
    assert page.index(last) < page.index("<summary>Dependencies") < page.index("<summary>Gantt")
    assert page.index("<summary>Gantt") < page.index("<summary>Archive log")
    graph, gantt = _diagram_texts(page)
    assert graph.startswith("flowchart LR\n") and gantt.startswith("gantt\n")


def test_each_diagram_says_above_its_text_what_it_shows(tmp_path):
    page = _html(tmp_path)
    graph = page[page.index("<summary>Dependencies") : page.index("<summary>Gantt")]
    gantt = page[page.index("<summary>Gantt") :]
    assert graph.index(_DRAWN_BY) < graph.index("<pre")
    assert gantt.index(_GANTT_SAYS) < gantt.index(_DRAWN_BY) < gantt.index("<pre")
    assert _GANTT_SAYS not in graph


def test_the_diagram_text_is_escaped(tmp_path):
    doc = _doc(_epic("alpha"))
    doc["initiatives"][0]["title"] = "</pre><u>T</u> & co"
    page = roadmap_page.render_html(_view(tmp_path, doc))
    graph, gantt = _diagram_texts(page)
    assert "</pre><u>T</u> & co" in graph and "  section </pre><u>T</u> & co" in gantt
    assert "<u>T</u>" not in page


def test_page_without_epics_has_no_diagram(tmp_path):
    page = roadmap_page.render_html(_view(tmp_path, _doc(issues=[_issue("loose")])))
    assert 'class="mermaid"' not in page and "Dependencies" not in page and "<summary>Gantt" not in page


@pytest.mark.parametrize("path", ["create", "update", "replace", "delete", "bulk", "internal"])
def test_every_epic_once(tmp_path, path):
    """INV-5: every EPIC of the yaml has one table row, one graph node and one bar."""
    doc = _grouped(tmp_path)
    epics = doc["initiatives"][0]["epics"]
    if path == "create":
        epics.append(_epic("added"))
    elif path == "update":
        epics[2]["group"] = "deferred-epics"
    elif path == "replace":
        epics[2]["id"] = "renamed"
    elif path == "delete":
        del epics[2]
    elif path == "bulk":
        for id_ in ("beta", "later"):
            _change(tmp_path, id_, tasks="## 1. A\n\n- [x] 1.1 a\n", archived="2026-02-02")
    else:  # the move to the implemented group
        _change(tmp_path, "gamma", tasks="## 1. A\n\n- [x] 1.1 a\n", archived="2026-03-03")

    page = roadmap_page.render_html(_view(tmp_path, doc))

    graph, gantt = _diagram_texts(page)
    ids = [e["id"] for init in doc["initiatives"] for e in init["epics"]]
    assert page.count('<th scope="row" class="ep">') == graph.count("<br/>") == gantt.count(" · ") == len(ids)
    for id_ in ids:
        assert len(re.findall(rf"<b>(?:<a [^>]*>)?{id_}(?:</a>)?</b>", page)) == 1, id_
        assert graph.count(f'["{id_}<br/>') == 1, id_
        assert gantt.count(f"  {id_} · ") == 1, id_
