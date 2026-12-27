"""The contract suites of the three `portfolio` ports (own-code-shipped-scripts D-6, INV-4).

One plain class per port of `portfolio/ports.py`. A test class inherits a suite and overrides its
fixtures with one implementation; the suite then holds that implementation to what the port's
comments promise. No test here is collected by itself: the classes do not start with `Test`.
"""

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "skills/epic-portfolio-review/scripts"))

from portfolio.models import Commit, Deletion, Issue, Line, Unavailable

DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
TASK_ID = re.compile(r"\d+\.\d+[a-z]?")
SCOPE_FILES = ("proposal.md", "design.md", "tasks.md", "handover.md")


def is_list_of(kind, value):
    return isinstance(value, list) and all(isinstance(item, kind) for item in value)


class SpineReaderContract:
    """`SpineReader`. The port names no exception of its own: a spine file that is absent reads as
    empty, so the suite has no test of `Unavailable` (delivery decision D-18)."""

    @pytest.fixture
    def spine(self):
        """A reader whose every method has something to return."""
        raise NotImplementedError

    @pytest.fixture
    def change(self, spine):
        """An open change of `spine` with a header, tasks, a gate log and a hand-over."""
        raise NotImplementedError

    def test_changes_returns_a_list_of_ids(self, spine):
        found = spine.changes()
        assert is_list_of(str, found)
        assert found

    def test_changes_are_sorted(self, spine):
        found = spine.changes()
        assert found == sorted(found)

    def test_header_returns_a_list_of_lines(self, spine, change):
        found = spine.header(change)
        assert is_list_of(Line, found)
        assert found

    def test_header_stops_before_the_first_section_and_drops_blanks(self, spine, change):
        for line in spine.header(change):
            assert line.path.endswith("proposal.md")
            assert not line.text.startswith("## ")
            assert line.text.strip()

    def test_ticks_returns_a_mapping_of_task_id_to_ticked(self, spine, change):
        found = spine.ticks(change)
        assert isinstance(found, dict)
        assert found
        assert all(isinstance(task, str) for task in found)
        assert all(isinstance(ticked, bool) for ticked in found.values())

    def test_ticks_are_keyed_by_task_id(self, spine, change):
        assert all(TASK_ID.fullmatch(task) for task in spine.ticks(change))

    def test_last_run_line_returns_a_line(self, spine, change):
        assert isinstance(spine.last_run_line(change), Line)

    def test_last_run_line_of_an_unknown_change_is_none(self, spine):
        assert spine.last_run_line("no-such-change") is None

    def test_recommendation_lines_returns_a_list_of_lines(self, spine, change):
        found = spine.recommendation_lines(change)
        assert is_list_of(Line, found)
        assert found

    def test_recommendation_lines_say_by_recommendation(self, spine, change):
        assert all(
            "by recommendation" in line.text.lower() for line in spine.recommendation_lines(change)
        )

    def test_scope_text_returns_a_list_of_lines(self, spine, change):
        found = spine.scope_text(change)
        assert is_list_of(Line, found)
        assert found

    def test_scope_text_reads_the_four_files_only(self, spine, change):
        assert all(line.path.endswith(SCOPE_FILES) for line in spine.scope_text(change))

    def test_handover_next_returns_a_list_of_lines(self, spine, change):
        found = spine.handover_next(change)
        assert is_list_of(Line, found)
        assert found

    def test_handover_next_reads_the_hand_over(self, spine, change):
        assert all(line.path.endswith("handover.md") for line in spine.handover_next(change))

    def test_folders_without_proposal_returns_a_list_of_names(self, spine):
        found = spine.folders_without_proposal()
        assert is_list_of(str, found)
        assert found

    def test_archived_returns_a_list_of_pairs(self, spine):
        found = spine.archived()
        assert is_list_of(tuple, found)
        assert found
        assert all(len(pair) == 2 and is_list_of(str, list(pair)) for pair in found)

    def test_archived_pairs_are_id_then_date(self, spine):
        for name, date in spine.archived():
            assert DATE.fullmatch(date)
            assert not DATE.match(name)

    def test_skill_names_returns_a_list_of_names(self, spine):
        found = spine.skill_names()
        assert is_list_of(str, found)
        assert found

    def test_agent_names_returns_a_list_of_names(self, spine):
        found = spine.agent_names()
        assert is_list_of(str, found)
        assert found

    def test_mod_names_returns_a_list_of_names(self, spine):
        assert is_list_of(str, spine.mod_names())


class GitHistoryContract:
    """`GitHistory`."""

    @pytest.fixture
    def history(self):
        """A history with a shaped change, a trace commit and a deleted line."""
        raise NotImplementedError

    @pytest.fixture
    def change(self):
        """A change of `history` that has a shaped date and a trace commit."""
        raise NotImplementedError

    @pytest.fixture
    def ticket(self):
        """(path, issue id): a path of which `history` deleted a line after the issue was added."""
        raise NotImplementedError

    @pytest.fixture
    def broken_history(self):
        """A history whose capability is missing."""
        raise NotImplementedError

    def test_shaped_returns_a_date(self, history, change):
        found = history.shaped(change)
        assert isinstance(found, str)
        assert DATE.fullmatch(found)

    def test_shaped_of_an_unknown_change_is_none(self, history):
        assert history.shaped("no-such-change") is None

    def test_last_touch_returns_a_date(self, history, change):
        found = history.last_touch(change)
        assert isinstance(found, str)
        assert DATE.fullmatch(found)

    def test_trace_commits_returns_a_list_of_commits(self, history, change):
        found = history.trace_commits(change)
        assert is_list_of(Commit, found)
        assert found

    def test_trace_commits_carry_a_path_outside_openspec(self, history, change):
        for commit in history.trace_commits(change):
            assert commit.path
            assert not commit.path.startswith("openspec/")

    def test_trace_count_returns_a_pair_of_counts(self, history):
        found = history.trace_count()
        assert isinstance(found, tuple)
        assert len(found) == 2
        assert all(type(count) is int for count in found)

    def test_trace_count_is_traced_then_all(self, history):
        traced, total = history.trace_count()
        assert 0 <= traced <= total

    def test_deleted_lines_returns_a_list_of_deletions(self, history, ticket):
        found = history.deleted_lines(*ticket)
        assert is_list_of(Deletion, found)
        assert found

    def test_deleted_lines_of_an_unknown_issue_is_empty(self, history, ticket):
        assert history.deleted_lines(ticket[0], "no-such-issue") == []

    def test_a_missing_capability_raises_unavailable(self, broken_history, change, ticket):
        calls = (
            lambda: broken_history.shaped(change),
            lambda: broken_history.last_touch(change),
            lambda: broken_history.trace_commits(change),
            broken_history.trace_count,
            lambda: broken_history.deleted_lines(*ticket),
        )
        for call in calls:
            with pytest.raises(Unavailable):
                call()


class RoadmapReaderContract:
    """`RoadmapReader`."""

    @pytest.fixture
    def roadmap(self):
        """A roadmap with at least one issue and a position for `change`."""
        raise NotImplementedError

    @pytest.fixture
    def change(self):
        raise NotImplementedError

    @pytest.fixture
    def broken_roadmap(self):
        """A roadmap whose capabilities are missing."""
        raise NotImplementedError

    def test_issues_returns_a_list_of_issues(self, roadmap):
        found = roadmap.issues()
        assert is_list_of(Issue, found)
        assert found

    def test_position_returns_text(self, roadmap, change):
        found = roadmap.position(change)
        assert isinstance(found, str)
        assert found

    def test_a_missing_capability_raises_unavailable(self, broken_roadmap, change):
        with pytest.raises(Unavailable):
            broken_roadmap.issues()
        with pytest.raises(Unavailable):
            broken_roadmap.position(change)
