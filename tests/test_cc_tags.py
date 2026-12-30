"""Tags in concept-classification: each is scored as a choice of its own, on an invented framework."""

import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters import framework_files
from classifier.adapters.report import tree_report_texts
from classifier.adapters.run_record import RunRecord
from classifier.domain.framework import Framework, parse_framework
from classifier.domain.results import TagLine
from classifier.domain.types import ClassifierError, FatalAnswererError
from classifier.entrypoints import cli
from classifier.services.tree_run import ask_trees, tree_choices, tree_results

from tests.test_cc_scoring import PROVENANCE, TOY, _tree
from tests.test_cc_tree_run import (
    CLASS_INFOS,
    CLASSES,
    Asked,
    _answered,
    _calls,
    _one_by_one,
    _run,
    _settings,
)

MODEL = Path(__file__).parent / "fixtures/concept_classification/model"
SIZE = {"id": "size", "text": "How big is []?", "values": ["small", "middle", "large"]}
WEAR = {"id": "wear", "text": "Does [] wear out?", "values": ["fades", "lasts"]}
KEPT = {"id": "kept", "text": "Is [] kept?", "values": ["Yes", "No"]}


def _tagged(tree: Framework, *tags: dict) -> Framework:
    """The framework with one tag set more."""
    raw = tree.model_dump(mode="json", by_alias=True, exclude_none=True)
    tag_set = {"id": "looks", "tags": [{**PROVENANCE, **tag} for tag in tags]}
    return parse_framework({**raw, "tagSets": [tag_set]})


NO_TREE = _tree(TOY).model_copy(update={"questions": [], "categories": []})
TAGS = _tagged(NO_TREE, SIZE, WEAR)
MIXED = _tagged(_tree(TOY), WEAR)


def _says(*words: str, reason: str = "it is so") -> dict:
    """An answer as in a file of answers: one word for each value."""
    return {"words": dict(enumerate(words, start=1)), "reason": reason}


SMALL = _says("probably yes", "probably no", "no", reason="it fits a hand")
LASTS = _says("no", "yes")
LEVEL = _says("yes", "yes", reason="it may be either")
FIRM_TREE = {question: {"word": "yes", "reason": "it does"} for question in TOY}


def test_each_tag_has_a_best_value_a_runner_up_and_a_band(tmp_path):
    """Scenario: OntoClean tags"""
    _, results = _run(tmp_path, {"size": SMALL, "wear": LASTS}, TAGS)
    assert [line.label for line in results] == ["Shelf", "Lamp"]
    tags = results[0].tags
    assert list(tags) == ["size", "wear"]
    assert tags["size"] == TagLine(
        best="small",
        runner_up="middle",
        band="leaning",
        deciding=0.75,
        weakest=0.75,
        share=1,
        assumption="it fits a hand",
        scores=pytest.approx({"small": 0.75 / 1.05, "middle": 0.25 / 1.05, "large": 0.05 / 1.05}),
        missing=False,
    )
    assert (tags["wear"].best, tags["wear"].runner_up, tags["wear"].band) == (
        "lasts",
        "fades",
        "firm",
    )


@pytest.mark.parametrize(
    ("size", "wear", "band"),
    [(SMALL, LASTS, "leaning"), (SMALL, LEVEL, "weak"), (_says("yes", "no", "no"), LASTS, "firm")],
    ids=["leaning-and-firm", "leaning-and-weak", "both-firm"],
)
def test_tags_alone_give_the_line_the_weakest_band_and_no_figure(tmp_path, size, wear, band):
    line = _run(tmp_path, {"size": size, "wear": wear}, TAGS)[1][0]
    assert line.band == band
    assert (line.best, line.runner_up, line.assumption, line.outside) == (None,) * 4
    assert (line.deciding, line.weakest, line.share, line.scores) == (None, None, None, {})


@pytest.mark.parametrize(("wear", "band"), [(LEVEL, "weak"), (LASTS, "firm")])
def test_a_tag_beside_a_tree_leaves_its_figures_and_may_lower_the_band(tmp_path, wear, band):
    line = _run(tmp_path, {**FIRM_TREE, "wear": wear}, MIXED)[1][0]
    assert (line.best, line.weakest, line.band) == ("A", 0.95, band)
    assert (set(line.scores), line.missing) == ({"A", "B", "C"}, ())
    assert line.tags["wear"].band == band


def test_a_firm_tag_does_not_raise_the_band_of_the_tree(tmp_path):
    script = {**FIRM_TREE, "q1": {"word": "probably no", "reason": "r"}, "wear": LASTS}
    line = _run(tmp_path, script, MIXED)[1][0]
    assert (line.best, line.band, line.tags["wear"].band) == ("C", "leaning", "firm")


def test_one_call_per_class_and_run_asks_the_questions_and_the_tags():
    asked = Asked()
    ask_trees(CLASSES, [MIXED], _settings(runs=2), asked, _one_by_one())
    assert [(label, call.run) for label, call in asked.calls] == [
        ("Shelf", 0),
        ("Shelf", 1),
        ("Lamp", 0),
        ("Lamp", 1),
    ]
    for _, call in asked.calls:
        by_id = {given.question_id: given for given in call.asks}
        assert sorted(by_id) == ["q1", "q2", "wear"]
        wear = by_id["wear"]
        assert (wear.text, wear.premise, wear.options) == (WEAR["text"], "", ("fades", "lasts"))


def test_the_tags_are_shuffled_among_the_questions():
    orders = {tuple(a.question_id for a in call.asks) for call in _calls(MIXED, runs=30)}
    assert {order.index("wear") for order in orders} == {0, 1, 2}


def test_a_tag_of_yes_and_no_takes_a_word_for_each_and_says_so(tmp_path):
    kept = _tagged(_tree(TOY), KEPT)
    [call] = _calls(kept, runs=1)
    assert {given.question_id: given.one_word for given in call.asks} == {
        "q1": True,
        "q2": True,
        "kept": False,
    }
    script = {**FIRM_TREE, "kept": _says("probably yes", "yes")}
    tag = _run(tmp_path, script, kept)[1][0].tags["kept"]
    assert tag.best == "No"
    assert tag.scores == pytest.approx({"Yes": 0.75 / 1.7, "No": 0.95 / 1.7})


def test_a_tag_answered_with_one_word_is_refused(tmp_path):
    with pytest.raises(FatalAnswererError, match="question 'kept': the question needs `words`"):
        _run(tmp_path, {"kept": {"word": "yes", "reason": "r"}}, _tagged(NO_TREE, KEPT))


def test_a_missing_answer_makes_the_tag_and_the_line_weak(tmp_path):
    size = [SMALL, _says("yes", "0.9", "no"), SMALL, SMALL, SMALL]
    line = _run(tmp_path, {"size": size, "wear": LASTS}, TAGS)[1][0]
    assert (line.band, line.tags["size"].band, line.tags["size"].missing) == ("weak", "weak", True)
    assert (line.tags["wear"].band, line.tags["wear"].missing) == ("firm", False)


@pytest.mark.parametrize(
    ("words", "what"),
    [
        ({"size": ("yes", "no", "no")}, "lacks tag 'wear'"),
        ({"size": ("yes",), "wear": ("yes", "no")}, "has 1 words for tag 'size', needs 3"),
        ({"size": ("yes", "no", "no"), "wear": ("so", "no")}, "has 'so' for tag 'wear', which"),
    ],
    ids=["no-tag", "one-word", "word-of-another-scale"],
)
def test_a_recorded_call_with_a_wrong_tag_is_named(words, what):
    with pytest.raises(ClassifierError, match=f"class 'Shelf' of 'rooms'.*run 0 {what}"):
        tree_results([_answered(0, **words)], CLASS_INFOS[:1], [TAGS], _settings(runs=1))


def test_the_choices_hold_the_value_of_each_tag_with_the_highest_average():
    line = _answered(0, q1=("yes",), q2=("no",), wear=("no", "yes"))
    assert tree_choices([line], CLASS_INFOS[:1], [MIXED], _settings(runs=1)) == {
        ("Shelf", "rooms", "toy"): {"q1": "Yes", "q2": "No", "wear": "lasts"}
    }
    unanswered = _answered(0, size=("yes", None, "no"), wear=("no", "yes"))
    assert tree_choices([unanswered], CLASS_INFOS[:1], [TAGS], _settings(runs=1)) == {
        ("Shelf", "rooms", "toy"): {"size": None, "wear": "lasts"}
    }


def _reports(folder: Path, framework: Framework, shelf: dict, lamp: dict) -> list[str]:
    """The report up to its tables and the detail; the two classes have answers of their own."""
    calls = []
    for name, script in (("shelf", shelf), ("lamp", lamp)):
        (folder / name).mkdir()
        record, _ = _run(folder / name, script, framework, runs=1)
        calls += [line for line in record.read_tree_answers() if line.label.lower() == name]
    settings = _settings(runs=1)
    lines = tree_results(calls, CLASS_INFOS, [framework], settings)
    brief, detail = tree_report_texts(lines, calls, [framework], settings, []).values()
    return [brief.split("\n## Constraint findings\n")[0], detail]


def test_a_table_of_tags_has_a_column_for_each_and_marks_a_weak_one(tmp_path):
    firm = {"size": SMALL, "wear": LASTS}
    brief, _ = _reports(tmp_path, TAGS, firm, {"size": SMALL, "wear": LEVEL})
    assert brief.splitlines()[-4:] == [
        "| Class | Band | size | wear |",
        "|---|---|---|---|",
        "| Lamp | **weak** | small | fades (in doubt) |",
        "| Shelf | leaning | small | lasts |",
    ]
    assert "no category" not in brief


def test_a_table_of_a_tree_with_a_tag_has_the_columns_of_both(tmp_path):
    firm = {**FIRM_TREE, "wear": LASTS}
    brief, detail = _reports(tmp_path, MIXED, firm, {**FIRM_TREE, "wear": LEVEL})
    assert brief.splitlines()[-4:] == [
        "| Class | Best category | Band | Runner-up | Assumption | wear |",
        "|---|---|---|---|---|---|",
        "| Lamp | A (in doubt) | **weak** | C | it does | fades (in doubt) |",
        "| Shelf | A | firm | C | it does | lasts |",
    ]
    assert detail.count("- Best category: ") == detail.count("- Best value: ") == 2


def test_the_detail_of_a_tag_has_its_figures_every_score_and_its_answers(tmp_path):
    script = {"size": SMALL, "wear": _says("yes", "perhaps", reason="unsure")}
    brief, detail = _reports(tmp_path, TAGS, script, script)
    row = "| Shelf | **weak** | small | fades (in doubt, an answer is missing) |"
    assert row in brief.splitlines()
    shelf = detail.split("## Shelf (rooms)\n")[1].split("## Lamp")[0]
    assert shelf == (
        "\n"
        "### Toy tree (toy, version 1.0)\n"
        "\n"
        "- Band: **weak**\n"
        "\n"
        "#### size\n"
        "\n"
        "- Best value: small\n"
        "- Runner-up: middle\n"
        "- Band: leaning\n"
        "- Lead between the best two: 0.750\n"
        "- Share of the runs whose own best value is this one: 1.000\n"
        "- Assumption: it fits a hand\n"
        "\n"
        "Scores, highest first:\n"
        "\n"
        "- small: 0.714 (best value)\n"
        "- middle: 0.238\n"
        "- large: 0.048\n"
        "\n"
        "Answers:\n"
        "\n"
        "- How big is Shelf?\n"
        "  - Run 0: small: probably yes, middle: probably no, large: no. Reason: it fits a hand\n"
        "\n"
        "#### wear\n"
        "\n"
        "- Best value: fades (in doubt, an answer is missing)\n"
        "- Runner-up: lasts\n"
        "- Band: **weak**\n"
        "- Lead between the best two: 0.500\n"
        "- Share of the runs whose own best value is this one: 1.000\n"
        "- Assumption: no answer\n"
        "\n"
        "Scores, highest first:\n"
        "\n"
        "- fades: 0.500 (best value)\n"
        "- lasts: 0.500\n"
        "\n"
        "Answers:\n"
        "\n"
        "- Does Shelf wear out?\n"
        "  - Run 0: fades: yes, lasts: no answer. Reason: unsure\n"
        "\n"
    )


WALKED = {"choice": "small", "confidence": "high", "reason": "r"}
SCRIPTS = {
    "tree": {"size": SMALL, "wear": LASTS},
    "walk": {"size": WALKED, "wear": {**WALKED, "choice": "cannot_tell"}},
}


@pytest.fixture
def make_run(tmp_path, monkeypatch):
    """Makes a run of BookCopy in a mode, with the framework of tags as the shipped one."""
    shipped = tmp_path / "frameworks"
    shipped.mkdir()
    raw = TAGS.model_dump(mode="json", by_alias=True, exclude_none=True)
    (shipped / "toy.yaml").write_text(yaml.safe_dump(raw), encoding="utf-8")
    monkeypatch.setattr(framework_files, "FRAMEWORKS", shipped)

    def make(mode: str) -> Path:
        answers, out = tmp_path / "answers.yaml", tmp_path / "run"
        answers.write_text(yaml.safe_dump({"BookCopy": SCRIPTS[mode]}), encoding="utf-8")
        command = ["run", str(MODEL), "--framework", "toy", "--mode", mode, "--class", "BookCopy"]
        assert cli.main([*command, "--answers", str(answers), "--out", str(out)]) == 0
        return out

    return make


@pytest.mark.parametrize("mode", SCRIPTS)
def test_a_rescore_gives_the_same_files(make_run, mode):
    run = make_run(mode)
    before = {path.name: path.read_bytes() for path in run.iterdir()}
    (run / "report.md").write_text("old", encoding="utf-8")
    assert cli.main(["rescore", str(run)]) == 0
    assert {path.name: path.read_bytes() for path in run.iterdir()} == before


def test_a_walk_gives_the_value_of_each_tag_and_no_figure(make_run):
    run = make_run("walk")
    [line] = RunRecord(run).read_results()
    assert line.tags == {"size": TagLine("small"), "wear": TagLine(None)}
    assert (line.best, line.band) == (None, None)
    report = (run / "report.md").read_text(encoding="utf-8")
    assert "| BookCopy | size: small, wear: no value |" in report
