"""The framework model, and the checks of the integrity of a framework.

The classes mirror `assets/framework-metamodel.yaml`; a field whose name differs there has an alias.
"""

from collections import Counter, defaultdict
from collections.abc import Collection, Iterable, Iterator, Mapping
from datetime import date
from enum import Enum
from functools import reduce
from graphlib import CycleError, TopologicalSorter
from operator import getitem
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, ValidationError
from pydantic_core import ErrorDetails

from classifier.domain.types import ClassifierError

CONSTRAINTS = "constraints"
NODE_KINDS = {
    "questions": "question",
    "categories": "category",
    "tagSets": "tag set",
    "tags": "tag",
    CONSTRAINTS: "constraint",
}
ABSENT_ERROR = "missing"  # the type pydantic gives to an absent field
ABSENT_FIELDS = {
    "source": "no provenance: missing source",
    "status": "no provenance: missing status",
    "options": "has no options, needs at least one",
    "values": "has no values, needs at least one",
}

Text = Annotated[str, Field(min_length=1)]


class FrameworkError(ClassifierError):
    """A framework is broken or unknown; the message names the node, and the file it was read from."""


class ConstraintKind(str, Enum):
    BRANCH_CONFLICT = "branch_conflict"
    FORBIDDEN_PAIR = "forbidden_pair"
    INHERITED = "inherited"


class MistakeType(str, Enum):
    """The seven alignment mistake types of Bernabe et al. 2023."""

    WRONG_MAIN_BRANCH = "wrong_main_branch"
    TOO_HIGH = "too_high"
    NOT_DEEP_ENOUGH = "not_deep_enough"
    INCORRECT_SIBLING = "incorrect_sibling"
    MISSING_CONTENT = "missing_content"
    IMPRECISION = "imprecision"
    ROLE_CONFUSED_WITH_ITS_BEARER = "role_confused_with_its_bearer"


class ProvenanceStatus(str, Enum):
    COPIED = "copied"
    DERIVED = "derived"


class Node(BaseModel):
    """The common ground of every class below: an unknown field is refused."""

    model_config = ConfigDict(extra="forbid")


class Attribution(Node):
    """Where a framework file comes from, and under which licence."""

    source: Text
    licence: Text
    retrieved: Text
    checked_on: date
    status: ProvenanceStatus
    changes: Text


class Provenance(Node):
    """Where a node comes from; every question, category and tag carries it."""

    source: Text
    status: ProvenanceStatus


class Option(Node):
    """One answer to a question, with exactly one target."""

    label: str
    next: str | None = None
    category: str | None = None
    exit: bool = False


class Question(Provenance):
    id: str
    text: str
    examples: list[str] = []
    concept: str
    options: Annotated[list[Option], Field(min_length=1)]


class Category(Provenance):
    """A leaf of the tree."""

    id: str
    label: str
    definition: str | None = None
    group: str


class Tag(Provenance):
    """One question about a class with its allowed values."""

    id: str
    text: str
    values: Annotated[list[Text], Field(min_length=1)]


class TagSet(Node):
    id: str
    tags: list[Tag]


class Constraint(Node):
    """A check between a class and one of its parents, over their categories or a tag's values."""

    kind: ConstraintKind
    message: str
    mistake_type: MistakeType | None = Field(default=None, alias="mistakeType")
    parent_categories: list[str] = Field(default=[], alias="parentCategories")
    child_categories: list[str] = Field(default=[], alias="childCategories")
    tag: str | None = None
    parent_values: list[str] = Field(default=[], alias="parentValues")
    child_values: list[str] = Field(default=[], alias="childValues")


class Framework(Node):
    """One classification framework: a tree of questions, tag sets, or both."""

    id: str
    name: str
    version: str
    attribution: Attribution
    validated_by: str | None = Field(default=None, alias="validatedBy")
    questions: list[Question] = []
    categories: list[Category] = []
    tag_sets: list[TagSet] = Field(default=[], alias="tagSets")
    constraints: list[Constraint] = []

    @property
    def tags(self) -> list[Tag]:
        """The tags of every tag set."""
        return [tag for tag_set in self.tag_sets for tag in tag_set.tags]


def tag_tree(framework: Framework, tag: Tag) -> Framework:
    """A tag as a tree of one question, whose options and leaves are the values of the tag."""
    origin = {"source": tag.source, "status": tag.status}
    options = [Option(label=value, category=value) for value in tag.values]
    question = Question(id=tag.id, text=tag.text, concept=tag.id, options=options, **origin)
    leaves = [Category(id=value, label=value, group=tag.id, **origin) for value in tag.values]
    parts = {"questions": [question], "categories": leaves, "tag_sets": [], "constraints": []}
    return framework.model_copy(update=parts)


def parse_framework(raw: dict) -> Framework:
    """Check the parsed content of a framework file; the error lists every problem found."""
    try:
        framework = Framework.model_validate(raw)
    except ValidationError as error:
        problems = [_field_problem(raw, details) for details in error.errors()]
        raise FrameworkError("; ".join(problems)) from error
    problems = [
        *_repeat_problems(framework),
        *_option_problems(framework),
        *_tree_problems(framework),
        *_constraint_problems(framework),
    ]
    if problems:
        raise FrameworkError("; ".join(problems))
    return framework


def path_to(framework: Framework, category: str) -> list[tuple[str, str]]:
    """The questions that lead to a category, each with its option, from the leaf upwards."""
    steps = [
        ((question.id, option.label), option)
        for question in framework.questions
        for option in question.options
    ]
    step_to = {option.next: step for step, option in steps if option.next}
    step = next((step for step, option in steps if option.category == category), None)
    path = []
    while step:
        path.append(step)
        step = step_to.get(step[0])
    return path


def _field_problem(raw: dict, details: ErrorDetails) -> str:
    """Say a validation error with the innermost node it is in, instead of a list index."""
    where = details["loc"]
    nodes = [
        i for i in range(1, len(where)) if where[i - 1] in NODE_KINDS and isinstance(where[i], int)
    ]
    if not nodes:
        return ": ".join([*filter(None, [_dotted(where)]), details["msg"]])
    end = nodes[-1] + 1
    kind = NODE_KINDS[where[end - 2]]
    label = f"{kind} '{_node_id(raw, where[:end])}'"
    field = _dotted(where[end:])
    absent = details["type"] == ABSENT_ERROR or not details["input"]
    if absent and field in ABSENT_FIELDS:
        return f"{label}: {ABSENT_FIELDS[field]}"
    return ": ".join([label, *filter(None, [field]), details["msg"]])


def _dotted(where: tuple[int | str, ...]) -> str:
    return ".".join(str(part) for part in where)


def _node_id(raw: dict, where: tuple[int | str, ...]) -> str:
    node = reduce(getitem, where, raw)
    if where[-2] == CONSTRAINTS:
        return str(where[-1])
    return node.get("id", f"#{where[-1]}") if isinstance(node, dict) else f"#{where[-1]}"


def _option_problems(framework: Framework) -> Iterator[str]:
    questions = {question.id for question in framework.questions}
    categories = {category.id for category in framework.categories}
    for question in framework.questions:
        for option in question.options:
            where = f"question '{question.id}': option '{option.label}'"
            targets = sum(map(bool, (option.next, option.category, option.exit)))
            if targets != 1:
                yield f"{where} has {targets} targets, needs exactly one"
            if option.next and option.next not in questions:
                yield f"{where} points to unknown question '{option.next}'"
            if option.category and option.category not in categories:
                yield f"{where} points to unknown category '{option.category}'"


def _repeat_problems(framework: Framework) -> Iterator[str]:
    """Answers are kept by the id of their question or tag, so these two share their ids."""
    questions, categories, tags = framework.questions, framework.categories, framework.tags
    asked = [("question", question.id) for question in questions]
    yield from _repeated_ids([*asked, *(("tag", tag.id) for tag in tags)])
    yield from _repeated_ids([("category", category.id) for category in categories])
    yield from _repeated_ids([("tag set", tag_set.id) for tag_set in framework.tag_sets])
    for question in questions:
        for label in _repeated([option.label for option in question.options]):
            yield f"question '{question.id}': repeats the option '{label}'"
    for tag in tags:
        for value in _repeated(tag.values):
            yield f"tag '{tag.id}': repeats the value '{value}'"


def _repeated_ids(nodes: list[tuple[str, str]]) -> Iterator[str]:
    """Of nodes given by kind and id, those with the id of an earlier one."""
    kinds: dict[str, str] = {}
    for kind, name in nodes:
        if name in kinds:
            yield f"{kind} '{name}': repeats the id of a {kinds[name]}"
        kinds.setdefault(name, kind)


def _repeated(names: list[str]) -> list[str]:
    return [name for name, count in Counter(names).items() if count > 1]


def _tree_problems(framework: Framework) -> Iterator[str]:
    """No path comes back to a question; one leads to each category and to each later question."""
    questions = [question.id for question in framework.questions]
    categories = [category.id for category in framework.categories]
    if questions and not categories:
        yield f"question '{questions[0]}': starts a tree with no category"
    steps = [
        (option, question.id) for question in framework.questions for option in question.options
    ]
    to_question = _origins((option.next, source) for option, source in steps)
    to_category = _origins((option.category, source) for option, source in steps)
    try:
        TopologicalSorter(to_question).prepare()
    except CycleError as error:
        cycle = error.args[1]
        yield f"question '{next(name for name in questions if name in cycle)}': on a cycle"
    yield from _reach_problems("question", questions, to_question, start=questions[:1])
    yield from _reach_problems("category", categories, to_category)


def _origins(steps: Iterable[tuple[str | None, str]]) -> dict[str, list[str]]:
    """By target: the questions with an option that leads to it."""
    origins: dict[str, list[str]] = defaultdict(list)
    for target, source in steps:
        if target:
            origins[target].append(source)
    return origins


def _reach_problems(
    kind: str, names: list[str], origins: Mapping[str, list[str]], start: Collection[str] = ()
) -> Iterator[str]:
    """`path_to` and the scores know one path to a node; `start` is reached without an option."""
    for name in dict.fromkeys(names):
        sources = origins.get(name, [])
        if not sources and name not in start:
            yield f"{kind} '{name}': no option leads to it"
        if len(sources) > 1:
            named = " and ".join(f"question '{source}'" for source in sources)
            yield f"{kind} '{name}': reached twice, from {named}"


def _constraint_problems(framework: Framework) -> Iterator[str]:
    categories = {category.id for category in framework.categories}
    tag_values = {tag.id: tag.values for tag in framework.tags}
    for number, rule in enumerate(framework.constraints):
        if rule.kind == ConstraintKind.BRANCH_CONFLICT:
            continue
        over_tag = rule.kind == ConstraintKind.INHERITED or rule.tag
        problems = (
            _tag_rule_problems(rule, tag_values)
            if over_tag
            else _category_rule_problems(rule, categories)
        )
        yield from (f"constraint '{number}': {problem}" for problem in problems)


def _tag_rule_problems(rule: Constraint, tag_values: dict[str, list[str]]) -> Iterator[str]:
    if not rule.tag:
        yield f"an {rule.kind.value} needs tag"
    elif rule.tag not in tag_values:
        yield f"names unknown tag '{rule.tag}'"
    else:
        allowed = tag_values[rule.tag]
        yield from _side_problems(rule, "parentValues", rule.parent_values, allowed)
        if rule.kind == ConstraintKind.FORBIDDEN_PAIR:
            yield from _side_problems(rule, "childValues", rule.child_values, allowed)


def _category_rule_problems(rule: Constraint, categories: set[str]) -> Iterator[str]:
    yield from _side_problems(rule, "parentCategories", rule.parent_categories, categories)
    yield from _side_problems(rule, "childCategories", rule.child_categories, categories)


def _side_problems(
    rule: Constraint, side: str, names: list[str], known: Collection[str]
) -> Iterator[str]:
    if not names:
        yield f"a {rule.kind.value} needs {side}"
    what = "value" if side.endswith("Values") else "category"
    for name in names:
        if name not in known:
            yield f"{side} names unknown {what} '{name}'"
