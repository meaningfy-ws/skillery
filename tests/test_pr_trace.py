"""INV-5: a PR touching a change folder names it in its body (design.md D-9)."""

import json
import subprocess

from tests.config_resolver import environment
from tools import pr_trace
from tools.pr_trace import missing_traces


def test_new_folder_named():
    assert missing_traces(["openspec/changes/foo/proposal.md"], "Trace: openspec/changes/foo") == []


def test_new_folder_unnamed():
    assert missing_traces(["openspec/changes/foo/proposal.md"], "no trace") == ["foo"]


def test_edited_folder_unnamed():
    assert missing_traces(["openspec/changes/foo/tasks.md"], "") == ["foo"]


def test_archive_move_counts_as_its_id():
    paths = ["openspec/changes/archive/2026-12-15-foo/tasks.md"]
    assert missing_traces(paths, "x") == ["2026-12-15-foo"]
    assert missing_traces(paths, "see openspec/changes/2026-12-15-foo") == []


def test_an_archived_folder_named_by_its_real_path():
    """A note archived in its own pull request: the body links the path the reader can open."""
    paths = ["openspec/changes/archive/2026-12-15-foo/proposal.md"]
    assert missing_traces(paths, "Note: openspec/changes/archive/2026-12-15-foo/proposal.md") == []
    assert missing_traces(paths, "openspec/changes/archive/2026-12-15-foo-bar") == [
        "2026-12-15-foo"
    ]


def test_two_folders_one_unnamed():
    paths = ["openspec/changes/a/x.md", "openspec/changes/b/y.md", "openspec/changes/b/z.md"]
    assert missing_traces(paths, "openspec/changes/a") == ["b"]


def test_no_folder_touched():
    assert missing_traces(["skills/x/SKILL.md", "openspec/specs/a/spec.md"], "") == []


def test_name_only_in_code_span_counts():
    assert missing_traces(["openspec/changes/foo/a.md"], "Trace: `openspec/changes/foo`") == []


def test_prefix_of_longer_id_does_not_count():
    assert missing_traces(["openspec/changes/foo/a.md"], "openspec/changes/foo-bar") == ["foo"]


def _git(repo, *args):
    env = {
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@x",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@x",
        "PATH": environment()["PATH"],
        "HOME": str(repo),
    }
    return subprocess.run(
        ["git", "-C", str(repo), *args], check=True, capture_output=True, text=True, env=env
    ).stdout.strip()


def _commit(repo, path):
    (repo / path).parent.mkdir(parents=True, exist_ok=True)
    (repo / path).write_text(path)
    _git(repo, "add", path)
    _git(repo, "commit", "-qm", path)


def test_changed_paths_ignore_develop_merged_into_the_branch(tmp_path, monkeypatch):
    """A back-merge of develop brings no foreign folder into the diff (the #572 false failure)."""
    _git(tmp_path, "init", "-q", "-b", "develop")
    _commit(tmp_path, "README.md")
    _git(tmp_path, "switch", "-qc", "feature/foo")
    _commit(tmp_path, "openspec/changes/foo/a.md")
    _git(tmp_path, "switch", "-q", "develop")
    _commit(tmp_path, "openspec/changes/bar/b.md")
    _git(tmp_path, "switch", "-q", "feature/foo")
    _git(tmp_path, "merge", "-q", "--no-edit", "develop")
    # GitHub checks out the PR's test merge commit: develop tip as first parent, the branch as second
    _git(tmp_path, "switch", "-q", "--detach", "develop")
    _git(tmp_path, "merge", "-q", "--no-ff", "--no-edit", "feature/foo")
    monkeypatch.chdir(tmp_path)
    assert pr_trace.changed_paths() == ["openspec/changes/foo/a.md"]


def _run(monkeypatch, tmp_path, paths, body):
    event = tmp_path / "event.json"
    event.write_text(json.dumps({"pull_request": {"body": body, "base": {"sha": "abc"}}}))
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(event))
    monkeypatch.setattr(pr_trace, "changed_paths", lambda: paths)
    return pr_trace.main()


def test_main_exit_1_on_miss(monkeypatch, tmp_path):
    assert _run(monkeypatch, tmp_path, ["openspec/changes/foo/a.md"], None) == 1


def test_main_exit_0_when_named_or_untouched(monkeypatch, tmp_path):
    assert _run(monkeypatch, tmp_path, ["openspec/changes/foo/a.md"], "openspec/changes/foo") == 0
    assert _run(monkeypatch, tmp_path, ["README.md"], "") == 0
