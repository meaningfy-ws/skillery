"""The present behaviour of `check-handover.py` in the lines its cleaning changes (D-3).

Written on the unedited script, for the mutants of those lines that the two existing test files leave
alive, and by reading for the exception a missing file raises. No test starts `gh`: `subprocess.run`
or the script's `_gh` is replaced by a canned answer.
"""

import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "skills/epic-delivery/scripts/check-handover.py"

_spec = importlib.util.spec_from_file_location("check_handover_present_script", SCRIPT)
script = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(script)

CHANGE = "demo-change"
BASE = f"openspec/changes/{CHANGE}"
SLUG = "meaningfy-ws/skillery"
HEAD = "a1b2c3d4e5f6"
NOT_FOUND = "gh: Not Found (HTTP 404)"
BAD_GATEWAY = "gh: Bad gateway (HTTP 502)"


def gh_exits(monkeypatch, returncode: int, stderr: str) -> None:
    """Every `gh` call ends with this exit code and this text on stderr."""

    def run(command, **kwargs):
        return subprocess.CompletedProcess(command, returncode, stdout="", stderr=stderr)

    monkeypatch.setattr(script.subprocess, "run", run)


@pytest.mark.parametrize(
    ("returncode", "stderr", "kind", "message"),
    [
        (1, f"{BAD_GATEWAY}\n", OSError, BAD_GATEWAY),
        (1, f"  {NOT_FOUND}\n", script.NotFound, NOT_FOUND),
        (3, " \n", OSError, "gh exited 3"),
    ],
)
def test_a_failed_gh_call_raises_its_stderr_as_the_message(
    monkeypatch, returncode, stderr, kind, message
):
    gh_exits(monkeypatch, returncode, stderr)
    with pytest.raises(OSError) as error:
        script._gh("api", "repos/x/commits/1")
    assert (type(error.value), str(error.value)) == (kind, message)


def test_a_missing_file_is_an_os_error_that_only_the_file_read_turns_into_none(monkeypatch):
    assert issubclass(script.NotFound, OSError)
    gh_exits(monkeypatch, 1, NOT_FOUND)
    assert script._raw(SLUG, f"{BASE}/handover.md", HEAD) is None
    with pytest.raises(script.NotFound):
        script.pr_view(540, SLUG)


def test_a_file_read_that_fails_otherwise_is_not_a_missing_file(monkeypatch):
    gh_exits(monkeypatch, 1, BAD_GATEWAY)
    with pytest.raises(OSError) as error:
        script._raw(SLUG, f"{BASE}/handover.md", HEAD)
    assert type(error.value) is OSError


def test_a_pull_request_that_does_not_exist_ends_with_exit_2_and_the_message(monkeypatch, capsys):
    gh_exits(monkeypatch, 1, NOT_FOUND)
    code = script.main(["--pr", "540", "--repo", SLUG])
    out = capsys.readouterr()
    assert (code, out.out, out.err) == (2, "", f"cannot read PR #540: {NOT_FOUND}\n")


@pytest.mark.parametrize(
    ("files", "is_stage"),
    [
        ([("tasks.md", "added")], False),
        ([("design.md", "added")], False),
        ([("tasks.md", "modified"), ("design.md", "modified")], True),
        ([("handover.md", "added"), ("tasks.md", "modified")], True),
    ],
)
def test_a_pull_request_that_adds_tasks_or_design_is_no_stage(monkeypatch, files, is_stage):
    listed = [{"filename": f"{BASE}/{name}", "status": status} for name, status in files]

    def gh(*args):
        return json.dumps(listed) if "--paginate" in args else "text"

    monkeypatch.setattr(script, "_gh", gh)
    found = script.fetch_pr_change(540, SLUG, HEAD)
    assert (found.change, found.is_stage) == (CHANGE, is_stage)
    assert found.note == ("text" if is_stage else None)


@pytest.mark.parametrize(
    ("head_parents", "commits", "files"),
    [
        (1, [("note", 1), ("later", 1)], ["head.md"]),
        (2, [("note", 1), ("merge", 2)], ["note.md"]),
        (2, [("note", 1), ("octopus", 3)], ["note.md"]),
        (3, [("root", 0), ("octopus", 3)], ["root.md"]),
        (2, [("merge", 2), ("octopus", 3)], ["head.md"]),
    ],
)
def test_the_last_commit_is_the_last_one_with_fewer_than_two_parents(
    monkeypatch, head_parents, commits, files
):
    def commit(sha: str, parents: int) -> dict:
        return {"sha": sha, "parents": [{}] * parents, "files": [{"filename": f"{sha}.md"}]}

    answers = {f"repos/{SLUG}/commits/head": json.dumps(commit("head", head_parents))}
    answers[f"repos/{SLUG}/pulls/540/commits"] = json.dumps([commit(*c) for c in commits])
    for sha, parents in commits:
        answers[f"repos/{SLUG}/commits/{sha}"] = json.dumps(commit(sha, parents))
    monkeypatch.setattr(script, "_gh", lambda *args: answers[args[-1]])
    assert script._last_commit_files(540, SLUG, "head") == files
