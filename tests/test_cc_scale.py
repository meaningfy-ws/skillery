"""The scales of concept-classification, the settings of its mode `tree`, and the words of a reply."""

import sys
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.run_record import problems
from classifier.domain.settings import SCALES, RunInfo, TreeSettings, WalkSettings
from classifier.domain.types import TreeAsk, read_words, takes_one_word

ANSWERS = {
    "answerer": "scripted",
    "answers": "/library/answers.yaml",
    "answers_sha256": "cd34",
}
RUN = {
    "tool_version": "1.0",
    "prompt_version": "tree-1",
    "model": {"files": ["/library/loans.yaml"], "sha256": "ab12"},
    "frameworks": [{"id": "toy", "version": "1.0"}],
    "classes": [{"name": "BookCopy", "module": "loans", "parents": []}],
    "answered_by": "scripted",
    "started": "2026-12-29T10:00:00Z",
}
FOUR = {"yes": 0.95, "probably yes": 0.75, "probably no": 0.25, "no": 0.05}
OWN = {"yes": 0.9, "probably yes": 0.6, "probably no": 0.4, "no": 0.1}

WORDS = tuple(FOUR)
YES_NO = ("Yes", "No")
THREE = ("Solid", "Liquid", "Gas")
ONE = TreeAsk("q1", "Is []?", "", YES_NO)
EACH = TreeAsk("q2", "What is []?", "", THREE)


def _tree(**given: object) -> TreeSettings:
    return TreeSettings.model_validate({"mode": "tree", **ANSWERS, **given})


def _through_yaml(settings: dict) -> tuple[RunInfo, dict]:
    """The run read from its YAML, and the settings as that run writes them."""
    info = RunInfo.model_validate(yaml.safe_load(yaml.safe_dump({**RUN, "settings": settings})))
    return info, yaml.safe_load(yaml.safe_dump(info.model_dump(mode="json")))["settings"]


def test_the_four_word_scale_is_the_default():
    assert _tree().scale == "four"
    assert list(_tree().scale_values.items()) == list(FOUR.items())


def test_the_five_word_scale_adds_unclear():
    """Scenario: The five-word scale."""
    info, written = _through_yaml({"mode": "tree", **ANSWERS, "scale": "five"})
    assert written["scale"] == "five"
    assert written["scale_values"] == {**FOUR, "unclear": 0.5}
    assert info.settings == _tree(scale="five")


def test_the_values_given_replace_those_of_the_scale():
    settings = _tree(scale_values=dict(reversed(OWN.items())))
    assert list(settings.scale_values.items()) == list(OWN.items())  # in the order of the scale
    assert SCALES["four"] == FOUR


REFUSED = {
    "a-word-short": ({"scale_values": {"yes": 0.9}}, "scale_values"),
    "none-at-all": ({"scale_values": {}}, "scale_values"),
    "a-word-too-many": ({"scale_values": {**OWN, "unclear": 0.5}}, "scale_values"),
    "a-value-of-0": ({"scale_values": {**OWN, "no": 0}}, "scale_values.no"),
    "a-value-of-1": ({"scale_values": {**OWN, "yes": 1}}, "scale_values.yes"),
    "unknown-scale": ({"scale": "six"}, "scale"),
    "no-run": ({"runs": 0}, "runs"),
    "a-limit-above-1": ({"band_limits": [0.6, 0.5, 0.6, 1.1, 0.8]}, "band_limits.firm_weakest"),
    "four-limits": ({"band_limits": [0.6, 0.5, 0.6, 0.9]}, "band_limits.firm_share"),
    "relative-gold": ({"calibrated_from": "gold.yaml"}, "calibrated_from"),
}


@pytest.mark.parametrize(("given", "where"), REFUSED.values(), ids=REFUSED.keys())
def test_a_setting_out_of_its_range_is_refused_and_named(given, where):
    with pytest.raises(ValidationError) as error:
        _tree(**given)
    # the message, not pydantic's place: that names a limit in some versions and counts it in others
    assert [problem.split(": ")[0] for problem in problems(error.value).split("; ")] == [where]


@pytest.mark.parametrize(
    ("scale", "changed", "words"),
    [
        ("four", {"probably yes": 0.3}, "yes, probably yes, probably no, no"),
        ("five", {"unclear": 0.7}, "yes, probably yes, unclear, probably no, no"),
        ("five", {"unclear": 0.2}, "yes, probably yes, unclear, probably no, no"),
    ],
    ids=["turned", "unclear-too-high", "unclear-too-low"],
)
def test_values_that_rise_from_a_surer_yes_to_a_surer_no_are_refused(scale, changed, words):
    values = {**OWN, **({"unclear": 0.5} if scale == "five" else {}), **changed}
    with pytest.raises(ValidationError) as error:
        _tree(scale=scale, scale_values=values)
    said = problems(error.value)
    assert said.startswith("scale_values: ")
    assert said.endswith(f"must not rise from the first word to the last: {words}")


def test_words_may_have_equal_values():
    level = {**OWN, "probably yes": 0.5, "unclear": 0.5, "probably no": 0.5}
    assert _tree(scale="five", scale_values=level).scale_values == level


def test_a_run_of_the_tree_records_every_setting_defaults_included():
    info, written = _through_yaml({"mode": "tree", **ANSWERS})
    assert written == {
        "mode": "tree",
        "scale": "four",
        "scale_values": FOUR,
        "runs": 5,
        "seed": 0,
        **ANSWERS,
        "band_limits": [0.6, 0.5, 0.6, 0.9, 0.8],
        "calibrated_from": None,
    }
    assert info.settings == _tree()


def test_the_settings_of_a_tree_are_read_back_as_written():
    given = {
        "mode": "tree",
        "scale": "four",
        "scale_values": OWN,
        "runs": 3,
        "seed": 7,
        **ANSWERS,
        "band_limits": [0.7, 0.4, 0.5, 0.8, 0.9],
        "calibrated_from": "/library/gold.yaml",
    }
    info, written = _through_yaml(given)
    assert written == given
    assert isinstance(info.settings, TreeSettings)
    assert info.settings.band_limits.weak_weakest == 0.4


def test_the_run_yaml_of_a_walk_gets_no_setting_of_the_tree():
    walk = {"mode": "walk", "runs": 1, "seed": 0, **ANSWERS}
    info, written = _through_yaml(walk)
    assert isinstance(info.settings, WalkSettings)
    assert written == walk


@pytest.mark.parametrize(
    ("options", "one"),
    [(YES_NO, True), (("No", "Yes"), True), (("yes", "no"), False), (("Yes",), False)]
    + [((*YES_NO, "Both"), False), (THREE, False)],
)
def test_only_a_question_of_yes_and_no_takes_one_word(options, one):
    assert takes_one_word(options) is one


@pytest.mark.parametrize("given", ["probably yes", " Probably YES\n"])
def test_a_word_of_the_scale_is_kept(given):
    assert read_words(given, ONE, WORDS) == ("probably yes",)


@pytest.mark.parametrize(
    "given",
    ["0.9", 0.9, 1, True, None, "", "unclear", "probably", "yes, 0.9", ["yes"], {"1": "yes"}],
    ids=repr,
)
def test_what_is_no_word_of_the_scale_is_a_missing_answer(given):
    """INV-4. Scenario: A number in a reply."""
    assert read_words(given, ONE, WORDS) == (None,)
    assert read_words({"1": "yes", "2": given, "3": "no"}, EACH, WORDS) == ("yes", None, "no")


def test_a_word_per_option_is_read_by_the_position_of_the_option():
    given = {"3": "no", "1": "yes", "4": "yes"}
    assert read_words(given, EACH, WORDS) == ("yes", None, "no")


@pytest.mark.parametrize("given", ["yes", 0.9, None, ["yes", "no", "no"]], ids=repr)
def test_a_reply_without_a_word_per_option_misses_each_of_them(given):
    """INV-4."""
    assert read_words(given, EACH, WORDS) == (None, None, None)
