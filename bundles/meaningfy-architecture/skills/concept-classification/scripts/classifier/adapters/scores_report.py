"""The scores of a run and the comparison of runs, in Markdown."""

import re
from collections.abc import Iterable, Sequence
from pathlib import Path

from classifier.adapters.markdown import cell, inline
from classifier.adapters.report import NOT_CALIBRATED
from classifier.adapters.run_record import RUN_NAME
from classifier.services.compare import Comparison, Row
from classifier.services.gold import GoldScores, GoldSet, Ratio, Scores

SCORES_NAME = "scores.md"
NOT_SCORED = "not scored"  # of a run that is not comparable with the first
LEFT_OUT = "Entries not scored, by framework"
NO_CATEGORY = "No category"
NO_CATEGORY_OR_VALUE = "No category, or a tag without a value"  # with a framework of tags only
FULL_VALUES = f"The full values of the settings are in the `{RUN_NAME}` of each run."
HASH = re.compile("[0-9a-f]{64}")
SHORT_HASH = 8  # characters
RUNNER_UP_RIGHT = "Best category or runner-up right"
TWO_VALUES = "entries left out, because their tag has two values only"
GOLD_FIGURES = {
    "Best category right": "best_right",
    RUNNER_UP_RIGHT: "best_or_runner_up_right",
    "Wrong ones marked weak": "wrong_marked_weak",
    "Firm ones right": "firm_right",
    '"None fits" entries left without a category or weak': "none_fits",
}


def scores_text(run: str, scores: Scores, gold: GoldSet, *, calibrated: bool = True) -> str:
    """The text of `scores.md`; `scores` are those against this gold set."""
    note = [] if calibrated else ["", NOT_CALIBRATED]
    figures = {
        **_run_figures(scores, tags_only=scores.tags_only, waits=scores.pending > 0),
        **_gold_figures(scores.gold),
    }
    source = (
        f"Gold set: {gold.model}, version {gold.model_version}. Labelled by {gold.labelled_by} "
        f"on {gold.labelled_on}, checked by {gold.checked_by}."
    )
    lines = [f"# Scores: {inline(run)}", *note, "", inline(source), ""]
    lines += _table(("Figure", "Value"), figures.items())
    if scores.gold:
        lines += _gold_details(scores.gold)
    return "\n".join(lines) + "\n"


def _gold_details(gold: GoldScores) -> list[str]:
    lines = []
    if gold.not_scored:
        reason = "Entries not scored, because the run did not use their framework"
        lines += ["", f"{reason}: {inline(_not_scored(gold))}."]
    lines += ["", "## Questions on the gold paths", ""]
    return lines + _table(
        ("Framework", "Question", "Answers along the gold path"),
        [(q.framework, q.question, _said(q.right)) for q in gold.questions],
    )


def _not_scored(gold: GoldScores) -> str:
    return ", ".join(f"{name} {count}" for name, count in gold.not_scored.items())


def comparison_text(comparison: Comparison, *, calibrated: bool = True) -> str:
    """One column per run; the gold rows only when a run was scored against gold."""
    top = ["# Comparison of runs", *([] if calibrated else ["", NOT_CALIBRATED]), ""]
    runs = comparison.rows
    with_gold = any(run.scores.gold for run in runs)
    tags_only = any(run.scores.tags_only for run in runs)  # one name for the row of all runs
    waits = any(run.scores.pending for run in runs)
    figures = [
        {
            **_run_figures(run.scores, tags_only=tags_only, waits=waits),
            **(_compared_gold(run.scores.gold) if with_gold else {}),
        }
        for run in runs
    ]
    header = ["Figure", *(_run_name(number, run) for number, run in enumerate(runs, start=1))]
    rows = [(title, *(values[title] for values in figures)) for title in figures[0]]
    rows += [
        (f"Setting: {name}", *_shortened([run.settings[place] for run in runs]))
        for place, name in enumerate(comparison.settings)
    ]
    note = FULL_VALUES if comparison.settings else "No setting differs."
    return "\n".join([*top, *_table(header, rows), "", note]) + "\n"


def _run_name(number: int, row: Row) -> str:
    """Numbered in the order given: two runs may have folders of one name."""
    return f"{number}. {row.name}{'' if row.comparable else ' (not comparable)'}"


def _shortened(values: Sequence[str | None]) -> list[str]:
    """The values of one setting, each as short as still tells it from the others."""
    full = {value for value in values if value is not None}
    more = 0
    while len({_short(value, more) for value in full}) < len(full):
        more += 1
    return ["not recorded" if value is None else _short(value, more) for value in values]


def _short(value: str, more: int) -> str:
    """The name of a file with `more` of its folders, or the start of a hash; else the value."""
    if Path(value).is_absolute():
        return "/".join(value.split("/")[-1 - more :])
    return value[: SHORT_HASH + more] if HASH.fullmatch(value) else value


def _compared_gold(gold: GoldScores | None) -> dict[str, str]:
    left_out = (_not_scored(gold) or "none") if gold else NOT_SCORED
    return {**_gold_figures(gold), LEFT_OUT: left_out}


def _run_figures(scores: Scores, *, tags_only: bool, waits: bool) -> dict[str, str]:
    """The figures that need no gold set; `waits`: a run of the table has second looks to make."""
    return {
        NO_CATEGORY_OR_VALUE if tags_only else NO_CATEGORY: _said(scores.no_category),
        "Asking failed": _said(scores.failed),
        "Weak": _said(scores.weak),
        **({"Second looks still to make": str(scores.pending)} if waits else {}),
        "Mean share of runs that agree": (
            "none" if scores.mean_share is None else f"{scores.mean_share:.2f}"
        ),
        "Calls": str(scores.calls),
    }


def _gold_figures(gold: GoldScores | None) -> dict[str, str]:
    figures = {
        title: _said(getattr(gold, field)) if gold else NOT_SCORED
        for title, field in GOLD_FIGURES.items()
    }
    if gold and gold.two_values:
        figures[RUNNER_UP_RIGHT] += f"; {TWO_VALUES}: {gold.two_values}"
    return figures


def _said(ratio: Ratio) -> str:
    if ratio.percent is None:
        return "none to count"
    return f"{ratio.part} of {ratio.whole} ({ratio.percent:.0f}%)"


def _table(header: Sequence[str], rows: Iterable[Sequence[str]]) -> list[str]:
    return [_row(header), "|" + "---|" * len(header), *map(_row, rows)]


def _row(texts: Sequence[str]) -> str:
    return f"| {' | '.join(map(cell, texts))} |"
