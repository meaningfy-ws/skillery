"""The portfolio facts adapters read the replayed fixture (epic-portfolio-review D-2, D-4, D-7, D-11)."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tests.config_resolver import environment

sys.path.insert(0, str(Path(__file__).parent.parent / "skills/epic-portfolio-review/scripts"))
sys.path.insert(0, str(Path(__file__).parent))

from test_portfolio_facts import git, replay_into, tree_digest  # noqa: E402

from portfolio.adapters.git import GitAdapter  # noqa: E402
from portfolio.adapters.roadmap import RoadmapAdapter  # noqa: E402
from portfolio.adapters.spine import SpineAdapter  # noqa: E402
from portfolio.models import Commit, Issue, Unavailable  # noqa: E402


@pytest.fixture(scope="module")
def repo(tmp_path_factory):
    folder = tmp_path_factory.mktemp("fixture")
    assert replay_into(folder).returncode == 0
    return folder / "repo"


# --- SpineAdapter ---


def test_changes_and_folders_without_proposal(repo):
    spine = SpineAdapter(repo)
    changes = spine.changes()
    assert changes == sorted(changes)
    assert {"evidence-scope", "orca-binding", "control-clean"} <= set(changes)
    assert "archive" not in changes
    assert "stage-sessions" not in changes
    assert spine.folders_without_proposal() == ["stage-sessions"]


def test_ticks_count_numbered_sections_only(repo, tmp_path):
    ticks = SpineAdapter(repo).ticks("evidence-scope")
    assert ticks["1.5"] is True
    assert ticks["2.1"] is False
    folder = tmp_path / "openspec/changes/c"
    folder.mkdir(parents=True)
    (folder / "proposal.md").write_text("# c\n")
    (folder / "tasks.md").write_text(
        "## 1. S\n\n- [x] 1.1 a\n- [ ] 1.2 b\n- [x] 1.3a c\n- [ ] 1.3b d\n\n"
        "## Open todos\n\n- [x] OQ-1 c\n"
    )
    assert SpineAdapter(tmp_path).ticks("c") == {
        "1.1": True,
        "1.2": False,
        "1.3a": True,
        "1.3b": False,
    }
    (folder / "tasks.md").unlink()
    assert SpineAdapter(tmp_path).ticks("c") == {}


def test_last_run_line_has_its_file_and_line(repo, tmp_path):
    spine = SpineAdapter(repo)
    line = spine.last_run_line("evidence-scope")
    assert line.path == "openspec/changes/evidence-scope/evidence/clarity-gate.md"
    assert line.number == 13
    assert line.text.startswith("run 3, 2026-12-12, 9.1/10, pass")
    assert spine.last_run_line("nonexistent") is None


def test_header_is_the_lines_before_the_first_section(repo):
    lines = SpineAdapter(repo).header("control-clean")
    assert lines
    assert lines[0].where == "openspec/changes/control-clean/proposal.md:1"
    assert all(not line.text.startswith("## ") for line in lines)
    assert any("PLAN gated" in line.text for line in lines)


def test_handover_next_and_recommendation_lines(repo):
    spine = SpineAdapter(repo)
    assert [line.text for line in spine.handover_next("control-clean") if line.text] == ["Task 1.1"]
    found = spine.recommendation_lines("orca-binding")
    assert found
    assert all("by recommendation" in line.text.lower() for line in found)


def test_scope_text_reads_the_four_files(repo):
    paths = {line.path for line in SpineAdapter(repo).scope_text("evidence-scope")}
    assert paths == {
        f"openspec/changes/evidence-scope/{n}.md"
        for n in ("proposal", "design", "tasks", "handover")
    }


def test_archive_and_name_lists(repo):
    spine = SpineAdapter(repo)
    assert ("ui-testing-skill", "2026-11-22") in spine.archived()
    assert "epic-planning" in spine.skill_names()
    assert "epic-planner" in spine.agent_names()
    assert "navigator" in spine.mod_names()


def test_spine_reads_change_no_byte(repo):
    before = tree_digest(repo)
    spine = SpineAdapter(repo)
    for change in spine.changes():
        spine.header(change), spine.ticks(change), spine.last_run_line(change)
        spine.recommendation_lines(change), spine.scope_text(change), spine.handover_next(change)
    (
        spine.folders_without_proposal(),
        spine.archived(),
        spine.skill_names(),
        spine.agent_names(),
        spine.mod_names(),
    )
    assert tree_digest(repo) == before


# --- GitAdapter ---


def commit_by_subject(repo, subject):
    return git(repo, "log", "-1", "--format=%H", "--grep", subject)


def test_shaped_and_last_touch_follow_the_history(repo):
    history = GitAdapter(repo)
    assert history.shaped("evidence-scope") == "2026-12-12"
    assert history.last_touch("evidence-scope") == "2026-12-16"
    assert history.shaped("nonexistent") is None
    assert history.last_touch("nonexistent") is None


def test_shaped_survives_a_git_mv(tmp_path):
    def run(*args, date="2026-01-02T10:00:00+00:00"):
        env = {**environment(), "GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date}
        return subprocess.run(
            ["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@invalid", *args],
            check=True,
            capture_output=True,
            text=True,
            env=env,
        )

    run("init", "-q")
    old = tmp_path / "openspec/changes/old"
    old.mkdir(parents=True)
    (old / "proposal.md").write_text(
        "# EPIC: new idea\n\nSome text of the proposal, long enough to be followed.\n"
    )
    run("add", "-A")
    run("commit", "-qm", "docs: shape old")
    (tmp_path / "openspec/changes/new").mkdir()
    run("mv", "openspec/changes/old/proposal.md", "openspec/changes/new/proposal.md")
    run("commit", "-qm", "docs: rename old", date="2026-03-04T10:00:00+00:00")
    assert GitAdapter(tmp_path).shaped("new") == "2026-01-02"
    assert GitAdapter(tmp_path).last_touch("new") == "2026-03-04"


def test_trace_commits_carry_their_first_outside_path(repo):
    history = GitAdapter(repo)
    commits = history.trace_commits("roadmap-status-label")
    assert commits == [
        Commit(commit_by_subject(repo, "label deferred and waiting")[:8], "tools/roadmap/derive.py")
    ]
    assert history.trace_commits("control-clean") == []
    assert [c.path for c in history.trace_commits("hook-driven-sessions")] == [
        "docs/environment/navigator.md"
    ]


def test_trace_count_is_commits_with_a_trace_line(repo):
    traced, total = GitAdapter(repo).trace_count()
    assert total == int(git(repo, "rev-list", "--count", "HEAD"))
    assert 2 <= traced < total


def test_deleted_lines_of_a_path_after_the_ticket(repo):
    history = GitAdapter(repo)
    deleted = history.deleted_lines("docs/environment/navigator.md", "navigator-doc-stage-merge")
    hook = commit_by_subject(repo, "bind the Orca bot")[:8]
    assert any(d.hash == hook and "offers no fresh session" in d.line for d in deleted)
    assert history.deleted_lines("docs/environment/navigator.md", "no-such-ticket") == []


def test_roadmap_issues_come_back_as_models_and_the_file_is_not_written(repo):
    before = tree_digest(repo)
    issues = RoadmapAdapter(repo).issues()
    assert [i.id for i in issues] == [
        "navigator-doc-stage-merge",
        "changelog-session-highlight",
        "stage-sessions-deviations-leftover",
        "epic-delivery-docs-review-set",
    ]
    assert issues[0] == Issue(
        "navigator-doc-stage-merge",
        "`docs/environment/navigator.md` still says a stage "
        "merge offers no fresh session (the code does).",
    )
    assert tree_digest(repo) == before


def test_roadmap_position_is_derived_and_labelled(repo, roadmap_site, monkeypatch):
    monkeypatch.syspath_prepend(str(roadmap_site))
    assert RoadmapAdapter(repo).position("control-clean") == "gated 9.2 (no group or predecessor)"


# --- what a missing capability raises (D-8, INV-4) ---


def test_no_roadmap_file_is_unavailable(tmp_path):
    with pytest.raises(Unavailable, match="roadmap.yaml"):
        RoadmapAdapter(tmp_path).issues()


def test_a_hidden_yaml_reader_is_unavailable(repo, monkeypatch):
    monkeypatch.setitem(sys.modules, "yaml", None)  # an import of yaml raises ImportError
    with pytest.raises(Unavailable, match="yaml"):
        RoadmapAdapter(repo).issues()


def test_a_hidden_roadmap_package_is_unavailable(repo, monkeypatch):
    monkeypatch.setitem(sys.modules, "skillery_roadmap", None)
    with pytest.raises(Unavailable, match="skillery_roadmap"):
        RoadmapAdapter(repo).position("control-clean")


def without_git(repo, target):
    shutil.copytree(repo, target, ignore=shutil.ignore_patterns(".git"))
    return target


def test_a_copy_without_git_is_unavailable(repo, tmp_path):
    with pytest.raises(Unavailable, match="no git repository"):
        GitAdapter(without_git(repo, tmp_path / "copy")).shaped("control-clean")


def test_a_copy_inside_another_repository_is_unavailable(repo, tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path / "outer")], check=True)
    with pytest.raises(Unavailable, match="another git repository") as info:
        GitAdapter(without_git(repo, tmp_path / "outer" / "inner")).trace_count()
    assert str(tmp_path) not in info.value.reason  # no absolute path in a reason (D-2)


def test_a_repository_without_a_commit_and_no_git_binary_are_unavailable(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    with pytest.raises(Unavailable, match="no commit"):
        GitAdapter(tmp_path).last_touch("x")
    monkeypatch.setenv("PATH", "")
    with pytest.raises(Unavailable, match="not installed"):
        GitAdapter(tmp_path).shaped("x")


def test_git_reads_change_no_byte(repo):
    before = tree_digest(repo)
    history = GitAdapter(repo)
    (
        history.shaped("evidence-scope"),
        history.last_touch("evidence-scope"),
        history.trace_commits("hook-driven-sessions"),
    )
    history.trace_count(), history.deleted_lines("CHANGELOG.md", "changelog-session-highlight")
    assert tree_digest(repo) == before
