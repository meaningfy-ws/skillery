"""The reports of concept-classification for a run that asks the whole tree, on invented classes."""

import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/concept-classification/scripts"))

from classifier.adapters.report import tree_report_texts
from classifier.domain.framework import Framework, MistakeType
from classifier.domain.results import (
    ConstraintCheck,
    Finding,
    NotChecked,
    RecordedTreeAnswer,
    ResultLine,
    TreeLine,
)
from classifier.domain.settings import TreeSettings

from tests.test_cc_gold import TOY

SETTINGS = TreeSettings(
    mode="tree", answerer="scripted", answers="/answers.yaml", answers_sha256="0"
)
NOT_CALIBRATED = "The bands are not calibrated: the scale and the limits are starting guesses."
COPY = ResultLine(
    label="BookCopy",
    module="loans",
    framework="toy",
    best="object",
    runner_up="agent",
    band="leaning",
    deciding=0.75,
    weakest=0.75,
    share=1.0,
    assumption="one copy on a shelf",
    scores={"event": 0.05, "agent": 0.2, "object": 0.7, "q2: Neither": 0.05},
)
PERIOD = ResultLine(
    label="LoanPeriod",
    module="loans",
    framework="toy",
    best="event",
    band="weak",
    deciding=0.441176,
    weakest=0.25,
    share=0.5,
    outside="q2: Neither",
    scores={"event": 0.25, "agent": 0.0625, "object": 0.0625, "q2: Neither": 0.625},
)


def _call(
    line: ResultLine, run: int, *answers: tuple[str, tuple[str | None, ...], str], look: int = 1
) -> TreeLine:
    return TreeLine(
        key=f"{line.label}-{run}-{look}",
        label=line.label,
        module=line.module,
        framework=line.framework,
        framework_version="1.0",
        mode="tree",
        run=run,
        look=look,
        model="toy-model",
        answers=tuple(RecordedTreeAnswer(*answer) for answer in answers),
    )


def _reports(
    *lines: ResultLine,
    calls: tuple[TreeLine, ...] = (),
    framework: Framework = TOY,
    settings: TreeSettings = SETTINGS,
) -> tuple[str, str]:
    """The report up to its tables, and the detail."""
    texts = tree_report_texts(lines, calls, [framework], settings, [])
    assert list(texts) == ["report.md", "report-detail.md"]
    return _parts(texts["report.md"])[0], texts["report-detail.md"]


def _parts(brief: str) -> tuple[str, str]:
    """The report up to its tables, and what stands under the heading of the findings."""
    tables, section = brief.split("\n## Constraint findings\n")
    return tables, section


def test_the_weak_results_come_first_and_are_marked():
    """Scenario: A weak result is never shown as a sure one.

    Scenario: A report with one weak result.
    """
    loan = ResultLine("BookLoan", "loans", "toy", "event", "object", "firm", assumption="a | b")
    room = ResultLine("ReadingRoom", "rooms", "toy", "object", "event", "weak", assumption="a room")
    brief, _ = _reports(COPY, room, loan, PERIOD)
    assert brief == (
        "# Classification report\n"
        "\n"
        f"{NOT_CALIBRATED}\n"
        "\n"
        "## Toy tree (toy, version 1.0)\n"
        "\n"
        "| Class | Best category | Band | Runner-up | Assumption | Outside |\n"
        "|---|---|---|---|---|---|\n"
        "| ReadingRoom | Object (in doubt) | **weak** | Event | a room |  |\n"
        "| LoanPeriod | Event (in doubt) | **weak** | none | no answer |"
        ' "What is LoanPeriod?" -> Neither |\n'
        "| BookCopy | Object | leaning | Agent | one copy on a shelf |  |\n"
        "| BookLoan | Event | firm | Object | a \\| b |  |\n"
    )


def test_a_table_without_a_way_out_has_no_column_for_it():
    brief, _ = _reports(COPY)
    assert brief.splitlines()[-3:] == [
        "| Class | Best category | Band | Runner-up | Assumption |",
        "|---|---|---|---|---|",
        "| BookCopy | Object | leaning | Agent | one copy on a shelf |",
    ]


def test_the_least_certain_step_stands_after_the_assumption_and_in_the_detail():
    card = replace(COPY, label="Card|A", weakest=0.6, weakest_step="q1: No")
    brief, detail = _reports(card, PERIOD)
    assert brief.splitlines()[-4:] == [
        "| Class | Best category | Band | Runner-up | Assumption | Least certain step | Outside |",
        "|---|---|---|---|---|---|---|",
        "| LoanPeriod | Event (in doubt) | **weak** | none | no answer |  "
        '| "What is LoanPeriod?" -> Neither |',
        r"| Card\|A | Object | leaning | Agent | one copy on a shelf "
        r'| "Does Card\|A happen?" -> No |  |',
    ]
    lowest = "- Lowest lead on the path to the best category: "
    assert [row for row in detail.splitlines() if row.startswith(lowest)] == [
        f'{lowest}0.600, at "Does Card|A happen?" -> No',
        f"{lowest}0.250",
    ]


def test_each_framework_has_its_own_table_and_columns():
    other = TOY.model_copy(update={"id": "other", "name": "Other tree"})
    elsewhere = ResultLine("LoanPeriod", "loans", "other", "agent", "event", "firm", assumption="x")
    texts = tree_report_texts([PERIOD, elsewhere], [], [TOY, other], SETTINGS, [])
    first, second = _parts(texts["report.md"])[0].split("\n## ")[1:]
    assert "Outside" in first
    assert second.splitlines()[2:] == [
        "| Class | Best category | Band | Runner-up | Assumption |",
        "|---|---|---|---|---|",
        "| LoanPeriod | Agent | firm | Event | x |",
    ]
    detail = texts["report-detail.md"]
    assert [row for row in detail.splitlines() if row.startswith("##")] == [
        "## LoanPeriod (loans)",
        "### Toy tree (toy, version 1.0)",
        "### Other tree (other, version 1.0)",
    ]


def test_a_calibrated_run_does_not_carry_the_calibration_line():
    calibrated = SETTINGS.model_copy(update={"calibrated_from": "/gold.yaml"})
    for text in _reports(COPY, settings=calibrated):
        assert "calibrated" not in text
    for text in _reports(COPY):
        assert text.splitlines()[2] == NOT_CALIBRATED


def test_a_single_run_is_said_to_show_no_agreement():
    once = "Each class was asked once, so the share of the runs says nothing about agreement."
    single = SETTINGS.model_copy(update={"runs": 1})
    calibrated = single.model_copy(update={"calibrated_from": "/gold.yaml"})
    for text in _reports(COPY, settings=single):
        assert text.splitlines()[1:6] == ["", NOT_CALIBRATED, "", once, ""]
    for text in _reports(COPY, settings=calibrated):
        assert text.splitlines()[1:4] == ["", once, ""]
    for text in _reports(COPY):
        assert once not in text


def test_the_detail_has_the_figures_every_score_and_the_answers_of_each_run():
    calls = (
        _call(
            PERIOD,
            2,
            ("q2", ("no", None, "yes"), "a stretch of time"),
            ("q1", (None,), ""),
        ),
        _call(
            PERIOD,
            1,
            ("q1", ("probably no",), "it is measured"),
            ("q2", ("no", "no", "yes"), "neither one"),
        ),
        _call(PERIOD, 1, ("q1", ("yes",), "the second look"), look=2),
        _call(COPY, 1, ("q1", ("no",), "another class")),
    )
    _, detail = _reports(PERIOD, calls=calls)
    assert detail == (
        "# Classification detail\n"
        "\n"
        f"{NOT_CALIBRATED}\n"
        "\n"
        "## LoanPeriod (loans)\n"
        "\n"
        "### Toy tree (toy, version 1.0)\n"
        "\n"
        "- Best category: Event (in doubt)\n"
        "- Band: **weak**\n"
        "- Lead at the step that decides between the best two: 0.441\n"
        "- Lowest lead on the path to the best category: 0.250\n"
        "- Share of the runs whose own best category is this one: 0.500\n"
        "\n"
        "Scores, highest first:\n"
        "\n"
        '- Way out: "What is LoanPeriod?" -> Neither: 0.625\n'
        "- Event: 0.250 (best category)\n"
        "- Agent: 0.062\n"
        "- Object: 0.062\n"
        "\n"
        "Answers:\n"
        "\n"
        "- Does LoanPeriod happen?\n"
        "  - Run 1: probably no. Reason: it is measured\n"
        "  - Run 2: no answer\n"
        "- What is LoanPeriod?\n"
        "  - Run 1: Someone: no, Something: no, Neither: yes. Reason: neither one\n"
        "  - Run 2: Someone: no, Something: no answer, Neither: yes. Reason: a stretch of time\n"
    )


def test_scores_level_but_for_noise_keep_the_order_of_the_file():
    level = {"event": 0.1, "agent": 0.3, "object": 0.1 + 0.2, "q2: Neither": 0.3}
    _, detail = _reports(ResultLine("A", "m", "toy", "agent", "object", "leaning", scores=level))
    scores = detail.split("highest first:\n\n")[1].split("\n\n")[0].splitlines()
    assert [row.rsplit(": ", 1)[0] for row in scores] == [
        "- Agent",
        "- Object",
        '- Way out: "What is A?" -> Neither',
        "- Event",
    ]


def test_only_classes_of_one_name_have_their_module_in_the_table():
    """The weak row stands apart from its namesake; one class under two frameworks is no namesake."""
    other = TOY.model_copy(update={"id": "other"})
    namesake = ResultLine("BookCopy", "a|b", "toy", "agent", "event", "weak", assumption="x")
    lines = [COPY, PERIOD, replace(PERIOD, framework="other"), namesake]
    brief = tree_report_texts(lines, [], [TOY, other], SETTINGS, [])["report.md"]
    rows = [row for row in brief.splitlines() if row.startswith("| ")]
    assert [row.split(" | ")[0] for row in rows] == [
        "| Class",
        "| LoanPeriod",
        r"| BookCopy (a\|b)",
        "| BookCopy (loans)",
        "| Class",
        "| LoanPeriod",
    ]


def test_two_classes_of_one_name_are_told_apart_in_the_detail():
    other = ResultLine("BookCopy", "archive", "toy", "agent", "event", "firm")
    calls = (_call(COPY, 1, ("q1", ("no",), "lent")), _call(other, 1, ("q1", ("no",), "stored")))
    _, detail = _reports(COPY, other, calls=calls)
    first, second = detail.split("\n## ")[1:]
    assert first.startswith("BookCopy (loans)\n")
    assert second.startswith("BookCopy (archive)\n")
    assert ("lent" in first, "stored" in first) == (True, False)
    assert ("lent" in second, "stored" in second) == (False, True)


def test_an_option_with_a_colon_is_shown_whole():
    question = TOY.questions[1]
    options = [question.options[0], question.options[2].model_copy(update={"label": "No: other"})]
    changed = question.model_copy(update={"options": options})
    tree = TOY.model_copy(update={"questions": [TOY.questions[0], changed]})
    line = ResultLine("A", "m", "toy", "agent", band="weak", outside="q2: No: other")
    brief, _ = _reports(line, framework=tree)
    assert brief.splitlines()[-1].endswith('| "What is A?" -> No: other |')


def test_markup_in_a_name_or_a_reason_shows_as_written():
    line = ResultLine(
        "- <b>A</b>|B", "a_*b*", "toy", "agent", "event", "weak", assumption="**z**\n| w"
    )
    question = TOY.questions[0].model_copy(update={"text": "[] happens?"})
    tree = TOY.model_copy(update={"questions": [question, *TOY.questions[1:]]})
    calls = (_call(line, 1, ("q1", ("no",), "![x](y)\n# w")),)
    brief, detail = _reports(line, calls=calls, framework=tree)
    assert brief.splitlines()[-1] == (
        r"| - \<b>A\</b>\|B | Agent (in doubt) | **weak** | Event | \*\*z\*\* \| w |"
    )
    rows = detail.splitlines()
    assert r"## - \<b>A\</b>|B (a\_\*b\*)" in rows
    assert r"- \- \<b>A\</b>|B happens?" in rows
    assert r"  - Run 1: no. Reason: !\[x](y) # w" in rows


def test_the_same_input_gives_the_same_reports():
    assert _reports(COPY, PERIOD) == _reports(COPY, PERIOD)


FINDING = Finding(
    label="BookCopy",
    module="loans",
    parent="LoanPeriod",
    parent_module="loans",
    tag=None,
    best="object",
    parent_best="event",
    message="A thing | below an event.",
    mistake_type=MistakeType.ROLE_CONFUSED_WITH_ITS_BEARER,
    in_doubt=False,
)
INTRODUCTION = (
    "A finding is a question for the modeller. It rests on the best values above, which may be "
    "wrong. Nothing in the model or in the results was changed."
)
FINDINGS_HEAD = [
    "| Class | Best of the class | Parent | Best of the parent | Finding | Possible mistake "
    "| Rests on a weak band |",
    "|---|---|---|---|---|---|---|",
]


def _section(*checks: ConstraintCheck, lines: tuple[ResultLine, ...] = (COPY, PERIOD)) -> list[str]:
    """The section on the findings; all before it stays as it is without the checks."""
    other = TOY.model_copy(update={"id": "other", "name": "Other *tree*"})
    before = tree_report_texts(lines, [], [TOY, other], SETTINGS, [])
    after = tree_report_texts(lines, [], [TOY, other], SETTINGS, checks)
    assert after["report-detail.md"] == before["report-detail.md"]
    tables, section = _parts(after["report.md"])
    assert tables == _parts(before["report.md"])[0]
    return section.splitlines()


def test_the_findings_stand_after_the_tables_with_those_in_doubt_first():
    over_tag = replace(FINDING, tag="size", best="large", parent_best="small", message="Too large.")
    doubtful = replace(over_tag, mistake_type=None, in_doubt=True)
    missing = NotChecked("LoanPeriod", "loans", "Span_*", "the parent is not here")
    checks = (
        ConstraintCheck("toy", 3, (FINDING, over_tag, doubtful), ()),
        ConstraintCheck("other", 0, (), (missing,)),
    )
    bearer = "role confused with its bearer"
    assert _section(*checks) == [
        "",
        INTRODUCTION,
        "",
        "### Toy tree (toy, version 1.0)",
        "",
        "Pairs of a class and a direct parent checked: 3. Findings: 3.",
        "",
        *FINDINGS_HEAD,
        "| BookCopy | size: large | LoanPeriod | size: small | Too large. | not named | **yes** |",
        r"| BookCopy | Object | LoanPeriod | Event | A thing \| below an event. "
        f"| {bearer} | no |",
        f"| BookCopy | size: large | LoanPeriod | size: small | Too large. | {bearer} | no |",
        "",
        r"### Other \*tree\* (other, version 1.0)",
        "",
        "Pairs of a class and a direct parent checked: 0. Findings: none.",
        "",
        "Pairs not checked:",
        "",
        r"- LoanPeriod, below Span\_\*: the parent is not here",
    ]


def test_the_frameworks_without_constraints_are_named():
    unchecked = "Not checked, because the framework has no constraints"
    other = r"Other \*tree\* (other, version 1.0)"
    assert _section() == ["", f"{unchecked}: Toy tree (toy, version 1.0), {other}."]
    assert _section(ConstraintCheck("toy", 1, (), ()))[:6] == [
        "",
        INTRODUCTION,
        "",
        f"{unchecked}: {other}.",
        "",
        "### Toy tree (toy, version 1.0)",
    ]


def test_a_finding_names_the_module_of_a_class_that_several_define():
    lines = (COPY, PERIOD, replace(COPY, module="a|b"), replace(PERIOD, module="rooms"))
    finding = replace(FINDING, module="a|b", message="![x](y)")
    missing = NotChecked("BookCopy", "a|b", "Item", "several modules define the parent: a, b_*")
    section = _section(ConstraintCheck("toy", 1, (finding,), (missing,)), lines=lines)
    [row] = [line for line in section if line.startswith("| BookCopy")]
    assert row.startswith(r"| BookCopy (a\|b) | Object | LoanPeriod (loans) | Event | !\[x](y) |")
    assert section[-1] == (
        r"- BookCopy (a|b), below Item: several modules define the parent: a, b\_\*"
    )
