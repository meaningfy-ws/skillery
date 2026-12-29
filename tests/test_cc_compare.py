"""The scores of one run and the comparison of several: their text, and the two commands."""

import shutil
import sys
from collections.abc import Callable
from hashlib import sha256
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.scores_report import comparison_text, scores_text
from classifier.entrypoints import cli
from classifier.services.compare import CompareError, RunFacts, compare
from classifier.services.gold import GoldScores, GoldSet, QuestionScore, Ratio, Scores

FIX = Path(__file__).resolve().parent / "fixtures" / "concept_classification"
MODEL = FIX / "model"
ANSWERS = FIX / "answers-d3-walk.yaml"
GOLD_FILE = FIX / "gold.yaml"

GOLD = GoldSet.model_validate(
    {
        "model": "Lending library",
        "model_version": "1.0",
        "labelled_by": "A. *Reader*",
        "labelled_on": "2026-12-29",
        "checked_by": "B. Reader",
        "entries": [],
    }
)
GOLD_SCORES = GoldScores(
    best_right=Ratio(4, 7),
    best_or_runner_up_right=Ratio(5, 7),
    questions=(QuestionScore("d3", "1.1#2", Ratio(2, 4)), QuestionScore("d3", "1.4", Ratio(0, 0))),
    wrong_marked_weak=Ratio(1, 3),
    firm_right=Ratio(0, 0),
    none_fits=Ratio(1, 2),
    not_scored={"gist": 2, "rea": 1},
)
SCORES = Scores(Ratio(3, 8), Ratio(2, 8), 0.7, 40, GOLD_SCORES)
WITHOUT_GOLD = Scores(Ratio(1, 8), Ratio(0, 8), None, 52, None)


def _facts(name: str = "first", **changes) -> RunFacts:
    facts = {
        "model_sha256": "abc",
        "classes": frozenset({("Copy", "loans"), ("Reader", "people")}),
        "settings": {"mode": "walk", "seed": "0"},
        "frameworks": {"d3": "1"},
    }
    return RunFacts(name=name, **{**facts, **changes})


def test_the_scores_are_written_in_plain_words():
    assert (
        scores_text("first_run", SCORES, GOLD)
        == r"""# Scores: first_run

Gold set: Lending library, version 1.0. Labelled by A. \*Reader\* on 2026-12-29, checked by B. Reader.

| Figure | Value |
|---|---|
| No category | 3 of 8 (38%) |
| Weak | 2 of 8 (25%) |
| Mean share of runs that agree | 0.70 |
| Calls | 40 |
| Best category right | 4 of 7 (57%) |
| Best category or runner-up right | 5 of 7 (71%) |
| Wrong ones marked weak | 1 of 3 (33%) |
| Firm ones right | none to count |
| "None fits" entries left without a category or weak | 1 of 2 (50%) |

Entries not scored, because the run did not use their framework: gist 2, rea 1.

## Questions on the gold paths

| Framework | Question | Answers along the gold path |
|---|---|---|
| d3 | 1.1#2 | 2 of 4 (50%) |
| d3 | 1.4 | none to count |
"""
    )


def test_only_the_settings_that_differ_are_kept_with_the_frameworks_as_one():
    comparison = compare(
        [
            (_facts(frameworks={"d3": "1", "gist": "2"}), SCORES),
            (_facts(frameworks={"gist": "2", "d3": "1"}, settings={"mode": "walk"}), SCORES),
        ]
    )
    assert comparison.settings == ("seed",)
    assert [row.settings for row in comparison.rows] == [("0",), (None,)]

    other = compare([(_facts(), SCORES), (_facts(frameworks={"d3": "2", "rea": "1"}), SCORES)])
    assert other.settings == ("frameworks",)
    assert [row.settings for row in other.rows] == [("d3 1",), ("d3 2, rea 1",)]


@pytest.mark.parametrize(
    "change",
    [{"model_sha256": "def"}, {"classes": frozenset({("Copy", "people"), ("Reader", "people")})}],
    ids=["another-model", "a-class-of-another-module"],
)
def test_a_run_unlike_the_first_is_not_comparable(change):
    comparison = compare([(_facts(), SCORES), (_facts(**change), SCORES), (_facts(), SCORES)])
    assert [row.comparable for row in comparison.rows] == [True, False, True]


@pytest.mark.parametrize("count", [0, 1])
def test_fewer_than_two_runs_are_refused(count):
    with pytest.raises(CompareError, match="two runs"):
        compare([(_facts(), SCORES)] * count)


def test_runs_of_one_name_keep_their_own_rows_and_one_without_gold_says_so():
    runs = [
        (_facts(settings={"answers": "a|b.yaml"}), SCORES),
        (_facts(settings={}, model_sha256="def"), WITHOUT_GOLD),
    ]
    assert (
        comparison_text(compare(runs))
        == r"""# Comparison of runs

| Run | No category | Weak | Mean share of runs that agree | Calls | Best category right | Best category or runner-up right | Wrong ones marked weak | Firm ones right | "None fits" entries left without a category or weak | Entries not scored, by framework | Setting: answers |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1. first | 3 of 8 (38%) | 2 of 8 (25%) | 0.70 | 40 | 4 of 7 (57%) | 5 of 7 (71%) | 1 of 3 (33%) | none to count | 1 of 2 (50%) | gist 2, rea 1 | a\|b.yaml |
| 2. first (not comparable) | 1 of 8 (12%) | 0 of 8 (0%) | none | 52 | not scored | not scored | not scored | not scored | not scored | not scored | not recorded |
"""
    )


def test_without_gold_there_is_no_gold_column():
    text = comparison_text(compare([(_facts("a"), WITHOUT_GOLD), (_facts("b"), WITHOUT_GOLD)]))
    header = text.splitlines()[2]
    assert header == "| Run | No category | Weak | Mean share of runs that agree | Calls |"
    assert "No setting differs." in text


def _run(folder: Path, *more: str, model: Path = MODEL, answers: Path = ANSWERS) -> Path:
    command = ["run", str(model), "--framework", "d3", "--mode", "walk", "--out", str(folder)]
    assert cli.main([*command, "--answers", str(answers), *more]) == 0
    return folder


def _score(run: Path, gold: Path = GOLD_FILE) -> int:
    return cli.main(["score", str(run), "--gold", str(gold)])


def _compare(out: Path, *runs: Path, gold: Path | None = GOLD_FILE) -> int:
    more = ["--gold", str(gold)] if gold else []
    return cli.main(["compare", *map(str, runs), *more, "--out", str(out)])


def _content(folder: Path) -> dict[str, bytes | None]:
    return {
        str(path.relative_to(folder)): path.read_bytes() if path.is_file() else None
        for path in folder.rglob("*")
    }


def _edit(path: Path, change: Callable[[dict], object]) -> None:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(yaml.safe_dump(data), encoding="utf-8")


def _table(path: Path) -> list[list[str]]:
    """The cells of the first table of a file, without the line below its header."""
    lines = path.read_text(encoding="utf-8").splitlines()
    rows = [line.strip("| ").split(" | ") for line in lines if line.startswith("|")]
    return [rows[0], *rows[2:]]


def test_score_writes_the_figures_in_the_run_folder_without_the_model(tmp_path, capsys):
    """Scenario: A gold file gives the scores of a run."""
    model = tmp_path / "model"
    shutil.copytree(MODEL, model)
    run = _run(tmp_path / "first", model=model)
    shutil.rmtree(model)
    before = _content(tmp_path)
    capsys.readouterr()

    assert _score(run) == 0

    assert capsys.readouterr().out == f"{run / 'scores.md'}\n"
    text = (run / "scores.md").read_text(encoding="utf-8")
    assert _content(tmp_path) == {**before, "first/scores.md": text.encode()}
    expected = (
        "# Scores: first",
        "| No category | 3 of 8 (38%) |",
        "| Weak | 0 of 8 (0%) |",
        "| Best category right | 4 of 7 (57%) |",
        '| "None fits" entries left without a category or weak | 1 of 1 (100%) |',
        "| d3 | 1 | 6 of 6 (100%) |",  # the class with no definition was not asked
        "| d3 | 1.1.2 | 3 of 4 (75%) |",  # one "cannot tell"
        "| d3 | 1.2 | 0 of 1 (0%) |",
        "| d3 | 1.2.2 | none to count |",
    )
    assert [line for line in expected if line not in text.splitlines()] == []

    (run / "scores.md").write_text("old", encoding="utf-8")
    assert _score(run) == 0
    assert (run / "scores.md").read_text(encoding="utf-8") == text


@pytest.mark.parametrize(
    ("change", "named"),
    [
        ({"class": "Bookshop"}, "entry 1 (class 'Bookshop', framework 'd3')"),
        ({"categories": ["book"]}, "entry 1 (class 'BookCopy', framework 'd3')"),
        ({"tag": "t"}, "entry 1 (class 'BookCopy', framework 'd3')"),
    ],
    ids=["class", "category", "field"],
)
def test_a_wrong_gold_entry_is_named_with_its_file(tmp_path, capsys, change, named):
    run = _run(tmp_path / "first")
    gold = tmp_path / "labels.yaml"
    shutil.copy(GOLD_FILE, gold)
    _edit(gold, lambda data: data["entries"][0].update(change))
    before = _content(tmp_path)

    assert _score(run, gold) == 2

    assert f"{gold}: {named}" in capsys.readouterr().err
    assert _content(tmp_path) == before


def _drop_first_result(run: Path) -> None:
    results = run / "results.jsonl"
    results.write_bytes(results.read_bytes().split(b"\n", 1)[1])


BROKEN_RUNS: dict[str, tuple[Callable[[Path], object], tuple[str, ...]]] = {
    "no-run": (lambda run: (run / "run.yaml").unlink(), ("run.yaml",)),
    "no-results": (lambda run: (run / "results.jsonl").unlink(), ("not finished",)),
    "no-end": (
        lambda run: _edit(run / "run.yaml", lambda data: data.update(calls=None)),
        ("not finished",),
    ),
    "a-result-missing": (_drop_first_result, ("results.jsonl", "run.yaml")),
    "another-framework-version": (
        lambda run: _edit(run / "run.yaml", lambda d: d["frameworks"][0].update(version="0.9")),
        ("d3", "version 0.9", "version 1"),
    ),
}


@pytest.mark.parametrize(("break_it", "named"), BROKEN_RUNS.values(), ids=BROKEN_RUNS.keys())
def test_a_run_that_cannot_be_scored_is_refused(tmp_path, capsys, break_it, named):
    run = _run(tmp_path / "first")
    break_it(run)
    before = _content(tmp_path)

    assert _score(run) == 2

    error = capsys.readouterr().err
    assert [part for part in (str(run), *named) if part not in error] == []
    assert _content(tmp_path) == before


def test_compare_puts_two_runs_in_one_table_with_the_settings_that_differ(tmp_path, capsys):
    """Scenario: Two runs are compared in one table."""
    other = tmp_path / "other.yaml"
    shutil.copy(ANSWERS, other)
    _edit(other, lambda data: data["BookCopy"]["1.1"].update(choice="Yes"))
    runs = [_run(tmp_path / "first"), _run(tmp_path / "second", answers=other)]
    before = _content(tmp_path)
    capsys.readouterr()
    out = tmp_path / "comparison.md"

    assert _compare(out, *runs) == 0

    assert capsys.readouterr().out == f"{out}\n"
    assert _content(tmp_path) == {**before, "comparison.md": out.read_bytes()}
    header, first, second = _table(out)
    assert [name for name in header if name.startswith("Setting")] == [
        "Setting: answers",
        "Setting: answers_sha256",
    ]
    assert (first[0], first[-2]) == ("1. first", str(ANSWERS))
    assert (second[0], second[-2]) == ("2. second", str(other))
    right = header.index("Best category right")
    assert (first[right], second[right]) == ("4 of 7 (57%)", "3 of 7 (43%)")

    assert _compare(tmp_path / "without.md", *runs, gold=None) == 0
    assert _table(tmp_path / "without.md")[0] == [
        *header[: header.index("Calls") + 1],
        *header[-2:],
    ]


def test_a_run_on_another_model_or_other_classes_is_marked_and_not_scored(tmp_path):
    changed = tmp_path / "model"
    shutil.copytree(MODEL, changed)
    with (changed / "loans.yaml").open("a", encoding="utf-8") as file:
        file.write("# changed\n")
    runs = [
        _run(tmp_path / "first"),
        _run(tmp_path / "changed", model=changed),
        _run(tmp_path / "fewer", "--class", "BookCopy"),
    ]

    assert _compare(tmp_path / "comparison.md", *runs) == 0

    header, *rows = _table(tmp_path / "comparison.md")
    right = header.index("Best category right")
    assert [(row[0], row[right]) for row in rows] == [
        ("1. first", "4 of 7 (57%)"),
        ("2. changed (not comparable)", "not scored"),
        ("3. fewer (not comparable)", "not scored"),
    ]


def test_an_answers_file_edited_between_two_runs_is_a_difference(tmp_path):
    answers = tmp_path / "answers.yaml"
    shutil.copy(ANSWERS, answers)
    first = _run(tmp_path / "first", answers=answers)
    hashes = [sha256(answers.read_bytes()).hexdigest()]
    _edit(answers, lambda data: data["BookCopy"]["1.1"].update(choice="Yes"))
    second = _run(tmp_path / "second", answers=answers)
    hashes.append(sha256(answers.read_bytes()).hexdigest())

    assert _compare(tmp_path / "comparison.md", first, second, gold=None) == 0

    header, *rows = _table(tmp_path / "comparison.md")
    settings = [name for name in header if name.startswith("Setting")]
    assert settings == ["Setting: answers_sha256"]
    assert [row[-1] for row in rows] == hashes


def test_entries_of_a_framework_the_runs_did_not_use_are_shown(tmp_path):
    gold = tmp_path / "gold.yaml"
    shutil.copy(GOLD_FILE, gold)
    run = _run(tmp_path / "first")
    _edit(gold, lambda data: [entry.update(framework="D3") for entry in data["entries"][:3]])

    assert _compare(tmp_path / "all.md", run, run) == 0
    assert _compare(tmp_path / "some.md", run, run, gold=gold) == 0

    column = _table(tmp_path / "all.md")[0].index("Entries not scored, by framework")
    assert [row[column] for row in _table(tmp_path / "all.md")[1:]] == ["none", "none"]
    assert [row[column] for row in _table(tmp_path / "some.md")[1:]] == ["D3 3", "D3 3"]


def test_a_gold_file_that_does_not_fit_the_first_run_is_refused(tmp_path, capsys):
    runs = [_run(tmp_path / "fewer", "--class", "BookCopy"), _run(tmp_path / "first")]
    assert _compare(tmp_path / "comparison.md", *runs) == 2
    assert "must fit the run's classes" in capsys.readouterr().err
    assert not (tmp_path / "comparison.md").exists()


def test_compare_never_writes_over_a_file(tmp_path, capsys):
    schema = tmp_path / "loans.yaml"
    shutil.copy(MODEL / "loans.yaml", schema)
    run = _run(tmp_path / "first", model=schema)
    before = _content(tmp_path)
    assert _compare(schema, run, run, gold=None) == 2
    assert f"--out {schema} exists" in capsys.readouterr().err
    assert _content(tmp_path) == before
