"""The types the classifier's layers share: a class, an ask and its answer, and the results."""

from collections.abc import Collection, Mapping
from dataclasses import dataclass
from typing import Final, Literal, Protocol

Confidence = Literal["high", "medium", "low", "cannot_tell"]
# "no-tree": the framework has tags only
Outcome = Literal["classified", "uncertain", "unclassified", "no-definition", "error", "no-tree"]
TagState = Literal["classified", "uncertain", "error"]
Look = Literal[1, 2]  # 2: a second look, at a weak result
Mark = Literal["stated", "assumed"]  # stated: it follows from the model of the project
ASSUMED: Mark = "assumed"

CLASSIFIED: Final = "classified"
UNCERTAIN: Final = "uncertain"
UNCLASSIFIED: Final = "unclassified"
NO_DEFINITION: Final = "no-definition"
ERROR: Final = "error"
NO_TREE: Final = "no-tree"
ANSWERED: Final = "answered"  # of a tag set: each of its tags has its own state

CANNOT_TELL = "cannot_tell"
DOUBTFUL_CONFIDENCES = ("low", CANNOT_TELL)


class ClassifierError(Exception):
    """The base of every error that ends the command with a message."""


class ModelError(ClassifierError):
    """The model cannot be read: a path is missing, or holds no LinkML class."""


class AnswererError(Exception):
    """A failed ask that costs one class or one tag only: the run goes on, so no ClassifierError."""


class FatalAnswererError(ClassifierError):
    """A failure that no further ask can mend: the run stops."""


class BudgetExhaustedError(FatalAnswererError):
    """The cap on calls is reached; fatal, so that the walk lets it through to the run."""


class UnknownClassError(ClassifierError):
    """A selected class is not defined in the model; raised before any call."""


class AnswererDownError(FatalAnswererError):
    """The answerer cannot be reached or refuses: the run stops, to be resumed."""


@dataclass(frozen=True)
class SlotContext:
    name: str
    range: str
    description: str | None


@dataclass(frozen=True)
class Statement:
    """What a model says of an instance of a class."""

    text: str
    mark: Mark


@dataclass(frozen=True)
class ClassContext:
    """What the classifier knows about one class of the model."""

    label: str
    definition: str | None  # None when absent or blank
    slots: tuple[SlotContext, ...]
    parents: tuple[str, ...]  # is_a first, then mixins
    module: str  # the stem of the schema file's name
    statements: tuple[Statement, ...] = ()  # of its description, if it has one

    @property
    def is_defined(self) -> bool:
        """Whether there is a definition to go by: the mode `walk` asks nothing without one."""
        return bool((self.definition or "").strip())


@dataclass(frozen=True)
class Ask:
    question_id: str
    text: str
    options: tuple[str, ...]  # the option labels
    framework_id: str
    framework_version: str


@dataclass(frozen=True)
class Answer:
    choice: str  # an option label, or `cannot_tell`
    confidence: Confidence
    reason: str


class Answerer(Protocol):
    """What the classifier asks of any model."""

    def answer(self, ask: Ask, context: ClassContext) -> Answer: ...


@dataclass(frozen=True)
class TreeAsk:
    """One question or tag of a call that asks a whole framework."""

    question_id: str  # or the id of the tag
    text: str  # exactly as in the framework's file
    premise: str  # the answers that lead to the question; "" for the first one and for a tag
    options: tuple[str, ...]  # the option labels, or the values of the tag
    is_tag: bool = False

    @property
    def one_word(self) -> bool:
        """Whether one word is asked for; else one for each option, as for every tag."""
        return not self.is_tag and takes_one_word(self.options)


@dataclass(frozen=True)
class TreeCall:
    asks: tuple[TreeAsk, ...]
    framework_id: str
    framework_version: str
    run: int
    look: Look
    scale: tuple[str, ...]  # the words offered
    model: str | None = None  # that is asked; None: the one of the run


@dataclass(frozen=True)
class TreeAnswer:
    question_id: str
    words: tuple[str | None, ...]  # as `read_words` gives them
    reason: str


class TreeAnswerer(Protocol):
    """What the classifier asks of any model in the modes `tree` and `question`."""

    def answer_tree(self, call: TreeCall, context: ClassContext) -> tuple[TreeAnswer, ...]: ...


def takes_one_word(options: Collection[str]) -> bool:
    """Whether a question takes one word, for its `Yes`; any other takes one for each option."""
    return sorted(options) == ["No", "Yes"]


def read_words(given: object, ask: TreeAsk, scale: Collection[str]) -> tuple[str | None, ...]:
    """The words a reply gave to an ask: one word, or a mapping of "1", "2".. to words.

    What is no word of the scale is None, a missing answer: no number of a reply is ever read.
    """
    if ask.one_word:
        return (_word(given, scale),)
    by_position = given if isinstance(given, Mapping) else {}
    return tuple(_word(by_position.get(str(n)), scale) for n in range(1, len(ask.options) + 1))


def _word(given: object, scale: Collection[str]) -> str | None:
    word = given.strip().lower() if isinstance(given, str) else None
    return word if word in scale else None


@dataclass(frozen=True)
class Step:
    """One answered question of a walk."""

    question_id: str
    question: str
    choice: str
    confidence: str
    reason: str
    concept: str

    @property
    def doubtful(self) -> bool:
        return self.confidence in DOUBTFUL_CONFIDENCES or self.choice == CANNOT_TELL


@dataclass(frozen=True)
class WalkResult:
    outcome: Outcome
    category: str | None  # the leaf category id; None when the walk ended without one
    trail: tuple[Step, ...]
    concept: str | None = None  # of the last question answered (cannot_tell, unclassified)


@dataclass(frozen=True)
class TagResult:
    """One tag answered for one class."""

    tag_id: str
    state: TagState
    value: str | None  # None for cannot_tell and for an error
    reason: str | None
    confidence: str | None
    question: str = ""  # the tag's text, for the detail report


@dataclass(frozen=True)
class TagSetResult:
    tag_set_id: str
    state: Literal["answered", "no-definition"]
    tags: tuple[TagResult, ...]


@dataclass(frozen=True)
class FrameworkEntry:
    """One class under one framework: what the report prints."""

    framework_id: str
    version: str
    result: WalkResult
    tag_sets: tuple[TagSetResult, ...] = ()


@dataclass(frozen=True)
class ClassRun:
    """One class under every framework of the run, in the order of the frameworks."""

    label: str  # the ClassContext's label
    module: str
    entries: tuple[FrameworkEntry, ...]
