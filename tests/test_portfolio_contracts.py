"""Each `portfolio` port's implementations pass that port's contract suite (own-code-shipped-scripts
D-6, INV-4): the real adapter on the replayed fixture, and the fake the service tests use."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "skills/epic-portfolio-review/scripts"))
sys.path.insert(0, str(Path(__file__).parent))

import test_portfolio_adapters
from portfolio.adapters.git import GitAdapter
from portfolio.adapters.roadmap import RoadmapAdapter
from portfolio.adapters.spine import SpineAdapter
from portfolio.models import Commit, Deletion, Issue, Line
from portfolio_contracts import GitHistoryContract, RoadmapReaderContract, SpineReaderContract
from test_portfolio_services import FakeHistory, FakeRoadmap, FakeSpine

# The replayed repository of the adapter tests, built once for this module by their own fixture.
repo = test_portfolio_adapters.repo

TICKET = ("docs/environment/navigator.md", "navigator-doc-stage-merge")


# --- SpineReader ---


class TestSpineAdapter(SpineReaderContract):
    @pytest.fixture
    def spine(self, repo):
        return SpineAdapter(repo)

    @pytest.fixture
    def change(self):
        return "orca-binding"


class TestFakeSpine(SpineReaderContract):
    @pytest.fixture
    def spine(self):
        return FakeSpine(
            archive=[("old-change", "2026-11-22")],
            names=["a-skill"],
            agents=["an-agent"],
            folders=["no-proposal"],
            a={
                "ticks": {"1.1": True, "1.2": False},
                "last_run": Line(
                    "a/evidence/clarity-gate.md", 3, "run 1, 2026-12-01, 9.0/10, pass"
                ),
                "recommended": [Line("a/design.md", 4, "decided by recommendation")],
                "scope": [
                    Line("a/proposal.md", 1, "# EPIC: a"),
                    Line("a/tasks.md", 2, "- [x] 1.1"),
                ],
                "next": [Line("a/handover.md", 9, "Task 1.2")],
            },
        )

    @pytest.fixture
    def change(self):
        return "a"


class _WrongKindSpine:
    def changes(self):
        return ("a", "b")  # a tuple where the port promises a list


@pytest.mark.xfail(strict=True, raises=AssertionError)
def test_the_spine_suite_fails_a_reader_that_returns_the_wrong_kind():
    SpineReaderContract().test_changes_returns_a_list_of_ids(_WrongKindSpine())


# --- GitHistory ---


class TestGitAdapter(GitHistoryContract):
    @pytest.fixture
    def history(self, repo):
        return GitAdapter(repo)

    @pytest.fixture
    def change(self):
        return "roadmap-status-label"

    @pytest.fixture
    def ticket(self):
        return TICKET

    @pytest.fixture
    def broken_history(self, repo, tmp_path):
        return GitAdapter(test_portfolio_adapters.without_git(repo, tmp_path / "copy"))


class TestFakeHistory(GitHistoryContract):
    @pytest.fixture
    def history(self):
        return FakeHistory(
            shaped={"a": "2026-12-01"},
            trace={"a": [Commit("0a1b2c3d", "tools/a.py")]},
            deleted={TICKET: [Deletion("0a1b2c3d", "a deleted line")]},
        )

    @pytest.fixture
    def change(self):
        return "a"

    @pytest.fixture
    def ticket(self):
        return TICKET

    @pytest.fixture
    def broken_history(self):
        return FakeHistory(broken="no git repository")


class _WrongKindHistory:
    def trace_count(self):
        return [4, 26]  # a list where the port promises a tuple


@pytest.mark.xfail(strict=True, raises=AssertionError)
def test_the_history_suite_fails_a_history_that_returns_the_wrong_kind():
    GitHistoryContract().test_trace_count_returns_a_pair_of_counts(_WrongKindHistory())


# --- RoadmapReader ---


class TestRoadmapAdapter(RoadmapReaderContract):
    @pytest.fixture
    def roadmap(self, repo, roadmap_site, monkeypatch):
        monkeypatch.syspath_prepend(str(roadmap_site))
        return RoadmapAdapter(repo)

    @pytest.fixture
    def change(self):
        return "control-clean"

    @pytest.fixture
    def broken_roadmap(self, tmp_path, monkeypatch):
        monkeypatch.setitem(sys.modules, "skillery_roadmap", None)  # its import raises ImportError
        return RoadmapAdapter(tmp_path)  # a folder with no openspec/roadmap.yaml


class TestFakeRoadmap(RoadmapReaderContract):
    @pytest.fixture
    def roadmap(self):
        return FakeRoadmap(issues=[Issue("a-ticket", "a title")])

    @pytest.fixture
    def change(self):
        return "a"

    @pytest.fixture
    def broken_roadmap(self):
        return FakeRoadmap(no_issues="no openspec/roadmap.yaml", no_position="no position")


class _WrongKindRoadmap:
    def issues(self):
        return [{"id": "a-ticket", "title": "a title"}]  # mappings where the port promises Issues


@pytest.mark.xfail(strict=True, raises=AssertionError)
def test_the_roadmap_suite_fails_a_reader_that_returns_the_wrong_kind():
    RoadmapReaderContract().test_issues_returns_a_list_of_issues(_WrongKindRoadmap())
