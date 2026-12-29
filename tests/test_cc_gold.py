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
from classifier.domain.results import ResultLine, TagLine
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


def test_a_failed_ask_counts_on_its_own_and_not_as_no_category():
    lines = [_line("BookCopy", None, failed=True), _line("BookLoan", None)]
    gold = _gold(("BookCopy", None), ("BookLoan", None))

    scores = score(lines, {}, [TOY], gold, calls=2)

    assert (scores.no_category, scores.failed) == (Ratio(1, 2), Ratio(1, 2))
    assert scores.gold.none_fits == Ratio(1, 2)  # a failure is no verdict that none fits


def test_a_best_category_that_rests_on_no_answer_is_neither_right_nor_a_none_fits():
    failed = {"runner_up": "agent", "band": "weak", "share": 1.0, "failed": True}
    lines = [_line("BookCopy", "object", **failed), _line("BookLoan", "event", **failed)]
    gold = _gold(("BookCopy", ["object"]), ("BookLoan", None))

    scores = score(lines, {}, [TOY], gold, calls=10)

    assert (scores.no_category, scores.failed) == (Ratio(0, 2), Ratio(2, 2))
    assert scores.gold.best_right == scores.gold.best_or_runner_up_right == Ratio(0, 1)
    assert scores.gold.none_fits == Ratio(0, 1)


def test_a_line_of_tags_with_a_failed_ask_counts_as_failed():
    lines = [
        _line("BookCopy", None, tags=_tags(TagLine("small"), TagLine(None, failed=True))),
        _line("BookLoan", None, tags=_tags(TagLine(None), TagLine("lasts"))),
        _line("CardStanding", None),
    ]
    scores = score(lines, {}, [TAGS], None, calls=4)
    assert (scores.no_category, scores.failed) == (Ratio(2, 3), Ratio(1, 3))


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


SIZE = {**PROVENANCE, "id": "size", "text": "How big is []?", "values": ["small", "large"]}
WEAR = {**PROVENANCE, "id": "wear", "text": "Does [] wear?", "values": ["fades", "lasts"]}
TAG_SETS = {"tagSets": [{"id": "looks", "tags": [SIZE, WEAR]}]}
RAW = TOY.model_dump(mode="json", by_alias=True, exclude_none=True)
MIXED = Framework.model_validate({**RAW, **TAG_SETS})
TAGS = Framework.model_validate({**RAW, **TAG_SETS, "questions": [], "categories": []})


def _tag_gold(*entries: tuple) -> GoldSet:
    """A gold set from (class, tag or None, categories or None) under the framework `toy`."""
    plain = _gold(*[(label, categories) for label, _, categories in entries])
    raw = plain.model_dump(mode="json", by_alias=True, exclude_none=True)
    for row, (_, tag, _) in zip(raw["entries"], entries, strict=True):
        row.update({"tag": tag} if tag else {})
    return GoldSet.model_validate(raw)


def _tags(size: TagLine, wear: TagLine) -> dict[str, TagLine]:
    return {"size": size, "wear": wear}


def _tag(best: str, runner_up: str, band: str, share: float) -> TagLine:
    return TagLine(best, runner_up=runner_up, band=band, share=share)


SMALL, LASTS = _tag("small", "large", "firm", 1.0), _tag("lasts", "fades", "firm", 1.0)
LARGE, FADES = _tag("large", "small", "weak", 0.4), _tag("fades", "lasts", "weak", 0.6)
TAG_LINES = [
    _line("BookCopy", None, band="firm", tags=_tags(SMALL, LASTS)),
    _line("BookLoan", None, band="weak", tags=_tags(LARGE, LASTS)),
    _line("LoanPeriod", None, band="weak", tags=_tags(SMALL, FADES)),
]
TAG_CHOICES = {
    line.key: {tag: result.best for tag, result in line.tags.items()} for line in TAG_LINES
}


def test_an_entry_with_a_tag_is_scored_by_the_result_of_that_tag():
    """Scenario: OntoClean tags"""
    gold = _tag_gold(
        ("BookCopy", "wear", ["lasts"]),
        ("BookCopy", "size", ["large"]),  # wrong and firm; the runner-up is right
        ("BookLoan", "size", ["small"]),  # wrong and weak
        ("BookLoan", "wear", ["fades", "lasts"]),  # right by the second
        ("LoanPeriod", "size", None),
        ("LoanPeriod", "wear", None),  # weak
    )

    scores = score(TAG_LINES, TAG_CHOICES, [TAGS], gold, calls=15)

    assert scores.gold.best_right == Ratio(2, 4)
    assert (scores.gold.best_or_runner_up_right, scores.gold.two_values) == (Ratio(0, 0), 4)
    assert scores.gold.wrong_marked_weak == Ratio(1, 2)
    assert scores.gold.firm_right == Ratio(2, 3)
    assert scores.gold.none_fits == Ratio(1, 2)
    assert scores.gold.questions == (
        QuestionScore("toy", "size", Ratio(0, 2)),
        QuestionScore("toy", "wear", Ratio(1, 2)),
    )


def test_the_runner_up_counts_for_a_tag_with_more_than_two_values():
    """With two values, one of the best two is always right."""
    sizes = {**SIZE, "values": ["small", "middle", "large"]}
    framework = Framework.model_validate({**RAW, "tagSets": [{"id": "a", "tags": [sizes, WEAR]}]})
    gold = _tag_gold(
        ("BookCopy", "size", ["large"]),  # the runner-up
        ("BookLoan", "size", ["middle"]),
        ("BookCopy", "wear", ["fades"]),
        ("BookLoan", "wear", None),
    )

    scores = score(TAG_LINES, TAG_CHOICES, [framework], gold, calls=15)

    assert scores.gold.best_right == Ratio(0, 3)
    assert (scores.gold.best_or_runner_up_right, scores.gold.two_values) == (Ratio(1, 2), 1)


def test_a_tag_of_the_walk_is_scored_by_its_value_alone():
    lines = [
        _line("BookCopy", None, tags=_tags(TagLine("small"), TagLine(None))),
        _line("BookLoan", None, tags=_tags(TagLine("large"), TagLine("lasts"))),
        _line("CardStanding", None),  # no definition: it was not asked
    ]
    choices = {
        ("BookCopy", "loans", "toy"): {"size": "small", "wear": None},
        ("BookLoan", "loans", "toy"): {"size": "large", "wear": "lasts"},
    }
    gold = _tag_gold(
        ("BookCopy", "size", ["small"]),
        ("BookLoan", "size", ["small"]),
        ("CardStanding", "size", ["small"]),
        ("BookCopy", "wear", None),
        ("BookLoan", "wear", None),
        ("CardStanding", "wear", None),
    )

    scores = score(lines, choices, [TAGS], gold, calls=4)

    assert (scores.no_category, scores.weak, scores.mean_share) == (Ratio(2, 3), Ratio(0, 0), None)
    assert scores.gold.best_right == Ratio(1, 3)
    assert scores.gold.none_fits == Ratio(2, 3)
    assert scores.gold.wrong_marked_weak == scores.gold.firm_right == Ratio(0, 0)
    assert scores.gold.questions == (QuestionScore("toy", "size", Ratio(1, 2)),)


def test_a_line_of_tags_only_has_a_category_when_every_tag_has_a_value():
    scores = score(TAG_LINES, {}, [TAGS], None, calls=15)
    assert scores.no_category == Ratio(0, 3)
    assert scores.weak == Ratio(2, 3)  # of lines, not of tags
    assert scores.mean_share == pytest.approx((1 + 1 + 0.4 + 1 + 1 + 0.6) / 6)
    assert scores.tags_only


def test_a_line_with_a_tree_and_tags_counts_by_its_tree():
    lines = [
        _line("BookCopy", "object", band="firm", share=0.8, tags=_tags(SMALL, LASTS)),
        _line("BookLoan", None, tags=_tags(TagLine("small"), TagLine("lasts"))),
    ]
    choices = {lines[0].key: {"q1": "No", "q2": "Something", "size": "small", "wear": "lasts"}}
    gold = _tag_gold(
        ("BookCopy", "wear", ["lasts"]), ("BookCopy", None, ["object"]), ("BookLoan", None, None)
    )

    scores = score(lines, choices, [MIXED], gold, calls=2)

    assert (scores.no_category, scores.mean_share) == (Ratio(1, 2), 0.8)
    assert not scores.tags_only
    assert (scores.gold.best_right, scores.gold.none_fits) == (Ratio(2, 2), Ratio(1, 1))
    assert [q.question for q in scores.gold.questions] == ["q1", "q2", "wear"]


@pytest.mark.parametrize(
    ("framework", "entries", "message"),
    [
        (
            MIXED,
            [("BookCopy", "colour", None)],
            "entry 1 (class 'BookCopy', framework 'toy', "
            "tag 'colour'): the framework has no tag 'colour'",
        ),
        (
            TAGS,
            [("BookCopy", "size", ["small", "lasts"])],
            "tag 'size'): the tag 'size' has no value 'lasts'",
        ),
        (
            TAGS,
            [("BookCopy", None, ["small"])],
            "framework 'toy'): needs a `tag`: the framework has tags only",
        ),
        (TAGS, [("BookCopy", None, None)], "needs a `tag`"),
        (MIXED, [("BookCopy", None, ["small"])], "the framework has no category 'small'"),
        (
            TAGS,
            [("BookCopy", "size", None), ("BookCopy", "wear", None), ("BookCopy", "size", None)],
            "entry 3 (class 'BookCopy', framework 'toy', tag 'size'): given twice, first as entry 1",
        ),
    ],
    ids=["tag", "value", "no-tag", "none-fits-without-tag", "value-as-category", "twice"],
)
def test_a_wrong_entry_with_a_tag_is_refused_by_name(framework, entries, message):
    with pytest.raises(GoldError) as error:
        score(TAG_LINES, {}, [framework], _tag_gold(*entries), calls=15)
    assert message in str(error.value)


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
        (
            HEAD + "  - {class: Copy, framework: toy, tag: t}",
            "entry 2 .class .*, tag 't'.: .*needs",
        ),
        (HEAD + "  - {class: Copy, framework: toy, tag: [t], none_fits: true}", "tag 'a list'"),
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
        "tag-without-verdict",
        "tag-no-text",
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
    runs = run(
        read_model([FIX / "model"]).classes, [d3], ScriptedAnswerer(FIX / "answers-d3-walk.yaml")
    )
    lines = [
        ResultLine(
            label=done.label,
            module=done.module,
            framework="d3",
            best=done.entries[0].result.category,
        )
        for done in runs
    ]
    gold = read_gold(FIX / "gold.yaml")

    scores = score(lines, {}, [d3], gold, calls=0)

    assert "invented" in gold.labelled_by
    assert scores.gold.best_right == Ratio(4, 7)
    assert scores.gold.none_fits == Ratio(1, 1)
