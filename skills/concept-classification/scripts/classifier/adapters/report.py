"""The report and its detail: the same results give the same text, so no timestamp."""

from collections import Counter, defaultdict
from collections.abc import Collection, Mapping, Sequence

from classifier.adapters.markdown import cell, inline, line_start
from classifier.domain.framework import Framework, Question, tag_tree
from classifier.domain.results import (
    DONE,
    FAILED,
    NOT_AGAIN,
    PENDING,
    WEAK,
    ConstraintCheck,
    DescriptionLine,
    Finding,
    RecordedTreeAnswer,
    ResultLine,
    TagLine,
    TreeLine,
)
from classifier.domain.scoring import compared, split_way_out
from classifier.domain.settings import TreeSettings
from classifier.domain.types import (
    ASSUMED,
    CANNOT_TELL,
    ERROR,
    NO_TREE,
    UNCERTAIN,
    UNCLASSIFIED,
    ClassRun,
    FrameworkEntry,
    TagResult,
)

BRIEF_NAME = "report.md"
DETAIL_NAME = "report-detail.md"
BRIEF_TITLE = "# Classification report"
DETAIL_TITLE = "# Classification detail"
NO_CATEGORY = "no category"
NO_VALUE = "no value"
ASKING_FAILED = "asking failed"
CANNOT_TELL_TEXT = "cannot tell"
NOT_CALIBRATED = "The bands are not calibrated: the scale and the limits are starting guesses."
ASKED_ONCE = "Each class was asked once, so the share of the runs says nothing about agreement."
NO_ANSWER = "no answer"
NONE = "none"
FINDINGS_TITLE = "Constraint findings"
FINDINGS_NOTE = (
    "A finding is a question for the modeller. It rests on the best values above, which may be "
    "wrong. Nothing in the model or in the results was changed."
)
FINDING_COLUMNS = (
    "Class",
    "Best of the class",
    "Parent",
    "Best of the parent",
    "Finding",
    "Possible mistake",
    "Rests on a weak band",
)
NO_CONSTRAINTS = "Not checked, because the framework has no constraints"
DESCRIPTIONS_TITLE = "Class descriptions"
ASSUMED_NOTE = (
    "Before the questions, the model described each class, and every question was asked with that "
    "description. It assumed these statements, which the model of the project does not say. A "
    "wrong one can lead to a wrong result: check them, and put what is missing in the definition."
)
STATED_NOTE = (
    "What the model said of each class before the questions. It is the model that calls a "
    "statement stated or assumed."
)
NOTHING_ASSUMED = "Nothing was assumed."
NOTHING_SAID = "No class was described."
NOT_DESCRIBED = "Not described, because no reply could be read"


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
        pairs = [
            f"{tag.tag_id}: {ASKING_FAILED if tag.state == ERROR else tag.value or NO_VALUE}"
            for tag in _tags(entry)
        ]
        return ", ".join(pairs) or NO_CATEGORY
    if entry.result.outcome == ERROR:
        return ASKING_FAILED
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
    if result.outcome == ERROR:
        cause = "a question got no answer, or an answer outside its options"
        return f"{ASKING_FAILED.capitalize()}: {cause}."
    reasons = {
        UNCERTAIN: f'stopped at "{result.concept}" with "{CANNOT_TELL_TEXT}"',
        UNCLASSIFIED: f'the framework ends without one at "{result.concept}"',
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
    checks: Sequence[ConstraintCheck],
) -> dict[str, str]:
    """Both reports of a run, but no walk, by file name; `checks` are of its constraints."""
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
    brief += _findings_section(checks, frameworks, shared)
    detail = [DETAIL_TITLE, *note]
    for label, module in classes:
        detail += ["", f"## {inline(f'{label} ({module})')}"]
        for framework in frameworks:
            key = (label, module, framework.id)
            own_calls = [c for c in calls if (c.label, c.module, c.framework) == key]
            for line in lines:
                if line.key == key:
                    detail += _looks_detail(line, own_calls, framework)
    return {BRIEF_NAME: "\n".join(brief) + "\n", DETAIL_NAME: "\n".join(detail) + "\n"}


def with_descriptions(texts: Mapping[str, str], lines: Sequence[DescriptionLine]) -> dict[str, str]:
    """Both reports, each with what the model said of the classes; `lines` are in their order."""
    named = Counter(line.label for line in lines)
    shared = {label for label, count in named.items() if count > 1}
    failed = [_named(line.label, line.module, shared) for line in lines if line.statements is None]
    end = ["", f"{NOT_DESCRIBED}: {', '.join(map(inline, failed))}."] if failed else []
    brief, detail = [], []
    for line in lines:
        said = line.statements or ()
        name = f"- {line_start(_named(line.label, line.module, shared))}"
        assumed = [f"  - {line_start(one.text)}" for one in said if one.mark == ASSUMED]
        brief += [name, *assumed] if assumed else []
        every = [f"  - {one.mark.capitalize()}: {inline(one.text)}" for one in said]
        detail += [name, *every] if every else []
    head = ["", f"## {DESCRIPTIONS_TITLE}", ""]
    sections = {
        BRIEF_NAME: [*head, ASSUMED_NOTE, "", *(brief or [NOTHING_ASSUMED]), *end],
        DETAIL_NAME: [*head, STATED_NOTE, "", *(detail or [NOTHING_SAID]), *end],
    }
    return {name: text + "\n".join(sections[name]) + "\n" for name, text in texts.items()}


def _tree_table(
    lines: Sequence[ResultLine], framework: Framework, shared: Collection[str]
) -> list[str]:
    """One row per class, the weak ones first, with the columns that the framework needs.

    `shared` holds the labels that several modules define: their rows name the module.
    """
    ordered = sorted(lines, key=lambda line: line.band != WEAK)
    columns = [
        ["Class", *(cell(_named(line.label, line.module, shared)) for line in ordered)],
        ["Band", *map(_band, ordered)],
    ]
    if any(line.second_look != NOT_AGAIN for line in ordered):
        columns.append(["Second look", *(line.second_look for line in ordered)])
    if framework.questions:
        columns.insert(1, ["Best category", *(cell(_best(line, framework)) for line in ordered)])
        columns.append(
            ["Runner-up", *(cell(_label(line.runner_up, framework)) for line in ordered)]
        )
        columns.append(["Assumption", *(cell(_assumption(line)) for line in ordered)])
    if any(line.weakest_step for line in ordered):
        steps = (_step_cell(line.weakest_step, line.label, framework) for line in ordered)
        columns.append(["Least certain step", *steps])
    if any(line.outside for line in ordered):
        steps = (_step_cell(line.outside, line.label, framework) for line in ordered)
        columns.append(["Outside", *steps])
    for tag in framework.tags:
        tree = tag_tree(framework, tag)
        columns.append([cell(tag.id), *(cell(_best(line.tags[tag.id], tree)) for line in ordered)])
    head, *body = [f"| {' | '.join(row)} |" for row in zip(*columns, strict=True)]
    return ["", f"## {_title(framework)}", "", head, "|" + "---|" * len(columns), *body]


def _named(label: str, module: str, shared: Collection[str]) -> str:
    return f"{label} ({module})" if label in shared else label


def _findings_section(
    checks: Sequence[ConstraintCheck], frameworks: Sequence[Framework], shared: Collection[str]
) -> list[str]:
    """What the constraints found; a framework without any is named, as nothing was checked."""
    lines = ["", f"## {FINDINGS_TITLE}"]
    if checks:
        lines += ["", FINDINGS_NOTE]
    by_id = {framework.id: framework for framework in frameworks}
    unchecked = by_id.keys() - {check.framework for check in checks}
    if unchecked:
        titles = [_title(framework) for framework in frameworks if framework.id in unchecked]
        lines += ["", f"{NO_CONSTRAINTS}: {', '.join(titles)}."]
    for check in checks:
        lines += _findings(check, by_id[check.framework], shared)
    return lines


def _findings(check: ConstraintCheck, framework: Framework, shared: Collection[str]) -> list[str]:
    """The findings of one framework, those in doubt first, and the pairs left unchecked."""
    count = len(check.findings) or NONE
    text = f"Pairs of a class and a direct parent checked: {check.checked}. Findings: {count}."
    lines = ["", f"### {_title(framework)}", "", text]
    if check.findings:
        lines += ["", f"| {' | '.join(FINDING_COLUMNS)} |", "|" + "---|" * len(FINDING_COLUMNS)]
        ordered = sorted(check.findings, key=lambda finding: not finding.in_doubt)
        lines += [_finding_row(finding, framework, shared) for finding in ordered]
    if check.not_checked:
        lines += ["", "Pairs not checked:", ""]
    for pair in check.not_checked:
        pair_text = f"{_named(pair.label, pair.module, shared)}, below {pair.parent}: {pair.reason}"
        lines.append(f"- {line_start(pair_text)}")
    return lines


def _finding_row(finding: Finding, framework: Framework, shared: Collection[str]) -> str:
    def shown(best: str) -> str:
        return f"{finding.tag}: {best}" if finding.tag else _label(best, framework)

    mistake = finding.mistake_type
    texts = [
        _named(finding.label, finding.module, shared),
        shown(finding.best),
        _named(finding.parent, finding.parent_module, shared),
        shown(finding.parent_best),
        finding.message,
        mistake.value.replace("_", " ") if mistake else "not named",
    ]
    return f"| {' | '.join(map(cell, texts))} | {'**yes**' if finding.in_doubt else 'no'} |"


def _best(result: ResultLine | TagLine, framework: Framework) -> str:
    doubts = ["in doubt"] if result.band == WEAK else []
    # else it reads as a judged one
    if result.failed or (isinstance(result, TagLine) and result.missing):
        doubts.append("an answer is missing")
    label = _label(result.best, framework)
    return f"{label} ({', '.join(doubts)})" if doubts else label


def _band(result: ResultLine | TagLine) -> str:
    return f"**{WEAK}**" if result.band == WEAK else str(result.band)


def _assumption(result: ResultLine | TagLine) -> str:
    return NO_ANSWER if result.assumption is None else result.assumption


def _label(category: str | None, framework: Framework) -> str:
    return next((c.label for c in framework.categories if c.id == category), NONE)


def _step_cell(name: str | None, label: str, framework: Framework) -> str:
    return cell(_way_out(name, label, framework)) if name else ""


def _way_out(name: str, label: str, framework: Framework) -> str:
    """A way out, or another step, with its question in full."""
    question_id, option = split_way_out(name)
    text = next(question.text for question in framework.questions if question.id == question_id)
    return f'"{text.replace("[]", label)}" -> {option}'


def _looks_detail(line: ResultLine, calls: Sequence[TreeLine], framework: Framework) -> list[str]:
    """The result with the answers it rests on, then the one that a second look replaced."""
    title = _title(framework)
    first = [call for call in calls if call.look == 1]
    if line.first is None:
        why = {PENDING: PENDING, FAILED: f"{FAILED}, as its own result rests on no answer"}
        said = why.get(line.second_look)
        again = [f"- Second look: {said}; this is the result of the first look"] if said else []
        return _tree_detail(title, line, first, framework, again)
    second = [call for call in calls if call.look != 1]
    models = ", ".join(dict.fromkeys(inline(call.model) for call in second))
    again = [f"- Second look: {DONE}, with {models}; the first look follows"]
    return [
        *_tree_detail(title, line, second, framework, again),
        *_tree_detail(f"{title}: the first look", line.first, first, framework, []),
    ]


def _tree_detail(
    title: str,
    line: ResultLine,
    calls: Sequence[TreeLine],
    framework: Framework,
    again: Sequence[str],
) -> list[str]:
    """The figures, every score, and the answers of the calls; then the same for each tag.

    `again` tells of a second look.
    """
    detail = ["", f"### {title}", ""]
    if framework.questions:
        step = line.weakest_step
        where = f", at {inline(_way_out(step, line.label, framework))}" if step else ""
        detail += [
            f"- Best category: {inline(_best(line, framework))}",
            f"- Band: {_band(line)}",
            *again,
            f"- Lead at the step that decides between the best two: {_figure(line.deciding)}",
            f"- Lowest lead on the path to the best category: {_figure(line.weakest)}{where}",
            f"- Share of the runs whose own best category is this one: {_figure(line.share)}",
            *_score_items(line, line.label, framework, "best category"),
            *_answer_items(line.label, calls, framework),
        ]
    else:
        detail += [f"- Band: {_band(line)}", *again]
    for tag in framework.tags:
        detail += _tag_detail(tag.id, line, calls, tag_tree(framework, tag))
    return detail


def _tag_detail(
    tag_id: str, line: ResultLine, calls: Sequence[TreeLine], tree: Framework
) -> list[str]:
    """One lead only: a tag has one step."""
    tag = line.tags[tag_id]
    return [
        "",
        f"#### {inline(tag_id)}",
        "",
        f"- Best value: {inline(_best(tag, tree))}",
        f"- Runner-up: {inline(_label(tag.runner_up, tree))}",
        f"- Band: {_band(tag)}",
        f"- Lead between the best two: {_figure(tag.deciding)}",
        f"- Share of the runs whose own best value is this one: {_figure(tag.share)}",
        f"- Assumption: {inline(_assumption(tag))}",
        *_score_items(tag, line.label, tree, "best value"),
        *_answer_items(line.label, calls, tree),
    ]


def _answer_items(label: str, calls: Sequence[TreeLine], framework: Framework) -> list[str]:
    """Each question with what every run answered to it."""
    answers: dict[int, dict[str, RecordedTreeAnswer]] = defaultdict(dict)
    for call in calls:
        answers[call.run].update({answer.id: answer for answer in call.answers})
    items = ["", "Answers:", ""]
    for question in framework.questions:
        items.append(f"- {line_start(question.text.replace('[]', label))}")
        items += [
            f"  - Run {run}: {inline(_tree_answer(answers[run].get(question.id), question))}"
            for run in sorted(answers)
        ]
    return items


def _score_items(
    result: ResultLine | TagLine, label: str, framework: Framework, best: str
) -> list[str]:
    """Every leaf and way out; equal scores keep the order of the file, which `scores` has."""
    categories = {category.id for category in framework.categories}
    ranked = sorted(result.scores.items(), key=lambda item: compared(item[1]), reverse=True)
    items = ["", "Scores, highest first:", ""]
    for name, score in ranked:
        text = (
            line_start(_label(name, framework))
            if name in categories
            else f"Way out: {inline(_way_out(name, label, framework))}"
        )
        mark = f" ({best})" if name == result.best else ""
        items.append(f"- {text}: {_figure(score)}{mark}")
    return items


def _tree_answer(answer: RecordedTreeAnswer | None, question: Question) -> str:
    """The words of one run for a question, and its reason."""
    if answer is None:
        return NO_ANSWER
    words = [word or NO_ANSWER for word in answer.words]
    options = [option.label for option in question.options]
    if len(words) == len(options):  # else it is the one word for Yes and No
        words = [f"{option}: {word}" for option, word in zip(options, words, strict=True)]
    reason = f". Reason: {answer.reason}" if answer.reason else ""
    return ", ".join(words) + reason


def _figure(value: float | None) -> str:
    return NONE if value is None else f"{value:.3f}"
