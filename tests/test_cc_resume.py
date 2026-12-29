"""Going on with a run of concept-classification that ended early: `run --resume <run folder>`."""

import json
import shutil
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters import run_record
from classifier.adapters.run_record import RunRecord
from classifier.entrypoints import cli

from tests.test_cc_announce import MODEL, SCRIPTED, command, scripted
from tests.test_cc_calls import ROOT, SCRIPT, SECONDS, Claude, _advice, _lines, claude
from tests.test_cc_compare import GOLD_FILE, _content, _cut_last_answer, _edit

__all__ = ["claude"]  # a fixture

RESULT_FILES = ("results.jsonl", "report.md", "report-detail.md")
CUT = ("--max-calls", "10")


def _resume(run: Path, *more: str) -> int:
    return cli.main(["run", "--resume", str(run), *more])


def _results(run: Path) -> list[bytes]:
    return [(run / name).read_bytes() for name in RESULT_FILES]


def _own(folder: Path, mode: str = "tree") -> Path:
    """A cut run whose model and answers file are copies, to be changed."""
    shutil.copytree(MODEL, folder / "model")
    shutil.copy(SCRIPTED[mode], folder / "answers.yaml")
    run = folder / "run"
    made = [
        *("run", str(folder / "model"), "--framework", "d3", "--mode", mode),
        *("--answers", str(folder / "answers.yaml"), "--out", str(run), *CUT),
    ]
    assert cli.main(made) == 0
    return run


def _edit_run(run: Path, change: Callable[[dict], object]) -> None:
    _edit(run / "run.yaml", change)


@pytest.mark.parametrize("mode", ["tree", "question", "walk"])
def test_a_cut_run_goes_on_to_the_results_of_an_uncut_one(tmp_path, capsys, mode):
    """Scenario: An interrupted run resumes"""
    whole = tmp_path / "whole"
    assert cli.main(scripted(whole, mode=mode)) == 0
    run = _own(tmp_path, mode)
    cut, started = (run / "answers.jsonl").read_bytes(), RunRecord(run).read_info().started
    outside = {name: held for name, held in _content(tmp_path).items() if name[:4] != "run/"}
    capsys.readouterr()

    assert _resume(run) == 0
    assert capsys.readouterr() == (f"{run}\n", "")

    assert (run / "answers.jsonl").read_bytes().startswith(cut)
    keys = [line["key"] for line in _lines(run)]
    assert len(set(keys)) == len(keys) == len(_lines(whole))
    assert _results(run) == _results(whole)
    info = RunRecord(run).read_info()
    assert (info.started, info.calls) == (started, len(keys))
    assert info.ended > started
    assert outside == {n: held for n, held in _content(tmp_path).items() if n[:4] != "run/"}


def test_a_resumed_run_can_be_cut_and_resumed_again(tmp_path, capsys):
    run = _own(tmp_path)
    capsys.readouterr()
    assert _resume(run, *CUT) == 0
    assert capsys.readouterr().err.endswith(f"the cap --max-calls 10{_advice(run)}")
    assert len(_lines(run)) == 20
    assert not (run / "results.jsonl").exists()

    assert _resume(run, "--max-calls", "20") == 0
    assert len(_lines(run)) == 40
    assert (run / "results.jsonl").exists()


@pytest.mark.parametrize(
    ("mode", "left"),
    [
        ("tree", "Still to make: at most 70"),  # 30, and 40 of a second look
        ("question", "Still to make: at most 1910"),
        ("walk", "Still to make: at most 60"),
    ],
)
def test_the_calls_left_are_announced_and_then_made(tmp_path, capsys, claude, mode, left):
    whole = tmp_path / "whole"
    assert cli.main(command(whole, "--mode", mode, "--yes")) == 0
    due, claude.starts = claude.starts, 0
    run = tmp_path / "run"
    assert cli.main(command(run, "--mode", mode, *CUT, "--yes")) == 0
    before = _content(run)
    capsys.readouterr()

    assert _resume(run) == 0
    said, wrong = capsys.readouterr()
    assert "Recorded already: 10" in said.splitlines()
    assert left in said.splitlines()
    assert "Add --yes" in said
    assert wrong == ""
    assert (claude.starts, _content(run)) == (10, before)

    assert _resume(run, "--yes") == 0
    assert claude.starts == due == len(_lines(run))
    assert len(RunRecord(run).read_results()) == 8


@pytest.mark.parametrize("mode", ["tree", "walk"])
def test_with_no_call_left_the_results_are_written_without_yes(tmp_path, capsys, claude, mode):
    run = tmp_path / "run"
    assert cli.main(command(run, "--mode", mode, "--yes")) == 0
    before, starts = _content(run), claude.starts
    for name in RESULT_FILES:
        (run / name).unlink()
    capsys.readouterr()

    assert _resume(run) == 0
    said, wrong = capsys.readouterr()
    assert said == f"{run}\n"
    assert "every call is recorded already" in wrong
    assert claude.starts == starts
    after = _content(run)
    assert before.pop("run.yaml") != after.pop("run.yaml")  # only `ended` differs
    assert after == before


def test_the_names_the_model_reports_are_kept_and_added_to(tmp_path, claude):
    run = tmp_path / "run"
    assert cli.main(command(run, *CUT, "--yes")) == 0
    _edit_run(run, lambda info: info.update(models_reported=["claude-other-1"]))
    assert _resume(run, "--yes") == 0
    assert RunRecord(run).read_info().models_reported == ("claude-other-1", "claude-haiku-9")


def test_a_run_that_recorded_no_jobs_goes_on(tmp_path):
    run = _own(tmp_path)
    _edit_run(run, lambda info: info["settings"].pop("jobs"))
    assert _resume(run) == 0


def test_old_scores_are_removed(tmp_path, capsys):
    run = tmp_path / "run"
    assert cli.main(scripted(run)) == 0
    assert cli.main(["score", str(run), "--gold", str(GOLD_FILE)]) == 0
    capsys.readouterr()
    assert _resume(run) == 0
    assert not (run / "scores.md").exists()
    assert f"{run / 'scores.md'} is removed" in capsys.readouterr().err


# What is refused


@pytest.mark.parametrize(
    "option",
    [
        ("--framework", "d3"),
        ("--mode", "tree"),
        ("--settings", "settings.yaml"),
        ("--scale", "four"),
        ("--runs", "5"),
        ("--seed", "0"),
        ("--answerer", "scripted"),
        ("--answers", "answers.yaml"),
        ("--model", "haiku"),
        ("--jobs", "6"),
        ("--out", "elsewhere"),
        ("--name", "run"),
        ("--class", "BookCopy"),
    ],
    ids=lambda option: option[0],
)
def test_an_option_beside_resume_is_refused_by_name(tmp_path, capsys, option):
    run = _own(tmp_path)
    before = _content(tmp_path)
    capsys.readouterr()
    assert _resume(run, *option) == 2
    assert f"{option[0]}: " in capsys.readouterr().err
    assert _content(tmp_path) == before


def test_a_model_beside_resume_is_refused(tmp_path, capsys):
    run = _own(tmp_path)
    before = _content(tmp_path)
    capsys.readouterr()
    assert cli.main(["run", str(MODEL), "--resume", str(run)]) == 2
    assert "the model's files" in capsys.readouterr().err
    assert _content(tmp_path) == before


def _append(path: Path, text: str) -> None:
    path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")


def _link_answers(run: Path) -> None:
    target = run.parent / "elsewhere.jsonl"
    (run / "answers.jsonl").rename(target)
    (run / "answers.jsonl").symlink_to(target)


def _repeat_last_line(run: Path) -> None:
    _append(run / "answers.jsonl", json.dumps(_lines(run)[-1]) + "\n")


CHANGES: dict[str, tuple[Callable[[Path], object], str]] = {
    "model": (lambda run: _append(run.parent / "model/loans.yaml", "\n"), "files of the model"),
    "model-file-gone": (lambda run: (run.parent / "model/loans.yaml").unlink(), "loans.yaml"),
    "fewer-model-files": (
        lambda run: _edit_run(run, lambda info: info["model"]["files"].pop()),
        "files of the model",
    ),
    "class-gone": (
        lambda run: _edit_run(run, lambda info: info["classes"][0].update(name="Gone")),
        "'Gone'",
    ),
    "class-changed": (
        lambda run: _edit_run(run, lambda info: info["classes"].reverse()),
        "classes",
    ),
    "framework": (
        lambda run: _edit_run(run, lambda info: info["frameworks"][0].update(version="0")),
        "version 0",
    ),
    "answers-file": (lambda run: _append(run.parent / "answers.yaml", "\n"), "answers.yaml"),
    "answers-file-gone": (lambda run: (run.parent / "answers.yaml").unlink(), "answers.yaml"),
    "prompt": (
        lambda run: _edit_run(run, lambda info: info.update(prompt_version="tree-0")),
        "tree-0",
    ),
    "answered-by": (
        lambda run: _edit_run(run, lambda info: info.update(answered_by="haiku")),
        "answered_by",
    ),
    "seed": (
        lambda run: _edit_run(run, lambda info: info["settings"].update(seed=7)),
        "none of the run",
    ),
    "doubled-line": (_repeat_last_line, "one twice"),
    "unreadable-line": (
        lambda run: (run / "answers.jsonl").write_text(
            "no line\n" + (run / "answers.jsonl").read_text(encoding="utf-8"), encoding="utf-8"
        ),
        "line 1",
    ),
    "no-run-file": (lambda run: (run / "run.yaml").unlink(), "run.yaml"),
    "no-answers": (lambda run: (run / "answers.jsonl").unlink(), "no run folder"),
    "answers-are-a-link": (_link_answers, "no run folder"),
    "scores-are-a-folder": (lambda run: (run / "scores.md").mkdir(), "scores.md"),
}


@pytest.mark.parametrize(
    ("mode", "change"),
    [*(("tree", change) for change in CHANGES), ("walk", "seed"), ("walk", "doubled-line")],
)
def test_a_run_that_cannot_go_on_is_left_as_it_was(tmp_path, capsys, mode, change):
    run = _own(tmp_path, mode)
    make, told = CHANGES[change]
    make(run)
    before = _content(tmp_path)
    capsys.readouterr()

    assert _resume(run) == 2
    said, wrong = capsys.readouterr()
    assert told in wrong
    assert said == ""
    assert _content(tmp_path) == before


def test_a_folder_that_does_not_exist_is_refused(tmp_path):
    assert _resume(tmp_path / "none") == 2
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize(
    ("given", "missing"),
    [
        ([], "model, --framework"),
        (["model"], "--framework"),
        (["--framework", "d3"], "model"),
    ],
)
def test_without_resume_a_model_and_a_framework_are_needed(capsys, given, missing):
    with pytest.raises(SystemExit) as ended:
        cli.main(["run", *given])
    assert ended.value.code == 2
    wrong = capsys.readouterr().err
    assert wrong.startswith("usage: classify run")
    assert wrong.endswith(f"the following arguments are required: {missing}\n")


# One start at a time

CHILD = """
import sys
from threading import Event

sys.path[:0] = [{root!r}, {scripts!r}]
from classifier.entrypoints import cli
from tests.test_cc_announce import answered, command

numbers = iter(range(1, 1000))

def start(args, stdin, *rest):
    if next(numbers) > 5:
        Event().wait()
    return answered(stdin)

cli.start_claude = start
cli.main(command({out!r}, "--jobs", "1", "--yes"))
"""


def test_a_run_in_progress_is_refused_and_goes_on_once_it_is_killed(tmp_path, capsys, claude):
    pytest.importorskip("fcntl")
    run = tmp_path / "run"
    code = CHILD.format(root=str(ROOT), scripts=str(SCRIPT.parent), out=str(run))
    child = subprocess.Popen([sys.executable, "-c", code])
    try:
        answers, deadline = run / "answers.jsonl", time.monotonic() + 6 * SECONDS
        while not answers.exists() or answers.read_bytes().count(b"\n") < 5:
            assert child.poll() is None
            assert time.monotonic() < deadline
            time.sleep(0.05)
        before = _content(run)
        for given in (["run", "--resume", str(run), "--yes"], ["rescore", str(run)]):
            assert cli.main(given) == 2
            assert "another command is at this run" in capsys.readouterr().err
        assert _content(run) == before
    finally:
        child.kill()
        child.wait()

    assert yaml.safe_load(before["run.yaml"])["calls"] is None
    _cut_last_answer(run)
    assert _resume(run, "--yes") == 0
    assert claude.starts == 36
    assert len({line["key"] for line in _lines(run)}) == len(_lines(run)) == 40
    assert RunRecord(run).read_info().calls == 40


def test_a_system_without_the_lock_can_resume(tmp_path, monkeypatch):
    monkeypatch.setattr(run_record, "fcntl", None)
    run = _own(tmp_path)
    assert _resume(run) == 0
    assert len(_lines(run)) == 40


def test_a_killed_resume_leaves_no_old_count_of_calls(tmp_path, claude: Claude):
    run, seen = tmp_path / "run", []
    assert cli.main(command(run, *CUT, "--yes")) == 0
    claude.before = lambda number: seen.append(RunRecord(run).read_info())
    assert _resume(run, "--yes") == 0
    assert {(info.ended, info.calls) for info in seen} == {(None, None)}
