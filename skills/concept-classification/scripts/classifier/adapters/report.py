"""The report and its detail: the same results give the same text, so no timestamp."""

from collections import Counter
from collections.abc import Collection, Sequence

from classifier.adapters.markdown import cell, inline, line_start
from classifier.domain.framework import Framework, Question
from classifier.domain.results import WEAK, RecordedTreeAnswer, ResultLine, TreeLine
from classifier.domain.scoring import COMPARED_DECIMALS
from classifier.domain.settings import TreeSettings
from classifier.domain.types import (
    CANNOT_TELL,
    ERROR,
    NO_TREE,
    UNCERTAIN,
    UNCLASSIFIED,
    ClassRun,
    FrameworkEntry,
    TagResult,
    takes_one_word,
)

BRIEF_NAME = "report.md"
DETAIL_NAME = "report-detail.md"
BRIEF_TITLE = "# Classification report"
DETAIL_TITLE = "# Classification detail"
NO_CATEGORY = "no category"
CANNOT_TELL_TEXT = "cannot tell"
NOT_CALIBRATED = "The bands are not calibrated: the scale and the limits are starting guesses."
ASKED_ONCE = "Each class was asked once, so the share of the runs says nothing about agreement."
NO_ANSWER = "no answer"
NONE = "none"


def report_texts(runs: Sequence[ClassRun], frameworks: Sequence[Framework]) -> dict[str, str]:
    """Both reports by file name; `frameworks` are those of the run, in its order."""
    return {BRIEF_NAME: _brief(runs, frameworks), DETAIL_NAME: _detail(runs, frameworks)}


def _brief(runs: Sequence[ClassRun], frameworks: Sequence[Framework]) -> str:
    lines = [BRIEF_TITLE]
    for position, framework in enumerate(frameworks):
        lines += ["", f"## {_title(framework)}", "", "| Class | Category |", "|---|---|"]
        lines += [
            f"| {cell(run.label)} | {cell(_value(run.entries[position], framework))} |"
            for run in runs
        ]
    return "\n".join(lines) + "\n"


def _detail(runs: Sequence[ClassRun], frameworks: Sequence[Framework]) -> str:
    lines = [DETAIL_TITLE]
    for run in runs:
        lines += ["", f"## {inline(f'{run.label} ({run.module})')}"]
        for entry, framework in zip(run.entries, frameworks, strict=True):
            lines += ["", f"### {_title(framework)}", "", line_start(_outcome(entry, framework))]
            answers = _answers(entry, run.label)
            if answers:
                lines += ["", *(f"{number}. {text}" for number, text in enumerate(answers, 1))]
    return "\n".join(lines) + "\n"


def _title(framework: Framework) -> str:
    return inline(f"{framework.name} ({framework.id}, version {framework.version})")


def _value(entry: FrameworkEntry, framework: Framework) -> str:
    if entry.result.outcome == NO_TREE:
        pairs = [f"{tag.tag_id}: {tag.value}" for tag in _tags(entry) if tag.value]
        return ", ".join(pairs) or NO_CATEGORY
    return _category(entry, framework) or NO_CATEGORY


def _category(entry: FrameworkEntry, framework: Framework) -> str | None:
    labels = (c.label for c in framework.categories if c.id == entry.result.category)
    return next(labels, None)


def _outcome(entry: FrameworkEntry, framework: Framework) -> str:
    """How the walk ended, in plain words."""
    result = entry.result
    category = _category(entry, framework)
    if category:
        doubt = ", with a doubtful answer on the way" if result.outcome == UNCERTAIN else ""
        return f"{category}{doubt}."
    if result.outcome == NO_TREE and _tags(entry):
        return "Tags only."
    reasons = {
        UNCERTAIN: f'stopped at "{result.concept}" with "{CANNOT_TELL_TEXT}"',
        UNCLASSIFIED: f'the framework ends without one at "{result.concept}"',
        ERROR: "a question got no answer, or an answer outside its options",
    }
    return f"No category: {reasons.get(result.outcome, 'the class has no definition')}."


def _answers(entry: FrameworkEntry, label: str) -> list[str]:
    """Each question, with the class named in it, and what was answered."""
    asked = [
        (step.question, f"{_said(step.choice)} ({_said(step.confidence)}): {step.reason}")
        for step in entry.result.trail
    ]
    asked += [(tag.question, _tag_answer(tag)) for tag in _tags(entry)]
    return [
        f"{line_start(text.replace('[]', label))} -> {inline(answer)}" for text, answer in asked
    ]


def _tag_answer(tag: TagResult) -> str:
    if tag.state == ERROR:
        return "no valid answer"
    return f"{tag.value or CANNOT_TELL_TEXT} ({_said(tag.confidence)}): {tag.reason}"


def _tags(entry: FrameworkEntry) -> list[TagResult]:
    return [tag for tag_set in entry.tag_sets for tag in tag_set.tags]


def _said(word: str | None) -> str:
    return CANNOT_TELL_TEXT if word == CANNOT_TELL else str(word)


def tree_report_texts(
    lines: Sequence[ResultLine],
    calls: Sequence[TreeLine],
    frameworks: Sequence[Framework],
    settings: TreeSettings,
) -> dict[str, str]:
    """Both reports of a run in the mode `tree`, by file name."""
    note = [] if settings.calibrated_from else ["", NOT_CALIBRATED]
    if settings.runs == 1:
        note += ["", ASKED_ONCE]
    classes = dict.fromkeys((line.label, line.module) for line in lines)
    named = Counter(label for label, _ in classes)
    shared = {label for label, count in named.items() if count > 1}
    brief = [BRIEF_TITLE, *note]
    for framework in frameworks:
        own_lines = [line for line in lines if line.framework == framework.id]
        brief += _tree_table(own_lines, framework, shared)
    detail = [DETAIL_TITLE, *note]
    for label, module in classes:
        detail += ["", f"## {inline(f'{label} ({module})')}"]
        for framework in frameworks:
            key = (label, module, framework.id)
            own_calls = [c for c in calls if (c.label, c.module, c.framework) == key]
            for line in lines:
                if line.key == key:
                    detail += _tree_detail(line, own_calls, framework)
    return {BRIEF_NAME: "\n".join(brief) + "\n", DETAIL_NAME: "\n".join(detail) + "\n"}


def _tree_table(
    lines: Sequence[ResultLine], framework: Framework, shared: Collection[str]
) -> list[str]:
    """One row per class, the weak ones first; the last column only when a row has a way out.

    `shared` holds the labels that several modules define: their rows name the module.
    """
    columns = ["Class", "Best category", "Band", "Runner-up", "Assumption", "Outside"]
    rows = [
        [
            cell(f"{line.label} ({line.module})" if line.label in shared else line.label),
            cell(_best(line, framework)),
            _band(line),
            cell(_label(line.runner_up, framework)),
            cell(NO_ANSWER if line.assumption is None else line.assumption),
            cell(_way_out(line.outside, line.label, framework)) if line.outside else "",
        ]
        for line in sorted(lines, key=lambda line: line.band != WEAK)
    ]
    shown = len(columns) if any(line.outside for line in lines) else len(columns) - 1
    table = [columns, *rows]
    head, *body = [f"| {' | '.join(row[:shown])} |" for row in table]
    return ["", f"## {_title(framework)}", "", head, "|" + "---|" * shown, *body]


def _best(line: ResultLine, framework: Framework) -> str:
    doubt = " (in doubt)" if line.band == WEAK else ""
    return _label(line.best, framework) + doubt


def _band(line: ResultLine) -> str:
    return f"**{WEAK}**" if line.band == WEAK else str(line.band)


def _label(category: str | None, framework: Framework) -> str:
    return next((c.label for c in framework.categories if c.id == category), NONE)


def _way_out(name: str, label: str, framework: Framework) -> str:
    """A way out, `<question id>: <option label>`, with its question in full."""
    question_id, _, option = name.partition(": ")
    text = next(question.text for question in framework.questions if question.id == question_id)
    return f'"{text.replace("[]", label)}" -> {option}'


def _tree_detail(line: ResultLine, calls: Sequence[TreeLine], framework: Framework) -> list[str]:
    """The figures, every score, and the answers at the first look."""
    answers = {
        call.run: {answer.id: answer for answer in call.answers} for call in calls if call.look == 1
    }
    asked = []
    for question in framework.questions:
        asked.append(f"- {line_start(question.text.replace('[]', line.label))}")
        asked += [
            f"  - Run {run}: {inline(_tree_answer(answers[run].get(question.id), question))}"
            for run in sorted(answers)
        ]
    return [
        "",
        f"### {_title(framework)}",
        "",
        f"- Best category: {inline(_best(line, framework))}",
        f"- Band: {_band(line)}",
        f"- Lead at the step that decides between the best two: {_figure(line.deciding)}",
        f"- Lowest lead on the path to the best category: {_figure(line.weakest)}",
        f"- Share of the runs whose own best category is this one: {_figure(line.share)}",
        "",
        "Scores, highest first:",
        "",
        *_score_items(line, framework),
        "",
        "Answers:",
        "",
        *asked,
    ]


def _score_items(line: ResultLine, framework: Framework) -> list[str]:
    """Every leaf and way out; equal scores keep the order of the file, which `scores` has."""
    categories = {category.id for category in framework.categories}
    ranked = sorted(
        line.scores.items(), key=lambda item: round(item[1], COMPARED_DECIMALS), reverse=True
    )
    items = []
    for name, score in ranked:
        text = (
            line_start(_label(name, framework))
            if name in categories
            else f"Way out: {inline(_way_out(name, line.label, framework))}"
        )
        mark = " (best category)" if name == line.best else ""
        items.append(f"- {text}: {_figure(score)}{mark}")
    return items


def _tree_answer(answer: RecordedTreeAnswer | None, question: Question) -> str:
    """The words of one run for a question, and its reason."""
    if answer is None:
        return NO_ANSWER
    words = [word or NO_ANSWER for word in answer.words]
    options = [option.label for option in question.options]
    if not takes_one_word(options):
        words = [f"{option}: {word}" for option, word in zip(options, words, strict=True)]
    reason = f". Reason: {answer.reason}" if answer.reason else ""
    return ", ".join(words) + reason


def _figure(value: float | None) -> str:
    return NONE if value is None else f"{value:.3f}"
