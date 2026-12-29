"""The files of a run of concept-classification: written, read back, and refused when broken."""

import json
import sys
from collections.abc import Callable
from dataclasses import asdict, replace
from datetime import date, datetime, timezone
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier import __version__
from classifier.adapters.run_record import RecordError, RunRecord, default_folder
from classifier.domain.results import (
    AnswerLine,
    RecordedAnswer,
    RecordedTreeAnswer,
    ResultLine,
    TagLine,
    TreeLine,
)
from classifier.domain.settings import WALK_PROMPT, RunInfo, WalkSettings

RUN_YAML = {
    "tool_version": __version__,
    "prompt_version": "walk-1",
    "settings": {
        "mode": "walk",
        "runs": 1,
        "seed": 0,
        "answerer": "scripted",
        "answers": "/library/answers.yaml",
        "answers_sha256": "cd34",
    },
    "model": {"files": ["/library/loans.yaml", "/library/people.yaml"], "sha256": "ab12"},
    "frameworks": [{"id": "toy", "version": "1.0"}],
    "classes": [
        {"name": "BookCopy", "module": "loans", "parents": []},
        {"name": "YoungReader", "module": "people", "parents": ["LibraryReader"]},
    ],
    "answered_by": "scripted",
    "started": "2026-12-29T10:00:00Z",
    "ended": None,
    "calls": None,
}
INFO = RunInfo.model_validate(RUN_YAML)

ANSWER = AnswerLine(
    key="k1",
    label="BookCopy",
    module="loans",
    framework="toy",
    framework_version="1.0",
    mode="walk",
    run=0,
    look=1,
    model="scripted",
    answers=(RecordedAnswer("q1", "No", "low", 'Séparé\u2028in "two"\nlines'),),
)
SECOND = replace(ANSWER, key="k2")

TAGS = {"stable": TagLine("+"), "whole": TagLine("-", "+", "weak", scores={"-": 0.6, "+": 0.4})}
WALKED = ResultLine("BookCopy", "loans", "toy", "thing", tags=TAGS)
SCORED = ResultLine(
    label="YoungReader",
    module="people",
    framework="toy",
    best="thing",
    runner_up="event",
    band="weak",
    deciding=0.5,
    weakest=0.25,
    share=0.8,
    assumption="it can be touched",
    outside="No",
    weakest_step="q1: Yes",
    scores={"thing": 0.6, "event": 0.4},
    missing=("q2",),
    second_look="done",
    first=WALKED,
)


@pytest.fixture
def record(tmp_path) -> RunRecord:
    return RunRecord.create(tmp_path / "runs" / "one")


def _names(folder: Path) -> set[str]:
    return {path.name for path in folder.iterdir()}


def test_run_yaml_holds_the_run_from_its_start_to_its_end(record):
    record.write_info(INFO)
    path = record.folder / "run.yaml"
    assert yaml.safe_load(path.read_text(encoding="utf-8")) == RUN_YAML
    assert record.read_info() == INFO

    ended = INFO.model_copy(
        update={"ended": datetime(2026, 12, 29, 11, tzinfo=timezone.utc), "calls": 3}
    )
    record.write_info(ended)
    assert record.read_info() == ended
    assert _names(record.folder) == {"run.yaml", "answers.jsonl"}


def test_the_settings_of_the_walk_have_their_defaults():
    settings = WalkSettings(
        mode="walk", answerer="scripted", answers="/library/answers.yaml", answers_sha256="cd34"
    )
    assert settings == INFO.settings
    assert INFO.prompt_version == WALK_PROMPT


UNFIT = "settings.walk: Value error"  # of a setting that does not go with the answerer
BROKEN: dict[str, tuple[Callable[[dict], object], str]] = {
    "unknown-mode": (lambda d: d["settings"].update(mode="guess"), "settings"),
    "two-runs-of-a-walk": (lambda d: d["settings"].update(runs=2), "settings.walk.runs"),
    "unknown-setting": (lambda d: d["settings"].update(speed=6), "settings.walk.speed"),
    "no-answers-file": (lambda d: d["settings"].pop("answers"), f"{UNFIT}, answers"),
    "model-of-a-file": (lambda d: d["settings"].update(model="haiku"), f"{UNFIT}, model"),
    "model-an-option": (lambda d: d["settings"].update(model="--x"), "settings.walk.model"),
    "no-model": (lambda d: d["settings"].update(answerer="claude"), f"{UNFIT}, model"),
    "no-job": (lambda d: d["settings"].update(jobs=0), "settings.walk.jobs"),
    "relative-answers": (lambda d: d["settings"].update(answers="a.yaml"), "settings.walk.answers"),
    "relative-model": (lambda d: d["model"].update(files=["loans.yaml"]), "model.files.0"),
    "no-hash": (lambda d: d["model"].pop("sha256"), "model.sha256"),
    "version-a-number": (lambda d: d["frameworks"][0].update(version=1.0), "frameworks.0.version"),
    "no-start": (lambda d: d.pop("started"), "started"),
}


@pytest.mark.parametrize(("break_it", "where"), BROKEN.values(), ids=BROKEN.keys())
def test_a_broken_field_of_run_yaml_is_named(record, break_it, where):
    data = yaml.safe_load(yaml.safe_dump(RUN_YAML))
    break_it(data)
    path = record.folder / "run.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    with pytest.raises(RecordError) as error:
        record.read_info()
    assert str(error.value).startswith(f"{path}: {where}: ")


@pytest.mark.parametrize("content", [None, b"", b"- a", b"a: [", b"\xff"])
def test_a_run_yaml_that_is_absent_or_no_mapping_is_named(record, content):
    if content is not None:
        (record.folder / "run.yaml").write_bytes(content)
    with pytest.raises(RecordError, match=r"run\.yaml"):
        record.read_info()


def test_each_answer_is_one_line_with_the_fields_of_the_record(record):
    record.append_answer(ANSWER)
    path = record.folder / "answers.jsonl"
    assert path.read_bytes().count(b"\n") == 1  # on the disk before the next call
    record.append_answer(SECOND)
    assert record.read_answers() == [ANSWER, SECOND]
    assert json.loads(path.read_bytes().split(b"\n")[0]) == {
        "key": "k1",
        "class": "BookCopy",
        "module": "loans",
        "framework": "toy",
        "framework_version": "1.0",
        "mode": "walk",
        "run": 0,
        "look": 1,
        "model": "scripted",
        "answers": [
            {
                "id": "q1",
                "choice": "No",
                "confidence": "low",
                "reason": 'Séparé\u2028in "two"\nlines',
            }
        ],
    }
    assert "Séparé" in path.read_text(encoding="utf-8")


def test_a_call_of_a_whole_tree_is_one_line_with_the_words_of_each_question(record):
    answers = (
        RecordedTreeAnswer("q2", ("yes", None), "it lasts"),
        RecordedTreeAnswer("q1", ("no",), "it is lent"),
    )
    line = TreeLine(
        "k1", "BookCopy", "loans", "toy", "1.0", "tree", 3, 2, "scripted", answers=answers
    )
    record.append_answer(line)
    assert record.read_tree_answers() == [line]
    written = json.loads((record.folder / "answers.jsonl").read_bytes())
    assert (written["class"], written["mode"]) == ("BookCopy", "tree")
    assert (written["run"], written["look"]) == (3, 2)
    assert written["answers"] == [
        {"id": "q2", "words": ["yes", None], "reason": "it lasts"},
        {"id": "q1", "words": ["no"], "reason": "it is lent"},
    ]


@pytest.mark.parametrize(
    ("cut", "kept"),
    [(-30, [ANSWER]), (-1, [ANSWER, SECOND]), (None, [ANSWER, SECOND])],
    ids=["within-the-line", "before-its-end-mark", "nothing"],
)
@pytest.mark.parametrize("ending", [b"", b"\n"], ids=["open", "ended"])
def test_a_cut_last_line_is_dropped_and_the_next_answer_starts_a_line(record, cut, kept, ending):
    for line in (ANSWER, SECOND):
        record.append_answer(line)
    path = record.folder / "answers.jsonl"
    left = path.read_bytes()[:cut]
    path.write_bytes(left if left.endswith(b"\n") else left + ending)
    before = path.read_bytes()

    again = RunRecord(record.folder)
    assert again.read_answers() == kept
    assert path.read_bytes() == before  # reading changes nothing
    third = replace(ANSWER, key="k3")
    again.append_answer(third)
    assert RunRecord(record.folder).read_answers() == [*kept, third]


def test_a_run_that_was_never_answered_has_no_answers(record):
    assert record.read_answers() == []


@pytest.mark.parametrize(
    "broken", [b'{"key": "k', b"", b"[1]", b'{"key": "k1"}'], ids=["cut", "empty", "list", "fields"]
)
def test_a_broken_line_before_the_last_is_named(record, broken):
    record.append_answer(ANSWER)
    path = record.folder / "answers.jsonl"
    line = path.read_bytes()
    path.write_bytes(line + broken + b"\n" + line)
    with pytest.raises(RecordError) as error:
        record.read_answers()
    assert str(error.value).startswith(f"{path}: line 2: ")


NESTED = b"[" * 100_000
LONE_SURROGATE = b"\\ud800"  # as JSON may name it; no UTF-8 text can hold it


@pytest.mark.parametrize("end", [b"", b"\n"], ids=["open", "ended"])
@pytest.mark.parametrize("place", ["reason", "field", "nested"])
def test_a_last_answer_that_no_file_can_hold_is_named_and_kept(record, place, end):
    record.append_answer(ANSWER)
    record.append_answer(SECOND)
    path = record.folder / "answers.jsonl"
    first, second = path.read_bytes().splitlines()
    broken = {
        "reason": second.replace(b"lines", LONE_SURROGATE),
        "field": second.replace(b'"key"', b'"' + LONE_SURROGATE + b'": 1, "key"'),
        "nested": NESTED,
    }[place]
    path.write_bytes(first + b"\n" + broken + end)
    before = path.read_bytes()

    again = RunRecord(record.folder)
    with pytest.raises(RecordError) as error:
        again.read_answers()
    assert str(error.value).startswith(f"{path}: line 2: ")
    str(error.value).encode()  # it can be printed
    assert again.count_answers() == 2
    assert path.read_bytes() == before


@pytest.mark.parametrize("name", [b"BookCopy", b"NESTED"])
def test_a_result_that_no_file_can_hold_is_named(record, name):
    record.write_results([SCORED, WALKED])
    path = record.folder / "results.jsonl"
    first, second = path.read_bytes().splitlines()
    second = NESTED if name == b"NESTED" else second.replace(name, LONE_SURROGATE)
    path.write_bytes(first + b"\n" + second + b"\n")
    with pytest.raises(RecordError, match=r"results\.jsonl: line 2: "):
        record.read_results()


def test_results_of_an_older_version_have_no_failed_ask(record):
    record.write_results([WALKED, SCORED])
    path = record.folder / "results.jsonl"
    text = path.read_text(encoding="utf-8")
    older = text.replace(', "failed": false', "")
    assert older != text
    path.write_text(older, encoding="utf-8")
    assert record.read_results() == [WALKED, SCORED]


def test_results_of_an_older_version_have_no_least_certain_step(record):
    record.write_results([WALKED])
    path = record.folder / "results.jsonl"
    text = path.read_text(encoding="utf-8")
    older = text.replace(', "weakest_step": null', "")
    assert older != text
    path.write_text(older, encoding="utf-8")
    assert record.read_results() == [WALKED]


def test_the_results_are_read_back_as_written_with_every_field(record):
    record.write_results([WALKED, SCORED])
    assert record.read_results() == [WALKED, SCORED]
    first, second = (
        json.loads(line) for line in (record.folder / "results.jsonl").read_bytes().splitlines()
    )
    empty = ("runner_up", "band", "deciding", "weakest", "share", "assumption", "outside", "first")
    assert first == {
        "class": "BookCopy",
        "module": "loans",
        "framework": "toy",
        "best": "thing",
        **dict.fromkeys(empty),
        "weakest_step": None,
        "scores": {},
        "missing": [],
        "second_look": "none",
        "tags": {name: asdict(tag) for name, tag in TAGS.items()},
        "failed": False,
    }
    assert first["tags"]["stable"] == {
        "best": "+",
        **dict.fromkeys(("runner_up", "band", "deciding", "weakest", "share", "assumption")),
        "scores": {},
        "missing": False,
        "failed": False,
    }
    assert second["first"] == first


def test_a_run_without_results_is_unfinished(record):
    with pytest.raises(RecordError, match=r"one: .*not finished"):
        record.read_results()


def test_a_broken_result_is_named(record):
    record.write_results([WALKED])
    path = record.folder / "results.jsonl"
    path.write_bytes(path.read_bytes() + b'{"class": "Book')
    with pytest.raises(RecordError, match=r"results\.jsonl: line 2: "):
        record.read_results()


@pytest.mark.parametrize("kind", ["folder", "file", "dangling-link"])
def test_a_run_folder_that_exists_is_refused(tmp_path, kind):
    folder = tmp_path / "one"
    if kind == "folder":
        folder.mkdir()
    elif kind == "file":
        folder.touch()
    else:
        folder.symlink_to(tmp_path / "nowhere")
    with pytest.raises(RecordError, match="one exists.*another name"):
        RunRecord.create(folder)
    assert _names(tmp_path) == {"one"}


def test_the_default_folder_is_beside_the_first_model_file(tmp_path):
    day = date(2026, 12, 29)
    expected = tmp_path / "classification" / "runs" / "2026-12-29-first try"
    assert default_folder(tmp_path, "first try", day) == expected
    assert default_folder(tmp_path / "loans.yaml", "first try", day) == expected


@pytest.mark.parametrize("name", ["", ".", "..", "a/b", "/a", "a/", "a\\b"])
def test_a_name_that_is_no_folder_name_is_refused(tmp_path, name):
    with pytest.raises(RecordError, match="--name"):
        default_folder(tmp_path, name, date(2026, 12, 29))
