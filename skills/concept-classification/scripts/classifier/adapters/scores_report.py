"""The scores of a run and the comparison of runs, in Markdown."""

from collections.abc import Iterable, Sequence

from classifier.adapters.markdown import cell, inline
from classifier.services.compare import Comparison, Row
from classifier.services.gold import GoldScores, GoldSet, Ratio, Scores

SCORES_NAME = "scores.md"
NOT_SCORED = "not scored"  # of a run that is not comparable with the first
LEFT_OUT = "Entries not scored, by framework"
GOLD_FIGURES = {
    "Best category right": "best_right",
    "Best category or runner-up right": "best_or_runner_up_right",
    "Wrong ones marked weak": "wrong_marked_weak",
    "Firm ones right": "firm_right",
    '"None fits" entries left without a category or weak': "none_fits",
}


def scores_text(run: str, scores: Scores, gold: GoldSet) -> str:
    """The text of `scores.md`; `scores` are those against this gold set."""
    figures = {**_run_figures(scores), **_gold_figures(scores.gold)}
    source = (
        f"Gold set: {gold.model}, version {gold.model_version}. Labelled by {gold.labelled_by} "
        f"on {gold.labelled_on}, checked by {gold.checked_by}."
    )
    lines = [f"# Scores: {inline(run)}", "", inline(source), ""]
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


def comparison_text(comparison: Comparison) -> str:
    """One row per run; the gold columns only when a run was scored against gold."""
    with_gold = any(row.scores.gold for row in comparison.rows)
    figures = [_figures(row.scores, with_gold=with_gold) for row in comparison.rows]
    header = ["Run", *figures[0], *(f"Setting: {name}" for name in comparison.settings)]
    rows = [
        (_run_name(number, row), *values.values(), *map(_setting, row.settings))
        for number, (row, values) in enumerate(zip(comparison.rows, figures, strict=True), start=1)
    ]
    lines = ["# Comparison of runs", "", *_table(header, rows)]
    if not comparison.settings:
        lines += ["", "No setting differs."]
    return "\n".join(lines) + "\n"


def _run_name(number: int, row: Row) -> str:
    """Numbered in the order given: two runs may have folders of one name."""
    return f"{number}. {row.name}{'' if row.comparable else ' (not comparable)'}"


def _setting(value: str | None) -> str:
    return "not recorded" if value is None else value


def _figures(scores: Scores, *, with_gold: bool) -> dict[str, str]:
    if not with_gold:
        return _run_figures(scores)
    left_out = (_not_scored(scores.gold) or "none") if scores.gold else NOT_SCORED
    return {**_run_figures(scores), **_gold_figures(scores.gold), LEFT_OUT: left_out}


def _run_figures(scores: Scores) -> dict[str, str]:
    return {
        "No category": _said(scores.no_category),
        "Weak": _said(scores.weak),
        "Mean share of runs that agree": (
            "none" if scores.mean_share is None else f"{scores.mean_share:.2f}"
        ),
        "Calls": str(scores.calls),
    }


def _gold_figures(gold: GoldScores | None) -> dict[str, str]:
    return {
        title: _said(getattr(gold, field)) if gold else NOT_SCORED
        for title, field in GOLD_FIGURES.items()
    }


def _said(ratio: Ratio) -> str:
    if ratio.percent is None:
        return "none to count"
    return f"{ratio.part} of {ratio.whole} ({ratio.percent:.0f}%)"


def _table(header: Sequence[str], rows: Iterable[Sequence[str]]) -> list[str]:
    return [_row(header), "|" + "---|" * len(header), *map(_row, rows)]


def _row(texts: Sequence[str]) -> str:
    return f"| {' | '.join(map(cell, texts))} |"
