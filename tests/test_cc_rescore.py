"""The command `rescore`: the results of a run worked out again from its record alone."""

import json
import shutil
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.run_record import RunRecord
from classifier.adapters.scripted_answerer import ScriptedAnswerer
from classifier.domain.types import Answer, AnswererError, Ask, ClassContext
from classifier.entrypoints import cli

from tests.test_cc_compare import (
    ANSWERS,
    GOLD_FILE,
    MODEL,
    TREE_ANSWERS,
    _content,
    _cut_last_answer,
    _drop_first_answer,
    _edit,
    _run,
    _score,
)

NOT_CALIBRATED = "not calibrated"
RESULT_FILES = ("results.jsonl", "report.md", "report-detail.md")
MODES = {"tree": TREE_ANSWERS, "question": TREE_ANSWERS, "walk": ANSWERS}


def _made(folder: Path, mode: str = "tree") -> Path:
    """A finished run, its lines in the order asked, whose model and answers file are gone."""
    model, answers = folder / "model", folder / "answers.yaml"
    shutil.copytree(MODEL, model)
    shutil.copy(MODES[mode], answers)
    run = _run(folder / "run", "--mode", mode, "--jobs", "1", model=model, answers=answers)
    shutil.rmtree(model)
    answers.unlink()
    return run


def _rescore(run: Path, settings: str | None = None) -> int:
    """`settings` is the text of a settings file, which is gone after the call."""
    if settings is None:
        return cli.main(["rescore", str(run)])
    path = run.parent / "settings.yaml"
    path.write_text(settings, encoding="utf-8")
    try:
        return cli.main(["rescore", str(run), "--settings", str(path)])
    finally:
        path.unlink()


@pytest.mark.parametrize("mode", MODES)
def test_the_record_alone_gives_the_same_files_again(tmp_path, capsys, mode):
    """Scenario: The results follow from the recorded answers alone. Scenario: A rescore."""
    run = _made(tmp_path, mode)
    before = _content(tmp_path)
    for name in RESULT_FILES:
        if name != "results.jsonl":
            (run / name).write_text("old", encoding="utf-8")
    capsys.readouterr()

    assert _rescore(run) == 0

    assert capsys.readouterr() == (f"{run}\n", "")
    assert _content(tmp_path) == before


class _Failing(ScriptedAnswerer):
    """The scripted answers of the walk, but some asks fail."""

    FAILED = (("BookCopy", "1"), ("BookLoan", "1.2"), ("BookCopy", "unity"))

    def answer(self, ask: Ask, context: ClassContext) -> Answer:
        if (context.label, ask.question_id) in self.FAILED:
            raise AnswererError("no reply")
        return super().answer(ask, context)


def test_a_failed_ask_is_told_from_the_other_ends_of_a_walk_also_after_a_rescore(
    tmp_path, monkeypatch
):
    """Scenario: The results follow from the recorded answers alone."""
    monkeypatch.setitem(cli.SCRIPTED_ANSWERERS, "walk", _Failing)
    run = _made(tmp_path, "walk")
    before = _content(run)
    ends = {
        "BookCopy": (True, "asking failed", "Asking failed: "),  # at its first question
        "BookLoan": (True, "asking failed", "Asking failed: "),  # further on
        "CardStanding": (False, "no category", "No category: the class has no definition."),
        "YoungReader": (False, "no category", "No category: stopped at "),  # on "cannot tell"
    }
    assert _score(run) == 0
    scores = (run / "scores.md").read_text(encoding="utf-8").splitlines()
    assert "| No category | 3 of 8 (38%) |" in scores
    assert "| Asking failed | 2 of 8 (25%) |" in scores
    assert "| d3 | 1 | 5 of 5 (100%) |" in scores  # the failed answer to it is not counted

    assert _rescore(run) == 0

    assert _content(run) == before
    failed = {line.label: line.failed for line in RunRecord(run).read_results()}
    brief = (run / "report.md").read_text(encoding="utf-8").splitlines()
    details = (run / "report-detail.md").read_text(encoding="utf-8").split("\n## ")
    for label, (is_failed, value, outcome) in ends.items():
        assert failed[label] is is_failed
        assert f"| {label} | {value} |" in brief
        [detail] = [part.splitlines() for part in details if part.startswith(f"{label} (")]
        assert detail[4].startswith(outcome)
        # only a failure at the first question and a class without a definition show no answer
        assert (len(detail) > 5) is (label in ("BookLoan", "YoungReader"))


def test_a_failed_tag_is_told_from_one_without_a_value_also_after_a_rescore(tmp_path, monkeypatch):
    tags = ("rigidity", "identity", "unity", "dependence")
    said = {"choice": "cannot_tell", "confidence": "cannot_tell", "reason": "invented"}
    answers = tmp_path / "tags.yaml"
    answers.write_text(json.dumps({"BookCopy": dict.fromkeys(tags, said)}), encoding="utf-8")
    monkeypatch.setitem(cli.SCRIPTED_ANSWERERS, "walk", _Failing)
    run = tmp_path / "run"
    command = ["run", str(MODEL), "--framework", "ontoclean", "--mode", "walk", "--out", str(run)]
    assert cli.main([*command, "--answers", str(answers), "--class", "BookCopy"]) == 0
    before = _content(run)

    assert _rescore(run) == 0

    assert _content(run) == before
    [line] = RunRecord(run).read_results()
    assert {name for name, tag in line.tags.items() if tag.failed} == {"unity"}
    brief = (run / "report.md").read_text(encoding="utf-8")
    assert "identity: no value, unity: asking failed," in brief


def test_the_findings_are_written_again_without_the_model(tmp_path):
    model, run = tmp_path / "model", tmp_path / "run"
    shutil.copytree(MODEL, model)
    answers = str(TREE_ANSWERS.with_name("answers-ontoclean-tree.yaml"))
    command = ["run", str(model), "--framework", "ontoclean", "--answers", answers]
    assert cli.main([*command, "--out", str(run)]) == 0
    shutil.rmtree(model)
    before = (run / "report.md").read_text(encoding="utf-8")
    (run / "report.md").write_text("old", encoding="utf-8")

    assert _rescore(run) == 0

    assert (run / "report.md").read_text(encoding="utf-8") == before
    section = before.split("\n## Constraint findings\n")[1]
    assert "checked: 1. Findings: 1.\n" in section
    row = "| YoungReader | rigidity: rigid | LibraryReader | rigidity: anti-rigid | "
    assert section.count(row) == 1


def test_the_report_of_a_walk_has_no_findings(tmp_path):
    run = _made(tmp_path, "walk")
    assert "Constraint findings" not in (run / "report.md").read_text(encoding="utf-8")


def test_a_tree_run_without_results_gets_them_when_every_call_is_recorded(tmp_path):
    run = _made(tmp_path)
    before = _content(tmp_path)
    for name in RESULT_FILES:
        (run / name).unlink()
    _edit(run / "run.yaml", lambda data: data.update(calls=None))  # as when the run was killed

    assert _rescore(run) == 0

    after = _content(tmp_path)
    assert {n: after[f"run/{n}"] for n in RESULT_FILES} == {
        n: before[f"run/{n}"] for n in RESULT_FILES
    }
    assert RunRecord(run).read_info().calls == 40


def _bands(run: Path) -> dict[str, str | None]:
    return {line.label: line.band for line in RunRecord(run).read_results()}


def test_new_limits_are_recorded_and_judge_the_same_answers(tmp_path):
    """Scenario: A rescore with new limits; its mark `pending` comes with the second look."""
    run = _made(tmp_path)
    answers = (run / "answers.jsonl").read_bytes()
    assert _bands(run)["BookLoan"] == "leaning"

    assert _rescore(run, "band_limits: [0.8, 0.5, 0.6, 0.9, 0.8]\n") == 0

    assert _bands(run)["BookLoan"] == "weak"
    assert RunRecord(run).read_info().settings.band_limits == (0.8, 0.5, 0.6, 0.9, 0.8)
    assert (run / "answers.jsonl").read_bytes() == answers

    before = _content(run)  # without the option the recorded settings hold
    assert _rescore(run) == 0
    assert _content(run) == before


def test_new_values_of_the_words_are_recorded_and_change_the_scores(tmp_path):
    run = _made(tmp_path)
    old = RunRecord(run).read_results()
    values = '{"yes": 0.99, probably yes: 0.6, probably no: 0.4, "no": 0.01}'

    assert _rescore(run, f"scale_values: {values}\n") == 0

    new = RunRecord(run).read_results()
    assert [line.key for line in new] == [line.key for line in old]
    assert (old[0].weakest, new[0].weakest) == (0.95, 0.99)
    assert RunRecord(run).read_info().settings.scale_values["probably yes"] == 0.6


def test_a_gold_file_takes_the_calibration_line_away(tmp_path):
    run = _made(tmp_path)
    shutil.copy(GOLD_FILE, tmp_path / "gold.yaml")
    reports = [run / "report.md", run / "report-detail.md"]
    assert [NOT_CALIBRATED in path.read_text(encoding="utf-8") for path in reports] == [True, True]

    assert _rescore(run, "calibrated_from: gold.yaml\n") == 0

    assert [NOT_CALIBRATED in path.read_text(encoding="utf-8") for path in reports] == [False] * 2
    assert RunRecord(run).read_info().settings.calibrated_from == str(tmp_path / "gold.yaml")


LIMITS = "band_limits: [0.8, 0.5, 0.6, 0.9, 0.8]\n"
VALUES = 'scale_values: {"yes": 0.9, probably yes: 0.7, probably no: 0.3, "no": 0.1}\n'
GOLD = "calibrated_from: gold.yaml\n"


@pytest.mark.parametrize(
    ("settings", "is_calibrated"),
    [(LIMITS, False), (VALUES, False), (LIMITS + GOLD, True), (VALUES + GOLD, True)],
    ids=["limits", "values", "limits-and-gold", "values-and-gold"],
)
def test_new_values_end_an_old_calibration(tmp_path, settings, is_calibrated):
    run = _made(tmp_path)
    shutil.copy(GOLD_FILE, tmp_path / "gold.yaml")
    assert _rescore(run, GOLD) == 0

    assert _rescore(run, settings) == 0

    recorded = RunRecord(run).read_info().settings.calibrated_from
    assert recorded == (str(tmp_path / "gold.yaml") if is_calibrated else None)
    for name in ("report.md", "report-detail.md"):
        text = (run / name).read_text(encoding="utf-8")
        assert (NOT_CALIBRATED in text) is not is_calibrated


@pytest.mark.parametrize("mode", MODES)
def test_the_scores_of_the_old_results_are_removed(tmp_path, capsys, mode):
    run = _made(tmp_path, mode)
    assert _score(run) == 0
    capsys.readouterr()

    assert _rescore(run) == 0

    assert not (run / "scores.md").exists()
    captured = capsys.readouterr()
    assert captured.out == f"{run}\n"
    assert "scores.md is removed" in captured.err


def _answer_off_the_options(run: Path) -> None:
    path = run / "answers.jsonl"
    first, rest = path.read_text(encoding="utf-8").split("\n", 1)
    line = json.loads(first)
    line["answers"][0]["choice"] = "Maybe"
    path.write_text(f"{json.dumps(line)}\n{rest}", encoding="utf-8")


def _repeat_second_answer(run: Path) -> None:
    """The first line gives way to a copy of the second: the number of lines is right."""
    path = run / "answers.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    path.write_text("".join([lines[1], *lines[1:]]), encoding="utf-8")


def _change_version(run: Path) -> None:
    _edit(run / "run.yaml", lambda data: data["frameworks"][0].update(version="0.9"))


def _leave(run: Path) -> None:
    """Changes nothing."""


def _make_scores_a_folder(run: Path) -> None:
    (run / "scores.md").unlink()
    (run / "scores.md").mkdir()
    (run / "report.md").write_text("old", encoding="utf-8")  # shows whether anything is written


REFUSED: dict[str, tuple[str, Callable[[Path], object], str | None, tuple[str, ...]]] = {
    "a-call-missing": ("tree", _drop_first_answer, None, ("BookCopy", "d3", "run 0")),
    "a-call-cut": ("tree", _cut_last_answer, None, ("CardStanding", "d3", "run 4")),
    "version": ("tree", _change_version, None, ("d3", "version 0.9", "version 1")),
    "no-record": ("tree", lambda run: (run / "run.yaml").unlink(), None, ("run.yaml",)),
    "barred-settings": ("tree", _leave, "runs: 3\nscale: five\n", ("runs", "scale", "band_limits")),
    "words-of-another-scale": (
        "tree",
        _leave,
        'scale_values: {"yes": 0.9, probably yes: 0.7, unclear: 0.5, probably no: 0.3, "no": 0.1}',
        ("settings.yaml", "scale_values", "probably yes"),
    ),
    "values-that-rise": (
        "tree",
        _leave,
        'scale_values: {"yes": 0.1, probably yes: 0.3, probably no: 0.7, "no": 0.9}',
        ("settings.yaml", "scale_values", "must not rise", "yes, probably yes, probably no, no"),
    ),
    "no-gold-file": ("tree", _leave, "calibrated_from: nowhere.yaml", ("nowhere.yaml",)),
    "walk-settings": ("walk", _leave, "band_limits: [0.8, 0.5, 0.6, 0.9, 0.8]", ("--settings",)),
    "walk-a-call-missing": ("walk", _drop_first_answer, None, ("38 of the 39 calls",)),
    "walk-an-answer-missing": (
        "walk",
        _repeat_second_answer,
        None,
        ("BookCopy", "d3", "question '1'", "no recorded answer"),
    ),
    "walk-a-wrong-choice": ("walk", _answer_off_the_options, None, ("BookCopy", "'Maybe'")),
    "walk-no-results": ("walk", lambda run: (run / "results.jsonl").unlink(), None, ("not fin",)),
    "walk-version": ("walk", _change_version, None, ("version 0.9",)),
    "scores-is-a-folder": ("tree", _make_scores_a_folder, None, ("scores.md", "folder")),
    "walk-scores-is-a-folder": ("walk", _make_scores_a_folder, None, ("scores.md", "folder")),
}


@pytest.mark.parametrize("case", REFUSED)
def test_a_refused_rescore_leaves_the_folder_as_it_was(tmp_path, capsys, case):
    mode, break_it, settings, named = REFUSED[case]
    run = _made(tmp_path, mode)
    assert _score(run) == 0
    break_it(run)
    before = _content(tmp_path)
    capsys.readouterr()

    assert _rescore(run, settings) == 2

    captured = capsys.readouterr()
    assert captured.out == ""
    assert [part for part in named if part not in captured.err] == []
    assert _content(tmp_path) == before
