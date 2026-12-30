"""The constraints of a framework in concept-classification, between a class and its parents."""

import json
import shutil
import sys
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.finished_run import read_run
from classifier.domain.framework import Framework, MistakeType, parse_framework
from classifier.domain.results import ConstraintCheck, Finding, NotChecked, ResultLine, TagLine
from classifier.domain.settings import ClassInfo
from classifier.entrypoints import cli
from classifier.services.constraints import check_constraints

from tests.test_cc_announce import NOTHING_READABLE, Completed, answered, command
from tests.test_cc_scoring import FOUR_LEAVES, PROVENANCE, _tree

FIX = Path(__file__).parent / "fixtures/concept_classification"

BRANCHES = {"kind": "branch_conflict", "message": "Other branches."}
PAIR = {
    "kind": "forbidden_pair",
    "message": "No C below A.",
    "mistakeType": "too_high",
    "parentCategories": ["A"],
    "childCategories": ["C", "D"],
}
TAG_PAIR = {
    "kind": "forbidden_pair",
    "message": "Nothing large below a small one.",
    "tag": "size",
    "parentValues": ["small"],
    "childValues": ["large"],
}
INHERITED = {
    "kind": "inherited",
    "message": "Small stays small.",
    "tag": "size",
    "parentValues": ["small"],
}


def _toy(*constraints: dict) -> Framework:
    """Four categories, A and B in one group and C and D in the other, beside a tag."""
    raw = _tree(FOUR_LEAVES).model_dump(mode="json", by_alias=True, exclude_none=True)
    for category in raw["categories"]:
        category["group"] = "first" if category["id"] in "AB" else "second"
    size = {**PROVENANCE, "id": "size", "text": "How big?", "values": ["small", "middle", "large"]}
    tag_sets = [{"id": "looks", "tags": [size]}]
    return parse_framework({**raw, "tagSets": tag_sets, "constraints": list(constraints)})


def _class(name: str, *parents: str, module: str = "rooms") -> ClassInfo:
    return ClassInfo(name=name, module=module, parents=parents)


def _line(
    label: str,
    best: str = "A",
    size: str = "small",
    module: str = "rooms",
    **bands: str | None,
) -> ResultLine:
    """Firm, unless `band` or `size_band` says otherwise."""
    tags = {"size": TagLine(size, band=bands.get("size_band", "firm"))}
    return ResultLine(label, module, "toy", best, band=bands.get("band", "firm"), tags=tags)


CLASSES = [_class("Shelf", "Furniture"), _class("Furniture")]


def _check(
    *constraints: dict, child: ResultLine, parent: ResultLine, classes: list[ClassInfo] = CLASSES
) -> ConstraintCheck:
    [check] = check_constraints([child, parent], classes, [_toy(*constraints)])
    return check


def test_a_finding_names_both_classes_their_values_and_the_constraint():
    check = _check(PAIR, child=_line("Shelf", "C"), parent=_line("Furniture", "A"))
    assert check == ConstraintCheck(
        framework="toy",
        checked=1,
        findings=(
            Finding(
                label="Shelf",
                module="rooms",
                parent="Furniture",
                parent_module="rooms",
                tag=None,
                best="C",
                parent_best="A",
                message="No C below A.",
                mistake_type=MistakeType.TOO_HIGH,
                in_doubt=False,
            ),
        ),
        not_checked=(),
    )


@pytest.mark.parametrize(
    ("rule", "child", "parent", "is_found"),
    [
        (BRANCHES, {"best": "C"}, {"best": "A"}, True),
        (BRANCHES, {"best": "B"}, {"best": "A"}, False),
        (PAIR, {"best": "D"}, {"best": "A"}, True),
        (PAIR, {"best": "A"}, {"best": "C"}, False),
        (PAIR, {"best": "B"}, {"best": "A"}, False),
        (PAIR, {"best": "C"}, {"best": "B"}, False),
        (TAG_PAIR, {"size": "large"}, {"size": "small"}, True),
        (TAG_PAIR, {"size": "small"}, {"size": "large"}, False),
        (TAG_PAIR, {"size": "middle"}, {"size": "small"}, False),
        (INHERITED, {"size": "middle"}, {"size": "small"}, True),
        (INHERITED, {"size": "small"}, {"size": "small"}, False),
        (INHERITED, {"size": "middle"}, {"size": "large"}, False),
    ],
    ids=[
        "branches-differ",
        "branches-agree",
        "pair",
        "pair-turned-round",
        "pair-of-another-child",
        "pair-of-another-parent",
        "tag-pair",
        "tag-pair-turned-round",
        "tag-pair-of-another-child",
        "inherited-lost",
        "inherited-kept",
        "inherited-not-due",
    ],
)
def test_each_kind_of_constraint_is_broken_or_kept(rule, child, parent, is_found):
    check = _check(rule, child=_line("Shelf", **child), parent=_line("Furniture", **parent))
    expected = [(rule["message"], rule.get("tag"))] if is_found else []
    assert [(finding.message, finding.tag) for finding in check.findings] == expected
    assert (check.checked, check.not_checked) == (1, ())


def test_a_pair_may_break_several_constraints_in_the_order_of_the_file():
    child, parent = _line("Shelf", "C", "large"), _line("Furniture", "A", "small")
    check = _check(INHERITED, PAIR, TAG_PAIR, BRANCHES, child=child, parent=parent)
    assert check.checked == 1
    assert [(f.message, f.best, f.parent_best) for f in check.findings] == [
        (INHERITED["message"], "large", "small"),
        (PAIR["message"], "C", "A"),
        (TAG_PAIR["message"], "large", "small"),
        (BRANCHES["message"], "C", "A"),
    ]


def test_every_direct_parent_is_checked_once_and_no_parent_of_a_parent():
    classes = [
        _class("Shelf", "Plank", "Lamp", "Plank"),
        _class("Plank", "Furniture"),
        _class("Lamp"),
        _class("Furniture"),
    ]
    lines = [_line("Shelf", "C"), _line("Plank"), _line("Lamp"), _line("Furniture", "D")]
    [check] = check_constraints(lines, classes, [_toy(BRANCHES)])
    assert check.checked == 3
    assert [(finding.label, finding.parent) for finding in check.findings] == [
        ("Shelf", "Plank"),
        ("Shelf", "Lamp"),
        ("Plank", "Furniture"),
    ]


@pytest.mark.parametrize(
    ("modules", "found"),
    [(["cellar", "rooms"], "rooms"), (["cellar"], "cellar")],
    ids=["its-own-module-first", "the-only-other-module"],
)
def test_the_parent_is_the_class_of_that_name_in_the_nearest_module(modules, found):
    classes = [_class("Shelf", "Furniture")]
    classes += [_class("Furniture", module=module) for module in modules]
    lines = [_line("Shelf", "C"), *(_line("Furniture", module=module) for module in modules)]
    [check] = check_constraints(lines, classes, [_toy(BRANCHES)])
    assert [finding.parent_module for finding in check.findings] == [found]


@pytest.mark.parametrize(
    ("modules", "reason"),
    [
        ([], "the parent is not among the classes of the run"),
        (["garden", "cellar"], "several modules define the parent: cellar, garden"),
    ],
    ids=["outside-the-run", "ambiguous"],
)
def test_a_parent_that_cannot_be_told_is_listed_as_not_checked(modules, reason):
    classes = [_class("Shelf", "Furniture")]
    classes += [_class("Furniture", module=module) for module in modules]
    lines = [_line("Shelf", "C"), *(_line("Furniture", module=module) for module in modules)]
    assert check_constraints(lines, classes, [_toy(BRANCHES, INHERITED)]) == (
        ConstraintCheck("toy", 0, (), (NotChecked("Shelf", "rooms", "Furniture", reason),)),
    )


@pytest.mark.parametrize(
    ("failed", "who"),
    [
        ({"Shelf"}, "the class"),
        ({"Furniture"}, "the parent"),
        ({"Shelf", "Furniture"}, "the class and the parent"),
    ],
)
def test_a_category_that_rests_on_no_answer_is_not_checked(failed, who):
    child, parent = (
        replace(_line(name, best), failed=name in failed)
        for name, best in (("Shelf", "C"), ("Furniture", "A"))
    )
    reason = f"no answer is behind the category of {who}"
    assert _check(PAIR, BRANCHES, child=child, parent=parent) == ConstraintCheck(
        "toy", 0, (), (NotChecked("Shelf", "rooms", "Furniture", reason),)
    )


def test_a_tag_that_rests_on_no_answer_hides_no_finding_on_what_was_judged():
    child, parent = _line("Shelf", "C", "large"), _line("Furniture", "A", "small")
    child = replace(child, tags={"size": replace(child.tags["size"], failed=True)})
    check = _check(PAIR, TAG_PAIR, INHERITED, child=child, parent=parent)
    assert [finding.message for finding in check.findings] == [PAIR["message"]]
    assert check.checked == 0
    assert [pair.reason for pair in check.not_checked] == ["no answer is behind size of the class"]


def test_a_parent_without_a_readable_reply_gives_no_finding(tmp_path, monkeypatch):
    def claude(args, stdin, cwd, env, timeout):
        asked = json.loads(stdin)
        if asked["class"]["label"] == "LibraryReader":
            return Completed([], 0, NOTHING_READABLE, "")
        reply = json.loads(answered(stdin).stdout)
        for answer in reply["structured_output"]["answers"]:
            if answer["question"] in ("1", "1.2", "1.2.2"):  # the way to Process
                answer["word"] = "no"
        return Completed([], 0, json.dumps(reply), "")

    monkeypatch.setattr(cli, "start_claude", claude)
    out = tmp_path / "run"
    assert cli.main(command(out, "--yes", "--runs", "1", "--no-second-look")) == 0

    best = {line.label: (line.best, line.failed) for line in read_run(out).lines}
    assert best["YoungReader"] == ("process", False)
    assert best["LibraryReader"][1]
    report = (out / "report.md").read_text(encoding="utf-8")
    assert "Pairs of a class and a direct parent checked: 0. Findings: none." in report
    line = "- YoungReader, below LibraryReader: no answer is behind the category of the parent"
    assert line in report.split("Pairs not checked:")[1].splitlines()


@pytest.mark.parametrize("weak", ["Shelf", "Furniture", None])
@pytest.mark.parametrize(("rule", "field"), [(PAIR, "band"), (TAG_PAIR, "size_band")])
def test_a_finding_is_in_doubt_when_a_band_behind_it_is_weak(rule, field, weak):
    bands = {
        name: {field: "weak" if name == weak else "leaning"} for name in ("Shelf", "Furniture")
    }
    child = _line("Shelf", "C", "large", **bands["Shelf"])
    check = _check(rule, child=child, parent=_line("Furniture", **bands["Furniture"]))
    assert [finding.in_doubt for finding in check.findings] == [weak is not None]


def test_a_finding_over_a_tag_is_not_in_doubt_for_another_weak_result():
    child, parent = _line("Shelf", size="large", band="weak"), _line("Furniture", band="weak")
    [finding] = _check(TAG_PAIR, child=child, parent=parent).findings
    assert not finding.in_doubt


def test_a_framework_without_constraints_has_no_check():
    lines = [_line("Shelf", "C"), _line("Furniture")]
    assert check_constraints(lines, CLASSES, [_toy()]) == ()


def test_a_walk_has_no_check():
    lines = [
        _line("Shelf", "C", band=None, size_band=None),
        _line("Furniture", band=None, size_band=None),
    ]
    assert check_constraints(lines, CLASSES, [_toy(BRANCHES)]) == ()


def _run(out: Path, framework: str, *more: str, model: Path = FIX / "model") -> Path:
    answers = str(FIX / f"answers-{framework}-tree.yaml")
    command = ["run", str(model), "--framework", framework, "--answers", answers]
    assert cli.main([*command, "--out", str(out), *more]) == 0
    return out


def _of_run(folder: Path) -> tuple[ConstraintCheck, ...]:
    """The checks from the record alone."""
    finished = read_run(folder)
    return check_constraints(finished.lines, finished.info.classes, finished.frameworks())


@pytest.mark.parametrize(
    ("framework", "found"),
    [
        ("d3", []),
        ("ufo-ontouml", [(None, "kind", "role", "OntoUML rigidSortalCantSpecializeAntiRigid")]),
        ("ontoclean", [("rigidity", "rigid", "anti-rigid", "OntoClean, constraint 1")]),
    ],
)
def test_the_constraints_shipped_find_the_mistakes_put_in_the_invented_answers(
    tmp_path, framework, found
):
    [check] = _of_run(_run(tmp_path / "run", framework))
    assert (check.framework, check.checked, check.not_checked) == (framework, 1, ())
    assert [(f.label, f.parent) for f in check.findings] == [
        ("YoungReader", "LibraryReader")
    ] * len(found)
    for finding, (tag, best, parent_best, source) in zip(check.findings, found, strict=True):
        assert (finding.tag, finding.best, finding.parent_best) == (tag, best, parent_best)
        assert source in finding.message
        assert finding.mistake_type == MistakeType.ROLE_CONFUSED_WITH_ITS_BEARER


def test_a_rescore_without_the_model_gives_the_same_findings(tmp_path):
    model = tmp_path / "model"
    shutil.copytree(FIX / "model", model)
    run = _run(tmp_path / "run", "ontoclean", model=model)
    before = _of_run(run)
    shutil.rmtree(model)

    assert cli.main(["rescore", str(run)]) == 0

    assert _of_run(run) == before
    assert before[0].findings


def test_a_run_of_one_class_lists_its_parent_as_not_checked(tmp_path):
    [check] = _of_run(_run(tmp_path / "run", "ontoclean", "--class", "YoungReader"))
    assert (check.checked, check.findings) == (0, ())
    assert [(pair.label, pair.parent) for pair in check.not_checked] == [
        ("YoungReader", "LibraryReader")
    ]
