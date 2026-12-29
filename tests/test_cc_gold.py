"""Scoring a run of concept-classification against a gold file."""

import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.gold_file import GoldFileError, read_gold
from classifier.adapters.linkml_reader import read_model
from classifier.adapters.scripted_answerer import ScriptedAnswerer
from classifier.domain.framework import Framework
from classifier.domain.results import ResultLine
from classifier.services.gold import GoldError, GoldSet, QuestionScore, Ratio, score
from classifier.services.run import run

SKILL = Path(__file__).parents[1] / "skills/concept-classification"
FIX = Path(__file__).parent / "fixtures" / "concept_classification"

PROVENANCE = {"source": "https://example.org/toy", "status": "derived"}
TOY = Framework.model_validate(
    {
        "id": "toy",
        "name": "Toy tree",
        "version": "1.0",
        "attribution": {
            **PROVENANCE,
            "licence": "none",
            "retrieved": "2026-12-29",
            "checked_on": "2026-12-29",
            "changes": "none",
        },
        "questions": [
            {
                **PROVENANCE,
                "id": "q1",
                "text": "Does [] happen?",
                "concept": "Happening",
                "options": [
                    {"label": "Yes", "category": "event"},
                    {"label": "No", "next": "q2"},
                ],
            },
            {
                **PROVENANCE,
                "id": "q2",
                "text": "What is []?",
                "concept": "Thing",
                "options": [
                    {"label": "Someone", "category": "agent"},
                    {"label": "Something", "category": "object"},
                    {"label": "Neither", "exit": True},
                ],
            },
        ],
        "categories": [
            {**PROVENANCE, "id": name, "label": name.title(), "group": "All"}
            for name in ("event", "agent", "object")
        ],
    }
)


def _gold(*entries: tuple) -> GoldSet:
    """A gold set from (class, categories) or (class, categories, framework); None: none fits."""
    head = {
        "model": "Library",
        "model_version": "1.0",
        "labelled_by": "invented",
        "labelled_on": "2026-12-29",
        "checked_by": "invented",
    }
    rows = []
    for label, categories, *framework in entries:
        verdict = {"categories": categories} if categories else {"none_fits": True}
        rows.append({"class": label, "framework": framework[0] if framework else "toy", **verdict})
    return GoldSet.model_validate({**head, "entries": rows})


def _line(label: str, best: str | None, module: str = "loans", **figures) -> ResultLine:
    return ResultLine(label=label, module=module, framework="toy", best=best, **figures)


# best, runner-up, band, share, and the option each question's answer points to
TREE_RUN = {
    "BookCopy": ("object", "agent", "firm", 1.0, ("No", "Something")),
    "BookLoan": ("event", "object", "firm", 1.0, ("Yes", "Something")),
    "LoanPeriod": ("object", "event", "weak", 0.4, ("No", "Something")),
    "CopyCondition": ("object", "agent", "weak", 0.6, ("No", "Neither")),
    "ReadingRoom": ("agent", "object", "firm", 0.8, ("No", "Someone")),
    "LibraryReader": ("agent", "object", "leaning", 0.8, ("No", "Someone")),
    "YoungReader": ("agent", "event", "leaning", 0.6, ("No", "Someone")),
    "CardStanding": ("object", "agent", "leaning", 0.4, ("No", "Something")),
}
TREE_LINES = [
    _line(label, best, runner_up=runner_up, band=band, share=share)
    for label, (best, runner_up, band, share, _) in TREE_RUN.items()
]
TREE_CHOICES = {
    (label, "loans", "toy"): dict(zip(("q1", "q2"), row[-1], strict=True))
    for label, row in TREE_RUN.items()
}


def test_every_figure_of_a_run_with_bands():
    """Scenario: A gold file gives the scores of a run."""
    gold = _gold(
        ("BookCopy", ["object"]),
        ("BookLoan", ["object", "event"]),  # right by the second; the path is that of the first
        ("LoanPeriod", ["event"]),
        ("CopyCondition", None),
        ("ReadingRoom", ["object"]),
        ("LibraryReader", ["agent"]),
        ("YoungReader", ["object"]),
        ("CardStanding", None),
        ("BookCopy", ["endurant"], "other"),
        ("BookLoan", None, "other"),
    )

    scores = score(TREE_LINES, TREE_CHOICES, [TOY], gold, calls=40)

    assert scores.no_category == Ratio(0, 8)
    assert scores.weak == Ratio(2, 8)
    assert scores.mean_share == pytest.approx(0.7)
    assert scores.calls == 40
    assert scores.gold.best_right == Ratio(3, 6)
    assert scores.gold.best_or_runner_up_right == Ratio(5, 6)
    assert scores.gold.questions == (
        QuestionScore("toy", "q1", Ratio(4, 6)),
        QuestionScore("toy", "q2", Ratio(3, 5)),
    )
    assert scores.gold.wrong_marked_weak == Ratio(1, 3)
    assert scores.gold.firm_right == Ratio(2, 3)
    assert scores.gold.none_fits == Ratio(1, 2)
    assert scores.gold.not_scored == {"other": 2}


def test_a_line_of_the_walk_counts_by_its_leaf_or_as_no_category_and_not_by_a_band():
    lines = [_line("BookCopy", "object"), _line("BookLoan", None), _line("CardStanding", None)]
    choices = {
        ("BookCopy", "loans", "toy"): {"q1": "No", "q2": "Something"},
        ("BookLoan", "loans", "toy"): {"q1": None},  # "cannot tell": the walk stopped there
    }
    gold = _gold(("BookCopy", ["object"]), ("BookLoan", ["agent"]), ("CardStanding", None))

    scores = score(lines, choices, [TOY], gold, calls=3)

    assert (scores.no_category, scores.weak) == (Ratio(2, 3), Ratio(0, 0))
    assert scores.mean_share is None
    assert scores.gold.best_right == scores.gold.best_or_runner_up_right == Ratio(1, 2)
    assert [question.right for question in scores.gold.questions] == [Ratio(1, 2), Ratio(1, 1)]
    assert scores.gold.wrong_marked_weak == Ratio(0, 0)
    assert scores.gold.firm_right.percent is None
    assert scores.gold.none_fits == Ratio(1, 1)


def test_a_run_without_a_gold_set_has_the_other_figures():
    scores = score(TREE_LINES, {}, [TOY], None, calls=40)

    assert scores.weak.percent == 25
    assert scores.calls == 40
    assert scores.gold is None


@pytest.mark.parametrize(
    ("entries", "message"),
    [
        ([("Bok", ["object"])], r"entry 1 \(class 'Bok', framework 'toy'\).* must fit the run"),
        ([("Bok", None, "other")], r"entry 1 \(class 'Bok', framework 'other'\).* no such class"),
        (
            [("Room", None), ("Copy", ["object", "objct"])],
            r"entry 2 \(class 'Copy', framework 'toy'\).*'objct'",
        ),
        ([("Twin", ["object"])], r"entry 1 \(class 'Twin', framework 'toy'\).*loans, people"),
        ([("Copy", ["object"]), ("Copy", None)], r"entry 2 \(class 'Copy', .*entry 1"),
    ],
    ids=["class", "class-of-unused-framework", "category", "two-modules", "twice"],
)
def test_a_wrong_entry_is_refused_by_name(entries, message):
    lines = [
        _line("Copy", "object"),
        _line("Room", "object"),
        _line("Twin", "object"),
        _line("Twin", "agent", module="people"),
    ]
    with pytest.raises(GoldError, match=message):
        score(lines, {}, [TOY], _gold(*entries), calls=4)


HEAD = """\
model: Library
model_version: "1.0"
labelled_by: invented
labelled_on: 2026-12-29
checked_by: invented
entries:
  - {class: BookLoan, framework: toy, none_fits: true}
"""


@pytest.mark.parametrize(
    ("text", "message"),
    [
        (HEAD + "  - {class: Copy, framework: toy}", "entry 2 .class 'Copy', framework 'toy'"),
        (HEAD + "  - {class: Copy, framework: toy, categories: [a], none_fits: true}", "entry 2"),
        (HEAD + "  - {class: Copy, framework: toy, none_fits: false}", "entry 2.*none_fits"),
        (HEAD + "  - {class: Copy, framework: toy, categories: [a, b, c]}", "entry 2.*categories"),
        (HEAD + "  - {class: Copy, framework: toy, tag: t, categories: [a]}", "entry 2.*tag"),
        (HEAD + "  - Copy", "entry 2"),
        (HEAD + "model: Again", "model"),
        (HEAD.replace('"1.0"', "1.0"), "model_version.*put it in quotes"),
        ("- a list", "valid"),
        (HEAD + "? [a, b]\n: c", "unhashable"),
    ],
    ids=[
        "no-verdict",
        "both-verdicts",
        "none-fits-false",
        "three-categories",
        "tag",
        "no-mapping",
        "duplicate-key",
        "number",
        "list",
        "list-as-a-key",
    ],
)
def test_a_wrong_gold_file_is_refused_with_its_name_and_entry(tmp_path, text, message):
    path = tmp_path / "gold.yaml"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(GoldFileError, match=rf"(?s)gold\.yaml: .*{message}"):
        read_gold(path)


NESTED = """\
a: &a [x, x, x, x, x, x, x, x, x, x]
b: &b [*a, *a, *a, *a, *a, *a, *a, *a, *a, *a]
c: &c [*b, *b, *b, *b, *b, *b, *b, *b, *b, *b]
"""


@pytest.mark.parametrize(
    ("text", "message"),
    [
        (HEAD.replace("Library", "*c"), "model: Input should be a valid string, not a list"),
        (HEAD.replace("Library", "{d: *c}"), "model: Input should be a valid string, not a map"),
        (HEAD.replace("BookLoan", "*c"), "entry 1 (class 'a list', framework 'toy'): class: "),
    ],
    ids=["list", "mapping", "class-of-an-entry"],
)
def test_a_nested_value_is_not_written_out_in_the_refusal(tmp_path, text, message):
    path = tmp_path / "gold.yaml"
    path.write_text(NESTED + text, encoding="utf-8")
    with pytest.raises(GoldFileError) as error:
        read_gold(path)
    refusal = str(error.value).removeprefix(f"{path}: ")
    assert message in refusal
    assert "put it in quotes" not in refusal
    assert len(refusal) < 500


def test_the_invented_gold_file_shows_right_and_wrong_ones():
    d3 = Framework.model_validate(
        yaml.safe_load((SKILL / "assets/frameworks/d3.yaml").read_text(encoding="utf-8"))
    )
    outcome = run(
        read_model([FIX / "model"]).classes, [d3], ScriptedAnswerer(FIX / "answers-d3-walk.yaml")
    )
    lines = [
        ResultLine(
            label=done.label,
            module=done.module,
            framework="d3",
            best=done.entries[0].result.category,
        )
        for done in outcome.runs
    ]
    gold = read_gold(FIX / "gold.yaml")

    scores = score(lines, {}, [d3], gold, calls=0)

    assert "invented" in gold.labelled_by
    assert scores.gold.best_right == Ratio(4, 7)
    assert scores.gold.none_fits == Ratio(1, 1)
