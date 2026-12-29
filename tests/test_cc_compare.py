"""The scores of one run and the comparison of several: their text, and the two commands."""

import shutil
import sys
from collections.abc import Callable
from hashlib import sha256
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.report import NOT_CALIBRATED
from classifier.adapters.scores_report import comparison_text, scores_text
from classifier.entrypoints import cli
from classifier.services.compare import CompareError, RunFacts, compare
from classifier.services.gold import GoldScores, GoldSet, QuestionScore, Ratio, Scores

FIX = Path(__file__).resolve().parent / "fixtures" / "concept_classification"
MODEL = FIX / "model"
ANSWERS = FIX / "answers-d3-walk.yaml"
TREE_ANSWERS = FIX / "answers-d3-tree.yaml"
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
SCORES = Scores(Ratio(3, 8), Ratio(1, 8), Ratio(2, 8), 0.7, 40, GOLD_SCORES)
WITHOUT_GOLD = Scores(Ratio(1, 8), Ratio(0, 8), Ratio(0, 8), None, 52, None)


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
| Asking failed | 1 of 8 (12%) |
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


def test_runs_of_one_name_keep_their_own_columns_and_one_without_gold_says_so():
    runs = [
        (_facts(settings={"answers": "a|b.yaml"}), SCORES),
        (_facts(settings={}, model_sha256="def"), WITHOUT_GOLD),
    ]
    assert (
        comparison_text(compare(runs))
        == r"""# Comparison of runs

| Figure | 1. first | 2. first (not comparable) |
|---|---|---|
| No category | 3 of 8 (38%) | 1 of 8 (12%) |
| Asking failed | 1 of 8 (12%) | 0 of 8 (0%) |
| Weak | 2 of 8 (25%) | 0 of 8 (0%) |
| Mean share of runs that agree | 0.70 | none |
| Calls | 40 | 52 |
| Best category right | 4 of 7 (57%) | not scored |
| Best category or runner-up right | 5 of 7 (71%) | not scored |
| Wrong ones marked weak | 1 of 3 (33%) | not scored |
| Firm ones right | none to count | not scored |
| "None fits" entries left without a category or weak | 1 of 2 (50%) | not scored |
| Entries not scored, by framework | gist 2, rea 1 | not scored |
| Setting: answers | a\|b.yaml | not recorded |

The full values of the settings are in the `run.yaml` of each run.
"""
    )


def test_without_gold_there_is_no_gold_row():
    text = comparison_text(compare([(_facts("a"), WITHOUT_GOLD), (_facts("b"), WITHOUT_GOLD)]))
    assert (
        text
        == """# Comparison of runs

| Figure | 1. a | 2. b |
|---|---|---|
| No category | 1 of 8 (12%) | 1 of 8 (12%) |
| Asking failed | 0 of 8 (0%) | 0 of 8 (0%) |
| Weak | 0 of 8 (0%) | 0 of 8 (0%) |
| Mean share of runs that agree | none | none |
| Calls | 52 | 52 |

No setting differs.
"""
    )


@pytest.mark.parametrize(
    ("values", "shown"),
    [
        (("/home/a/one.yaml", "/home/a/two.yaml"), "one.yaml | two.yaml"),
        (("/a/x/one.yaml", "/b/x/one.yaml"), "a/x/one.yaml | b/x/one.yaml"),
        (("/one.yaml", "/a/one.yaml"), "/one.yaml | a/one.yaml"),
        (("/a/one.yaml", "/a/one.yaml", "/a/two.yaml"), "one.yaml | one.yaml | two.yaml"),
        (("ab" * 32, "cd" * 32), "abababab | cdcdcdcd"),
        (("ab" * 32, "ab" * 4 + "c" * 56), "ababababa | ababababc"),
        (("tree", "some/model-1"), "tree | some/model-1"),
    ],
    ids=["paths", "one-file-name", "at-the-root", "equal", "hashes", "one-hash-start", "others"],
)
def test_a_setting_is_shown_as_short_as_still_tells_the_runs_apart(values, shown):
    runs = [(_facts(settings={"value": value}), WITHOUT_GOLD) for value in values]
    assert f"| Setting: value | {shown} |" in comparison_text(compare(runs)).splitlines()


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


def _table(path: Path) -> dict[str, list[str]]:
    """The rows of a comparison: the values of the runs by the first cell, the header included."""
    lines = path.read_text(encoding="utf-8").splitlines()
    rows = [line.strip("| ").split(" | ") for line in lines if line.startswith("| ")]
    return {name: values for name, *values in rows}


def _settings(table: dict[str, list[str]]) -> dict[str, list[str]]:
    return {name: values for name, values in table.items() if name.startswith("Setting")}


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
        "| Weak | none to count |",  # a walk has no bands
        "| Best category right | 4 of 7 (57%) |",
        "| Wrong ones marked weak | none to count |",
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
        ({"tag": "t"}, "entry 1 (class 'BookCopy', framework 'd3', tag 't')"),
        ({"label": "t"}, "entry 1 (class 'BookCopy', framework 'd3')"),
    ],
    ids=["class", "category", "tag", "field"],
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


def _drop_first_answer(run: Path) -> None:
    answers = run / "answers.jsonl"
    answers.write_bytes(answers.read_bytes().split(b"\n", 1)[1])


def _cut_last_answer(run: Path) -> None:
    answers = run / "answers.jsonl"
    answers.write_bytes(answers.read_bytes()[:-20])


ANSWERS_LEFT = "38 of the 39 calls"  # with one line lost
BROKEN_RUNS: dict[str, tuple[Callable[[Path], object], tuple[str, ...]]] = {
    "no-run": (lambda run: (run / "run.yaml").unlink(), ("run.yaml",)),
    "no-results": (lambda run: (run / "results.jsonl").unlink(), ("not finished",)),
    "no-end": (
        lambda run: _edit(run / "run.yaml", lambda data: data.update(calls=None)),
        ("not finished",),
    ),
    "a-result-missing": (_drop_first_result, ("results.jsonl", "run.yaml")),
    "an-answer-missing": (_drop_first_answer, ("answers.jsonl", ANSWERS_LEFT)),
    "the-last-answer-cut": (_cut_last_answer, ("answers.jsonl", ANSWERS_LEFT)),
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


def test_a_run_with_more_answers_than_calls_is_scored(tmp_path):
    """The calls recorded may be those of the last of several starts."""
    run = _run(tmp_path / "first")
    _edit(run / "run.yaml", lambda data: data.update(calls=1))
    assert _score(run) == 0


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
    table = _table(out)
    assert table["Figure"] == ["1. first", "2. second"]
    assert _settings(table) == {
        "Setting: answers": [ANSWERS.name, "other.yaml"],
        "Setting: answers_sha256": [
            sha256(path.read_bytes()).hexdigest()[:8] for path in (ANSWERS, other)
        ],
    }
    assert table["Best category right"] == ["4 of 7 (57%)", "3 of 7 (43%)"]

    assert _compare(tmp_path / "without.md", *runs, gold=None) == 0
    rows = list(table)
    assert list(_table(tmp_path / "without.md")) == [
        *rows[: rows.index("Calls") + 1],
        *_settings(table),
    ]


def test_a_tree_run_is_scored_by_its_averaged_answers(tmp_path):
    """Scenario: A scored run."""
    run = _run(tmp_path / "tree", "--mode", "tree", answers=TREE_ANSWERS)
    assert _score(run) == 0
    text = (run / "scores.md").read_text(encoding="utf-8")
    expected = (
        "| No category | 0 of 8 (0%) |",
        "| Weak | 3 of 8 (38%) |",
        "| Mean share of runs that agree | 0.95 |",
        "| Calls | 40 |",
        "| Best category right | 5 of 7 (71%) |",
        "| Best category or runner-up right | 6 of 7 (86%) |",
        "| Firm ones right | 2 of 2 (100%) |",
        '| "None fits" entries left without a category or weak | 1 of 1 (100%) |',
        "| d3 | 1.1.2.1.2 | 3 of 4 (75%) |",  # ReadingRoom: three runs of five leave the path
        NOT_CALIBRATED,
    )
    assert [line for line in expected if line not in text.splitlines()] == []


def _without_words(answers: dict) -> None:
    for answer in answers.values():
        answer["word"] = "0.9"  # a number is a missing answer


def test_a_class_without_one_answer_counts_as_a_failed_ask(tmp_path):
    answers = tmp_path / "answers.yaml"
    shutil.copy(TREE_ANSWERS, answers)
    _edit(answers, lambda data: _without_words(data["BookCopy"]))
    runs = [
        _run(tmp_path / name, "--mode", "tree", answers=path)
        for name, path in (("lost", answers), ("whole", TREE_ANSWERS))
    ]
    [row] = [
        line
        for line in (runs[0] / "report.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("| BookCopy |")
    ]
    assert "(in doubt, an answer is missing) | **weak** |" in row

    assert _compare(tmp_path / "table.md", *runs) == 0
    table = _table(tmp_path / "table.md")
    assert table["Asking failed"] == ["1 of 8 (12%)", "0 of 8 (0%)"]
    assert table["No category"] == ["0 of 8 (0%)", "0 of 8 (0%)"]
    assert table["Best category right"] == ["4 of 7 (57%)", "5 of 7 (71%)"]


TAG_ROW = "No category, or a tag without a value"
TWO_VALUES = "entries left out, because their tag has two values only"
TAG_GOLD = """\
model: Lending library
model_version: "1.0"
labelled_by: invented
labelled_on: 2026-12-29
checked_by: invented
entries:
  - {class: BookCopy, framework: ontoclean, tag: dependence, categories: [independent]}
  - {class: BookCopy, framework: ontoclean, tag: rigidity, categories: [rigid]}
  - {class: YoungReader, framework: ontoclean, tag: rigidity, categories: [anti-rigid]}
  - {class: CardStanding, framework: ontoclean, tag: unity, none_fits: true}
"""
WALKED_TAGS = {"rigidity": "rigid", "identity": "carries", "unity": "none"}


def _run_tags(folder: Path, mode: str) -> Path:
    """A run under OntoClean; in the mode `walk` BookLoan gets no value for its last tag."""
    answers = FIX / "answers-ontoclean-tree.yaml"
    if mode == "walk":
        names = [name for name in yaml.safe_load(answers.read_text(encoding="utf-8"))]
        script = {name: {**WALKED_TAGS, "dependence": "dependent"} for name in names}
        script["BookLoan"]["dependence"] = "cannot_tell"
        said = {
            name: {
                tag: {"choice": choice, "confidence": "high", "reason": "invented"}
                for tag, choice in tags.items()
            }
            for name, tags in script.items()
        }
        answers = folder.with_suffix(".yaml")
        answers.write_text(yaml.safe_dump(said), encoding="utf-8")
    command = ["run", str(MODEL), "--framework", "ontoclean", "--mode", mode]
    assert cli.main([*command, "--answers", str(answers), "--out", str(folder)]) == 0
    return folder


def test_a_gold_file_with_tags_scores_and_compares_runs_under_ontoclean(tmp_path):
    """Scenario: OntoClean tags"""
    gold = tmp_path / "labels.yaml"
    gold.write_text(TAG_GOLD, encoding="utf-8")
    tree, walk = _run_tags(tmp_path / "tree", "tree"), _run_tags(tmp_path / "walk", "walk")

    assert _score(tree, gold) == 0
    expected = (
        f"| {TAG_ROW} | 0 of 8 (0%) |",
        "| Weak | 1 of 8 (12%) |",
        "| Mean share of runs that agree | 1.00 |",
        "| Best category right | 2 of 3 (67%) |",
        f"| Best category or runner-up right | 2 of 2 (100%); {TWO_VALUES}: 1 |",
        "| Firm ones right | 2 of 2 (100%) |",
        '| "None fits" entries left without a category or weak | 1 of 1 (100%) |',
        "| ontoclean | rigidity | 1 of 2 (50%) |",
        "| ontoclean | dependence | 1 of 1 (100%) |",
    )
    lines = (tree / "scores.md").read_text(encoding="utf-8").splitlines()
    assert [line for line in expected if line not in lines] == []

    assert _compare(tmp_path / "with.md", tree, walk, gold=gold) == 0
    table = _table(tmp_path / "with.md")
    # the class without a definition and the one with a "cannot tell"
    assert table[TAG_ROW] == ["0 of 8 (0%)", "2 of 8 (25%)"]
    assert table["Best category right"] == ["2 of 3 (67%)", "1 of 3 (33%)"]
    assert table["Best category or runner-up right"] == [
        f"2 of 2 (100%); {TWO_VALUES}: 1",
        f"1 of 2 (50%); {TWO_VALUES}: 1",
    ]

    d3 = _run(tmp_path / "d3")
    assert _compare(tmp_path / "without.md", d3, walk, gold=None) == 0
    assert _table(tmp_path / "without.md")[TAG_ROW] == ["3 of 8 (38%)", "2 of 8 (25%)"]


def test_the_scores_and_the_comparison_say_that_bands_are_not_calibrated(tmp_path):
    walk = _run(tmp_path / "walk")
    tree = _run(tmp_path / "tree", "--mode", "tree", answers=TREE_ANSWERS)
    settings = tmp_path / "settings.yaml"
    settings.write_text(f"calibrated_from: {GOLD_FILE}\n", encoding="utf-8")
    more = ("--mode", "tree", "--settings", str(settings))
    calibrated = _run(tmp_path / "calibrated", *more, answers=TREE_ANSWERS)

    assert _compare(tmp_path / "with.md", walk, tree) == 0
    assert _compare(tmp_path / "without.md", walk, calibrated) == 0
    assert _score(calibrated) == 0

    assert NOT_CALIBRATED in (tmp_path / "with.md").read_text(encoding="utf-8").splitlines()
    assert NOT_CALIBRATED not in (tmp_path / "without.md").read_text(encoding="utf-8")
    assert NOT_CALIBRATED not in (calibrated / "scores.md").read_text(encoding="utf-8")


def test_a_walk_and_a_tree_run_of_one_model_are_compared(tmp_path):
    walk = _run(tmp_path / "walk")
    tree = _run(tmp_path / "tree", "--mode", "tree", answers=TREE_ANSWERS)

    assert _compare(tmp_path / "comparison.md", walk, tree) == 0

    table = _table(tmp_path / "comparison.md")
    assert table["Figure"] == ["1. walk", "2. tree"]
    assert table["No category"] == ["3 of 8 (38%)", "0 of 8 (0%)"]
    assert table["Weak"] == ["none to count", "3 of 8 (38%)"]
    assert table["Wrong ones marked weak"] == ["none to count", "1 of 2 (50%)"]
    assert table["Best category right"] == ["4 of 7 (57%)", "5 of 7 (71%)"]
    assert table["Setting: mode"] == ["walk", "tree"]
    assert table["Setting: runs"] == ["1", "5"]
    assert table["Setting: scale"] == ["not recorded", "four"]


def test_a_setting_an_older_run_did_not_record_is_not_given_its_default(tmp_path):
    runs = [_run(tmp_path / "first"), _run(tmp_path / "older")]
    _edit(runs[1] / "run.yaml", lambda data: data["settings"].pop("seed"))

    assert _compare(tmp_path / "comparison.md", *runs, gold=None) == 0

    assert _settings(_table(tmp_path / "comparison.md")) == {"Setting: seed": ["0", "not recorded"]}


def test_a_run_on_another_model_or_other_classes_is_marked_and_not_scored(tmp_path):
    """Scenario: Runs that are not comparable."""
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

    table = _table(tmp_path / "comparison.md")
    assert table["Figure"] == [
        "1. first",
        "2. changed (not comparable)",
        "3. fewer (not comparable)",
    ]
    assert table["Best category right"] == ["4 of 7 (57%)", "not scored", "not scored"]


def test_an_answers_file_edited_between_two_runs_is_a_difference(tmp_path):
    answers = tmp_path / "answers.yaml"
    shutil.copy(ANSWERS, answers)
    first = _run(tmp_path / "first", answers=answers)
    hashes = [sha256(answers.read_bytes()).hexdigest()]
    _edit(answers, lambda data: data["BookCopy"]["1.1"].update(choice="Yes"))
    second = _run(tmp_path / "second", answers=answers)
    hashes.append(sha256(answers.read_bytes()).hexdigest())

    assert _compare(tmp_path / "comparison.md", first, second, gold=None) == 0

    assert _settings(_table(tmp_path / "comparison.md")) == {
        "Setting: answers_sha256": [content_hash[:8] for content_hash in hashes]
    }


def test_entries_of_a_framework_the_runs_did_not_use_are_shown(tmp_path):
    gold = tmp_path / "gold.yaml"
    shutil.copy(GOLD_FILE, gold)
    run = _run(tmp_path / "first")
    _edit(gold, lambda data: [entry.update(framework="D3") for entry in data["entries"][:3]])

    assert _compare(tmp_path / "all.md", run, run) == 0
    assert _compare(tmp_path / "some.md", run, run, gold=gold) == 0

    left_out = "Entries not scored, by framework"
    assert _table(tmp_path / "all.md")[left_out] == ["none", "none"]
    assert _table(tmp_path / "some.md")[left_out] == ["D3 3", "D3 3"]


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
