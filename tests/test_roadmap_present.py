"""The present behaviour of `tools.roadmap` on the lines no other test runs.

Written before the lines are cleaned (own-code-repository-tools D-4): each test asserts what the
code does today.
"""

import pytest

from tests.test_roadmap import _change, _doc, _epic, _pos, _write_yaml
from tools.roadmap import cli
from tools.roadmap import derive as roadmap

_OPEN_TASKS = "## 1. S\n- [ ] 1.1 x\n"


@pytest.mark.parametrize(
    "gate",
    ["run 1, 2026-12-15, 8.0/10\n", "run 1, 2026-12-15, pass\n"],
    ids=["a score without a verdict", "a verdict without a score"],
)
def test_a_run_line_without_score_and_verdict_leaves_the_gate_log_unread(tmp_path, gate):
    _change(tmp_path, "a", design=True, tasks=_OPEN_TASKS, gate=gate)
    pos = _pos(tmp_path, "a")
    assert (pos.label, pos.note) == ("planned", "gate log unread")


def test_the_accepted_gaps_paragraph_ends_at_the_first_blank_line(tmp_path):
    gate = "run 2, 2026-12-15, 8.9/10, fail\n\nAccepted gaps: the residual\n\nA later note: DEC-4\n"
    _change(tmp_path, "a", design=True, tasks=_OPEN_TASKS, gate=gate)
    pos = _pos(tmp_path, "a")
    assert (pos.label, pos.note) == ("planned", None)


def test_a_graph_error_is_reported_alone_before_the_changes_are_read(tmp_path, capsys):
    doc = _doc(_epic("alpha", ["ghost"]))
    _change(tmp_path, "unlisted")
    _write_yaml(tmp_path, doc)
    expected = roadmap.validate(doc)
    assert len(expected) == 1
    assert "ghost" in expected[0]
    assert roadmap.drift_errors(tmp_path) == expected
    assert roadmap.main(tmp_path) == 1
    assert capsys.readouterr().out == expected[0] + "\n"
    assert not (tmp_path / roadmap.HTML_PAGE).exists()


def test_an_output_with_no_relative_path_to_the_repo_is_a_bad_call(tmp_path, monkeypatch, capsys):
    def no_relative_path(path, start):
        raise ValueError("path is on mount 'C:', start on mount 'D:'")

    monkeypatch.setattr(cli.os.path, "relpath", no_relative_path)
    out = tmp_path / "roadmap.html"
    with pytest.raises(SystemExit) as raised:
        cli.run(["--repo", str(tmp_path), "--out", str(out)])
    assert raised.value.code == 2
    assert "--out is on another drive than the repo: pass --base-url" in capsys.readouterr().err
    assert not out.exists()
