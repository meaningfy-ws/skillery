"""The second look of concept-classification: a stronger model is asked again what came out weak."""

import json
import os
import signal
import sys
from collections import Counter
from collections.abc import Callable, Mapping
from dataclasses import replace
from pathlib import Path
from threading import Lock

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters import claude_cli_answerer
from classifier.adapters.run_record import RunRecord
from classifier.domain.results import ResultLine
from classifier.domain.settings import DEFAULT_MODEL, DEFAULT_SECOND_MODEL
from classifier.entrypoints import cli

from tests.test_cc_announce import LIMIT, NOTHING_READABLE, Completed, answered, command, scripted
from tests.test_cc_calls import _advice, _lines
from tests.test_cc_compare import _compare, _content, _edit, _score, _table
from tests.test_cc_rescore import _rescore
from tests.test_cc_resume import RESULT_FILES, _results, _resume

FIRST, SECOND = DEFAULT_MODEL, DEFAULT_SECOND_MODEL
WEAK = "ReadingRoom"
CALLS = 40  # of a first look at the model of the fixtures under d3, in the mode `tree`
AGAIN = 5  # of a second look at one class
ALL_WEAK = "band_limits: [0.96, 0.5, 0.6, 0.97, 0.8]\n"  # no lead reaches the first
ENDS = {"cap": 0, "failure": 3, "ctrl-c": 130}  # with the exit code
HEADING = "### DOLCE Decision Diagram v2 (D3) (d3, version 1)"


class Claude:
    """Stands in for `start_claude`: the first model doubts the classes in `weak`, `yes` else."""

    def __init__(self) -> None:
        self.weak: Mapping[str, set[str]] = {FIRST: {WEAK}, SECOND: set()}
        self.before: Callable[[int], str | None] = lambda number: None  # may give a wrong reply
        self.asked: list[tuple[str, str]] = []  # model and class of each start
        self._lock = Lock()

    def __call__(
        self, args: list[str], stdin: str, cwd: Path, env: Mapping[str, str], timeout: float
    ) -> Completed:
        model = args[args.index("--model") + 1]
        label = json.loads(stdin)["class"]["label"]
        with self._lock:
            self.asked.append((model, label))
            number = len(self.asked)
        wrong = self.before(number)
        if wrong:
            return Completed([], 0, wrong, "")
        said = answered(stdin).stdout.replace("It is so.", f"So says {model}.")
        said = said.replace("claude-haiku-9", f"claude-{model}-9")
        if label in self.weak.get(model, ()):
            said = said.replace('"yes"', '"probably no"')
        return Completed([], 0, said, "")

    @property
    def starts(self) -> int:
        return len(self.asked)

    def of(self, model: str) -> Counter[str]:
        """The starts for each class."""
        return Counter(label for asked, label in self.asked if asked == model)


@pytest.fixture
def claude(monkeypatch: pytest.MonkeyPatch) -> Claude:
    starter = Claude()
    monkeypatch.setattr(cli, "start_claude", starter)
    monkeypatch.setattr(claude_cli_answerer, "PAUSE_SECONDS", 0)
    return starter


def _run(out: Path, *more: str) -> Path:
    assert cli.main(command(out, "--yes", *more)) == 0
    return out


def _by_class(out: Path) -> dict[str, ResultLine]:
    results = RunRecord(out).read_results()
    by_class = {line.label: line for line in results}
    assert len(by_class) == len(results) == 8  # one line per class
    return by_class


def _looks(out: Path) -> dict[str, str]:
    """The classes that had, or wait for, a second look."""
    lines = _by_class(out).values()
    return {line.label: line.second_look for line in lines if line.second_look != "none"}


def _settings(out: Path) -> dict:
    return yaml.safe_load((out / "run.yaml").read_text(encoding="utf-8"))["settings"]


# What is asked again, and what comes of it


@pytest.mark.parametrize(("mode", "calls"), [("tree", 1), ("question", 24)])
def test_a_weak_result_is_asked_again_and_replaced(tmp_path, claude, mode, calls):
    """Scenario: A weak result gets a second look"""
    out = _run(tmp_path / "out", "--mode", mode, "--runs", "2")

    assert set(claude.of(FIRST).values()) == {2 * calls}
    assert claude.of(SECOND) == {WEAK: 2 * calls}
    results = _by_class(out)
    assert _looks(out) == {WEAK: "done"}
    again = results[WEAK]
    assert again.first is not None
    assert (again.first.band, again.first.assumption) == ("weak", f"So says {FIRST}.")
    assert (again.first.second_look, again.first.first) == ("none", None)
    assert (again.band, again.assumption) == ("firm", f"So says {SECOND}.")
    assert again.best == results["BookCopy"].best != again.first.best
    assert all(line.first is None for label, line in results.items() if label != WEAK)

    lines = _lines(out)
    assert {(line["look"], line["model"]) for line in lines} == {(1, FIRST), (2, SECOND)}
    assert len({line["key"] for line in lines}) == len(lines) == 18 * calls
    first, second = (
        [
            (line["run"], [answer["id"] for answer in line["answers"]])
            for line in lines
            if line["look"] == look and line["class"] == WEAK
        ]
        for look in (1, 2)
    )
    assert sorted(first) == sorted(second)  # the same questions in the same order
    info = RunRecord(out).read_info()
    assert info.calls == len(lines)
    assert info.models_reported == tuple(sorted(f"claude-{name}-9" for name in (FIRST, SECOND)))
    assert (info.settings.second_look, info.settings.second_look_model) == (True, SECOND)


def test_the_first_look_is_recorded_as_without_a_second(tmp_path, claude):
    out = _run(tmp_path / "out", "--jobs", "1")
    without = _run(tmp_path / "without", "--jobs", "1", "--no-second-look")
    assert _lines(out)[:CALLS] == _lines(without)


def test_a_result_that_stays_weak_is_not_asked_a_third_time(tmp_path, claude):
    claude.weak = {FIRST: {WEAK}, SECOND: {WEAK}}
    out = _run(tmp_path / "out")
    assert _by_class(out)[WEAK].band == "weak"
    assert _looks(out) == {WEAK: "done"}
    assert _resume(out) == 0
    assert (claude.starts, claude.of(SECOND)) == (CALLS + AGAIN, {WEAK: AGAIN})


PARTLY, BESIDE = (  # the second answers no question on the path of its best category
    json.dumps(
        {"structured_output": {"answers": [{"question": asked, "reason": "So.", "word": "yes"}]}}
    )
    for asked in ("1", "1.4")
)


def test_a_failed_second_look_with_an_answer_replaces_a_first_that_failed_too(tmp_path, claude):
    replies = {(FIRST, WEAK): NOTHING_READABLE, (SECOND, WEAK): BESIDE}
    claude.before = lambda number: replies.get(claude.asked[-1])
    out = _run(tmp_path / "out", "--runs", "1", "--jobs", "1")
    result = _by_class(out)[WEAK]
    assert (result.second_look, result.failed) == ("done", True)
    assert result.first is not None
    assert result.first.failed


@pytest.mark.parametrize(
    ("reply", "look"), [(NOTHING_READABLE, "failed"), (BESIDE, "failed"), (PARTLY, "done")]
)
def test_a_second_look_that_rests_on_no_answer_does_not_replace_the_first(
    tmp_path, capsys, claude, reply, look
):
    plain = _run(tmp_path / "plain", "--runs", "2", "--no-second-look")
    claude.asked.clear()
    claude.before = lambda number: reply if number > 16 else None
    out = _run(tmp_path / "out", "--runs", "2", "--jobs", "1")

    assert _looks(out) == {WEAK: look}
    result, first = _by_class(out)[WEAK], _by_class(plain)[WEAK]
    is_failed = look == "failed"
    assert (result == replace(first, second_look=look)) is is_failed
    assert (result.first is None) is is_failed
    for name in ("report.md", "report-detail.md"):
        text = (out / name).read_text(encoding="utf-8")
        assert ("failed" in text) is is_failed

    before, starts = _results(out), claude.starts
    assert _rescore(out) == 0
    assert _resume(out, "--yes") == 0
    assert (_results(out), claude.starts) == (before, starts)
    assert _score(out) == _score(plain) == 0
    gold = [
        [line for line in (run / "scores.md").read_text(encoding="utf-8").splitlines()[5:]]
        for run in (out, plain)
    ]
    differing = [one for one, other in zip(*gold, strict=True) if one != other]
    assert (differing == ["| Calls | 18 |"]) is is_failed


def test_the_scores_and_a_comparison_say_how_many_second_looks_wait(tmp_path, claude):
    whole, out = _run(tmp_path / "whole"), _run(tmp_path / "out")
    assert _score(out) == 0
    assert "Second looks" not in (out / "scores.md").read_text(encoding="utf-8")
    assert _rescore(out, ALL_WEAK) == 0
    assert _score(out) == 0
    lines = (out / "scores.md").read_text(encoding="utf-8").splitlines()
    assert "| Second looks still to make | 7 |" in lines
    assert _compare(tmp_path / "table.md", whole, out) == 0
    assert _table(tmp_path / "table.md")["Second looks still to make"] == ["0", "7"]


@pytest.mark.parametrize("how", ["option", "file", "walk"])
def test_without_a_second_look_no_such_call_is_made(tmp_path, claude, how):
    path = tmp_path / "settings.yaml"
    path.write_text("second_look: false\nsecond_look_model: opus\n", encoding="utf-8")
    more = {
        "option": ["--no-second-look"],
        "file": ["--settings", str(path)],
        "walk": ["--mode", "walk"],
    }[how]
    out = _run(tmp_path / "out", *more)
    assert {model for model, _ in claude.asked} == {FIRST}
    assert _looks(out) == {}
    kept = {name: value for name, value in _settings(out).items() if "second" in name}
    assert kept == ({} if how == "walk" else {"second_look": False})


def test_the_second_model_is_the_one_named(tmp_path, claude):
    path = tmp_path / "settings.yaml"
    path.write_text("second_look: true\nsecond_look_model: other\n", encoding="utf-8")
    _run(tmp_path / "file", "--settings", str(path))
    assert claude.of("other") == {WEAK: AGAIN}
    out = _run(tmp_path / "both", "--settings", str(path), "--second-look-model", "fable")
    assert claude.of("fable") == {WEAK: AGAIN}
    assert _settings(out)["second_look_model"] == "fable"


# What is refused


def _refused(capsys: pytest.CaptureFixture[str], line: list[str], named: str) -> None:
    assert cli.main(line) == 2
    said, wrong = capsys.readouterr()
    assert said == ""
    assert named in wrong


@pytest.mark.parametrize(
    ("text", "named"),
    [
        ("second_look: true\n", "second_look: the answerer scripted"),
        ("second_look_model: opus\n", "second_look_model: the answerer scripted"),
    ],
)
def test_the_answers_of_a_file_get_no_second_look(tmp_path, capsys, text, named):
    path = tmp_path / "settings.yaml"
    path.write_text(text, encoding="utf-8")
    out = tmp_path / "out"
    _refused(capsys, scripted(out, "--settings", str(path)), named)
    _refused(
        capsys,
        scripted(out, "--second-look-model", "opus"),
        "--second-look-model: the answerer scripted",
    )
    assert not out.exists()


@pytest.mark.parametrize("option", [("--no-second-look",), ("--second-look-model", "opus")])
def test_the_walk_and_a_resumed_run_take_no_such_option(tmp_path, capsys, claude, option):
    _refused(capsys, command(tmp_path / "out", "--mode", "walk", *option), f"{option[0]}: ")
    run = _run(tmp_path / "run")
    capsys.readouterr()
    _refused(capsys, ["run", "--resume", str(run), *option], f"{option[0]}: ")


@pytest.mark.parametrize(
    ("text", "more"),
    [
        ("runs: 5\n", ["--second-look-model=-p"]),
        ("second_look_model: a b\n", []),
        ("second_look_model: null\n", []),
        ("second_look: false\n", ["--second-look-model", "opus"]),  # it asks for what is off
    ],
)
def test_a_second_model_that_cannot_be_asked_is_refused(tmp_path, capsys, claude, text, more):
    path = tmp_path / "settings.yaml"
    path.write_text(text, encoding="utf-8")
    line = command(tmp_path / "out", "--settings", str(path), *more)
    _refused(capsys, line, "second_look_model: ")


# From the record alone


def test_a_rescore_gives_the_same_files(tmp_path, claude):
    out = _run(tmp_path / "out")
    before = _content(out)
    assert _rescore(out) == 0
    assert _content(out) == before


def test_a_result_no_longer_weak_leaves_the_second_look_unused(tmp_path, claude):
    claude.weak = {FIRST: set(), SECOND: set()}
    without = _run(tmp_path / "without", "--no-second-look")
    out = _run(tmp_path / "out")
    plain = _results(out)
    assert plain == _results(without)

    assert _rescore(out, ALL_WEAK) == 0
    assert set(_looks(out).values()) == {"pending"}
    assert len(_looks(out)) == 8
    assert _resume(out, "--yes") == 0
    assert set(_looks(out).values()) == {"done"}
    assert claude.of(SECOND).total() == CALLS

    assert _rescore(out, "band_limits: [0.6, 0.5, 0.6, 0.9, 0.8]\n") == 0
    assert _results(out) == plain
    starts = claude.starts
    assert _resume(out) == 0  # the unused lines are no reason to refuse it
    assert (claude.starts, _results(out)) == (starts, plain)


def test_new_limits_wait_for_a_second_look_and_a_resume_makes_only_that(tmp_path, capsys, claude):
    out = _run(tmp_path / "out")
    assert _rescore(out, ALL_WEAK) == 0
    waiting = {label for label, look in _looks(out).items() if look == "pending"}
    assert (len(waiting), _looks(out)[WEAK]) == (7, "done")
    assert _by_class(out)["BookCopy"].first is None
    claude.asked.clear()
    capsys.readouterr()

    assert _resume(out) == 0
    said = capsys.readouterr().out.splitlines()
    assert "Recorded already: 45" in said
    assert "Still to make: 35" in said
    assert _resume(out, "--yes") == 0
    assert (claude.starts, claude.of(SECOND)) == (35, dict.fromkeys(waiting, AGAIN))
    assert set(_looks(out).values()) == {"done"}


def test_a_run_of_an_earlier_stage_has_no_second_look(tmp_path, claude):
    out = _run(tmp_path / "out", "--no-second-look")
    before = _results(out)
    _edit(out / "run.yaml", lambda info: info["settings"].pop("second_look"))
    assert _rescore(out, "calibrated_from: null\n") == 0
    assert _resume(out) == 0
    assert claude.of(SECOND) == {}
    assert _results(out) == before
    assert [name for name in _settings(out) if "second" in name] == []


def test_a_damaged_second_look_is_refused_by_name(tmp_path, capsys, claude):
    out = _run(tmp_path / "out", "--jobs", "1")
    lines = _lines(out)
    lines[-1]["answers"].pop()
    text = "".join(json.dumps(line) + "\n" for line in lines)
    (out / "answers.jsonl").write_text(text, encoding="utf-8")
    before = _content(out)
    assert _rescore(out) == 2
    assert f"class '{WEAK}' of 'loans': framework 'd3': run 4 lacks" in capsys.readouterr().err
    assert _content(out) == before


# An early end


def _end_at(number: int, how: str) -> Callable[[int], str | None]:
    """What a start does so that no start follows this one."""

    def before(started: int) -> str | None:
        if started >= number and how == "failure":
            return LIMIT
        if started == number and how == "ctrl-c":
            os.kill(os.getpid(), signal.SIGINT)
        return None

    return before


@pytest.mark.parametrize("cut", [CALLS, CALLS + 3], ids=["before", "within"])
@pytest.mark.parametrize("how", ENDS)
def test_an_early_end_writes_the_results_and_a_resume_pays_nothing_twice(
    tmp_path, capsys, claude, how, cut
):
    whole = _run(tmp_path / "whole", "--jobs", "1")
    claude.asked.clear()
    capsys.readouterr()
    out = tmp_path / "out"
    more = ["--max-calls", str(cut)] if how == "cap" else []
    claude.before = _end_at(cut + (how == "failure"), how)
    assert cli.main(command(out, "--yes", "--jobs", "1", *more)) == ENDS[how]

    assert claude.starts == cut + 3 * (how == "failure")
    said, wrong = capsys.readouterr()
    assert said == ""
    assert wrong.endswith(_advice(out))
    assert len(_lines(out)) == RunRecord(out).read_info().calls == cut
    assert {path.name for path in out.iterdir()} == {"run.yaml", "answers.jsonl", *RESULT_FILES}
    assert _looks(out) == {WEAK: "pending"}
    waiting = _by_class(out)[WEAK]
    assert (waiting.band, waiting.assumption, waiting.first) == ("weak", f"So says {FIRST}.", None)
    before = _results(out)
    assert _rescore(out) == 0
    assert _results(out) == before

    claude.before = lambda number: None
    claude.asked.clear()
    assert _resume(out, "--yes") == 0
    assert (claude.starts, claude.of(SECOND)) == (45 - cut, {WEAK: 45 - cut})
    assert _results(out) == _results(whole)
    assert {line["key"] for line in _lines(out)} == {line["key"] for line in _lines(whole)}


def test_a_cut_second_look_in_the_mode_question_goes_on(tmp_path, claude):
    more = ("--mode", "question", "--runs", "1")
    whole = _run(tmp_path / "whole", *more)
    due = claude.starts
    claude.asked.clear()
    out = _run(tmp_path / "out", *more, "--max-calls", str(due - 1))
    assert _looks(out) == {WEAK: "pending"}
    assert _resume(out, "--yes") == 0
    assert claude.starts == due
    assert _results(out) == _results(whole)


def test_an_early_end_of_the_first_look_leaves_no_results(tmp_path, claude):
    out = _run(tmp_path / "out", "--max-calls", "39")
    assert {path.name for path in out.iterdir()} == {"run.yaml", "answers.jsonl"}
    assert _resume(out, "--yes") == 0
    assert (claude.starts, _looks(out)) == (CALLS + AGAIN, {WEAK: "done"})


@pytest.mark.parametrize("jobs", ["1", "6"])
def test_the_starts_of_both_looks_never_pass_the_cap(tmp_path, claude, jobs):
    claude.before = lambda number: LIMIT if number in (20, 42) else None  # a repeat in each look
    out = _run(tmp_path / "out", "--jobs", jobs, "--max-calls", "44")
    assert claude.starts == 44
    assert _looks(out) == {WEAK: "pending"}


def test_unreadable_calls_in_a_row_count_over_both_looks(tmp_path, capsys, claude):
    claude.weak = {}
    claude.before = lambda number: NOTHING_READABLE if number > 37 else None
    out = tmp_path / "out"
    assert cli.main(command(out, "--yes", "--jobs", "1")) == 3
    assert "5 calls in a row" in capsys.readouterr().err
    assert claude.starts == 37 + 5 * 2  # three calls of the first look, two of the second
    assert _looks(out) == {"CardStanding": "pending"}


def test_a_cut_resume_that_writes_the_results_removes_the_old_scores(tmp_path, capsys, claude):
    out = _run(tmp_path / "out", "--jobs", "1")
    assert _rescore(out, ALL_WEAK) == 0
    (out / "scores.md").write_text("old", encoding="utf-8")
    capsys.readouterr()
    assert _resume(out, "--yes", "--max-calls", "5") == 0
    assert not (out / "scores.md").exists()
    assert "scores.md is removed" in capsys.readouterr().err
    assert Counter(_looks(out).values()) == {"done": 2, "pending": 6}


# The announcement


def test_the_second_look_has_a_line_of_its_own_in_the_announcement(tmp_path, capsys, claude):
    assert cli.main(command(tmp_path / "out")) == 0
    assert capsys.readouterr().out.splitlines()[1:4] == [
        "Calls: 8 classes x 1 framework x 5 runs = 40",
        f"Second look: at most as many again with {SECOND}: 40",
        "Calls in all: at most 80",
    ]
    assert cli.main(command(tmp_path / "out", "--no-second-look")) == 0
    said = capsys.readouterr().out
    assert "again" not in said
    assert "in all" not in said


def test_a_resume_announces_what_is_left_of_both_looks(tmp_path, capsys, claude):
    out = _run(tmp_path / "out", "--max-calls", "10")
    capsys.readouterr()
    assert _resume(out) == 0
    assert capsys.readouterr().out.splitlines()[1:6] == [
        "Calls: 8 classes x 1 framework x 5 runs = 40",
        f"Second look: at most as many again with {SECOND}: 40",
        "Calls in all: at most 80",
        "Recorded already: 10",
        "Still to make: at most 70",
    ]

    assert _resume(out, "--yes", "--max-calls", "33") == 0
    capsys.readouterr()
    assert _resume(out) == 0
    assert capsys.readouterr().out.splitlines()[1:6] == [
        "Calls: 8 classes x 1 framework x 5 runs = 40",
        f"Second look: at the weak results only, with {SECOND}: 5",
        "Calls in all: 45",
        "Recorded already: 43",
        "Still to make: 2",
    ]


# The reports and the scores


def test_the_reports_tell_the_look_behind_a_result(tmp_path, claude):
    out = _run(tmp_path / "out")
    brief = (out / "report.md").read_text(encoding="utf-8").splitlines()
    [head] = [row for row in brief if row.startswith("| Class | Best")]
    [row] = [row for row in brief if row.startswith(f"| {WEAK} ")]
    [other] = [row for row in brief if row.startswith("| BookCopy ")]
    assert head.startswith("| Class | Best category | Band | Second look | Runner-up |")
    assert [text.split(" | ")[2:4] for text in (row, other)] == [["firm", "done"], ["firm", "none"]]

    detail = (out / "report-detail.md").read_text(encoding="utf-8")
    own = detail.split(f"## {WEAK} (loans)")[1].split("\n## ")[0]
    assert HEADING in own
    second, first = own.split(f"{HEADING}: the first look")
    assert f"- Second look: done, with {SECOND}; the first look follows" in second
    assert "- Band: firm" in second
    assert f"Run 4: yes. Reason: So says {SECOND}." in second
    assert FIRST not in second
    assert "- Band: **weak**" in first
    assert f"Run 4: probably no. Reason: So says {FIRST}." in first
    assert SECOND not in first
    assert detail.count("Second look") == detail.count("the first look\n") == 1


def test_the_reports_tell_that_a_second_look_is_pending(tmp_path, claude):
    out = _run(tmp_path / "out", "--max-calls", "42")
    brief = (out / "report.md").read_text(encoding="utf-8").splitlines()
    [row] = [row for row in brief if row.startswith(f"| {WEAK} ")]
    assert row.split(" | ")[2:4] == ["**weak**", "pending"]
    detail = (out / "report-detail.md").read_text(encoding="utf-8")
    assert detail.count("- Second look: pending; this is the result of the first look") == 1
    assert SECOND not in detail


def test_the_detail_of_tags_has_both_looks(tmp_path, claude):
    more = ("--framework", "ontoclean", "--class", WEAK, "--runs", "1")
    out = _run(tmp_path / "out", *more)
    first_part = (out / "report-detail.md").read_text(encoding="utf-8").split("(ontoclean, ")[1:]
    assert [f"So says {SECOND}." in part for part in first_part] == [True, False]
    assert [f"So says {FIRST}." in part for part in first_part] == [False, True]


def test_a_report_without_a_second_look_has_no_word_of_it(tmp_path, claude):
    claude.weak = {}
    out = _run(tmp_path / "out")
    assert "econd look" not in "".join((out / name).read_text("utf-8") for name in RESULT_FILES[1:])


def test_the_scores_use_the_answers_of_the_look_that_gave_the_result(tmp_path, claude):
    out = _run(tmp_path / "out")
    gold = tmp_path / "gold.yaml"
    entry = {"class": WEAK, "framework": "d3", "categories": [_by_class(out)[WEAK].best]}
    head = {
        "model": "Lending library",
        "model_version": "1.0",
        "labelled_by": "invented",
        "labelled_on": "2026-12-29",
        "checked_by": "invented",
    }
    gold.write_text(yaml.safe_dump({**head, "entries": [entry]}), encoding="utf-8")

    def questions() -> list[str]:
        assert cli.main(["score", str(out), "--gold", str(gold)]) == 0
        text = (out / "scores.md").read_text(encoding="utf-8")
        return [row for row in text.splitlines() if row.startswith("| d3 |")]

    rows = questions()
    assert rows
    assert all("1 of 1" in row for row in rows)
    table = tmp_path / "table.md"
    given = ["compare", str(out), str(out), "--gold", str(gold), "--out", str(table)]
    assert cli.main(given) == 0
    assert "0 of 1" not in "".join(
        row for row in table.read_text("utf-8").splitlines() if "d3" in row
    )

    lines = [line for line in _lines(out) if (line["look"], line["run"]) != (2, 4)]
    text = "".join(json.dumps(line) + "\n" for line in lines)
    (out / "answers.jsonl").write_text(text, encoding="utf-8")
    _edit(out / "run.yaml", lambda info: info.update(calls=len(lines)))
    assert _rescore(out) == 0
    assert _looks(out) == {WEAK: "pending"}
    assert any("0 of 1" in row for row in questions())
