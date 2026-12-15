"""INV-5: a PR touching a change folder names it in its body (design.md D-9)."""

import json

import pytest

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


def test_two_folders_one_unnamed():
    paths = ["openspec/changes/a/x.md", "openspec/changes/b/y.md", "openspec/changes/b/z.md"]
    assert missing_traces(paths, "openspec/changes/a") == ["b"]


def test_no_folder_touched():
    assert missing_traces(["skills/x/SKILL.md", "openspec/specs/a/spec.md"], "") == []


def test_name_only_in_code_span_counts():
    assert missing_traces(["openspec/changes/foo/a.md"], "Trace: `openspec/changes/foo`") == []


def test_prefix_of_longer_id_does_not_count():
    assert missing_traces(["openspec/changes/foo/a.md"], "openspec/changes/foo-bar") == ["foo"]


def _run(monkeypatch, tmp_path, paths, body):
    event = tmp_path / "event.json"
    event.write_text(json.dumps({"pull_request": {"body": body, "base": {"sha": "abc"}}}))
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(event))
    monkeypatch.setattr(pr_trace, "changed_paths", lambda base: paths)
    return pr_trace.main()


def test_main_exit_1_on_miss(monkeypatch, tmp_path):
    assert _run(monkeypatch, tmp_path, ["openspec/changes/foo/a.md"], None) == 1


def test_main_exit_0_when_named_or_untouched(monkeypatch, tmp_path):
    assert _run(monkeypatch, tmp_path, ["openspec/changes/foo/a.md"], "openspec/changes/foo") == 0
    assert _run(monkeypatch, tmp_path, ["README.md"], "") == 0
