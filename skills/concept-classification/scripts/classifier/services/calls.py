"""The calls of a run: how many it will make, the cap on those of one start, several at once."""

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, replace
from math import prod
from queue import SimpleQueue
from threading import Event, Lock, Thread
from typing import ParamSpec, TypeVar

from classifier.domain.framework import Framework
from classifier.domain.settings import TREE, WALK, Mode, TreeSettings, WalkSettings
from classifier.domain.types import (
    AnswererDownError,
    BudgetExhaustedError,
    ClassContext,
    ClassifierError,
)

Given = ParamSpec("Given")
Result = TypeVar("Result")


@dataclass(frozen=True)
class CallCount:
    """The calls of a run, repeats left out."""

    classes: int  # that are asked
    per_class: int  # frameworks in the mode `tree`, questions and tags in the others
    runs: int
    descriptions: int = 0
    second_look: int = 0
    exact: bool = True  # else it is the most the run can make

    @property
    def first_look(self) -> int:
        return prod((self.classes, self.per_class, self.runs))

    @property
    def total(self) -> int:
        return self.descriptions + self.first_look + self.second_look


def count_calls(
    mode: Mode,
    contexts: Sequence[ClassContext],
    frameworks: Sequence[Framework],
    runs: int,
) -> CallCount:
    """The calls of the first look."""
    if mode == WALK:
        defined = [context for context in contexts if (context.definition or "").strip()]
        return CallCount(len(defined), sum(map(_most_asks, frameworks)), runs, exact=False)
    per_class = (
        len(frameworks)
        if mode == TREE
        else sum(len(framework.questions) + len(framework.tags) for framework in frameworks)
    )
    return CallCount(len(contexts), per_class, runs)


def count_run(
    settings: WalkSettings | TreeSettings,
    contexts: Sequence[ClassContext],
    frameworks: Sequence[Framework],
) -> CallCount:
    """The count before any call: a second look may be due at every result."""
    count = count_calls(settings.mode, contexts, frameworks, settings.runs)
    if isinstance(settings, TreeSettings) and settings.describe:
        count = replace(count, descriptions=len(contexts))
    if isinstance(settings, TreeSettings) and settings.second_look:
        count = replace(count, second_look=count.first_look, exact=False)
    return count


def _most_asks(framework: Framework) -> int:
    """The questions on the longest path of the framework, and its tags."""
    by_id = {question.id: question for question in framework.questions}

    def longest(question_id: str) -> int:
        following = [option.next for option in by_id[question_id].options if option.next]
        return 1 + max(map(longest, following), default=0)

    path = longest(framework.questions[0].id) if framework.questions else 0
    return path + len(framework.tags)


class Budget:
    """The calls one start of the command may make; several threads may spend it at once."""

    def __init__(self, max_calls: int) -> None:
        self.max_calls = max_calls
        self._spent = 0
        self._lock = Lock()
        self._closed = Event()  # nothing can be spent any more

    @property
    def spent(self) -> int:
        with self._lock:
            return self._spent

    def spend(self) -> None:
        with self._lock:
            if self._closed.is_set() or self._spent >= self.max_calls:
                raise BudgetExhaustedError("no further call may be made")
            self._spent += 1
            if self._spent == self.max_calls:
                self._closed.set()

    def close(self) -> None:
        """Refuse every further call, also the repeat of one in progress."""
        with self._lock:  # a call that is being paid for is still made
            self._closed.set()

    def pause(self, seconds: float) -> None:
        """Wait before a call is repeated, but no longer than it may be."""
        self._closed.wait(seconds)

    def capped(self, start: Callable[Given, Result]) -> Callable[Given, Result]:
        """The function, each call of which is paid for first."""

        def paid(*args: Given.args, **kwargs: Given.kwargs) -> Result:
            self.spend()
            return start(*args, **kwargs)

        return paid


class EndRequestedError(ClassifierError):
    """The user or the system asked the command to end, with work left."""

    def __init__(self, *, gives_up: bool) -> None:
        super().__init__("stopped on request")
        self.gives_up = gives_up  # when it is the second such request


# From the mildest reason to end a run to the gravest; an error of another kind is graver still.
BY_GRAVITY = (BudgetExhaustedError, EndRequestedError, AnswererDownError, ClassifierError)


class Pool:
    """Does pieces of work, at most `jobs` at once, and ends early without losing an answer."""

    def __init__(
        self, jobs: int, budget: Budget, on_wait: Callable[[], None] = lambda: None
    ) -> None:
        self._jobs = jobs
        self._budget = budget
        self._on_wait = on_wait  # called once, when a request to end finds pieces running
        # The end of a piece, with its error if it failed, or a request to end.
        self._events: SimpleQueue[BaseException | None] = SimpleQueue()
        self._running = 0
        self._errors: list[BaseException] = []

    def request_end(self, *, gives_up: bool) -> None:
        """End the work; the second request that `gives_up` ends the wait for what is running.

        A signal handler may call it: `SimpleQueue.put` is safe there, a lock is not.
        """
        self._events.put(EndRequestedError(gives_up=gives_up))

    def run(self, pieces: Iterable[Callable[[], object]]) -> None:
        """Do every piece, each taken when a thread is free for it.

        On an error or a request to end, no other piece begins and no further call is paid for;
        what is running is awaited, then the gravest error is raised.
        """
        all_begun = False
        try:
            for piece in pieces:
                self._settle(self._jobs - 1)
                if self._errors:
                    break
                # a daemon: one that is given up must not hold up the end of the command
                Thread(target=self._do, args=(piece,), daemon=True).start()
                self._running += 1
            else:
                all_begun = True
        finally:
            self._settle(0)
        is_complete = all_begun and all(map(_is_request, self._errors))
        if self._errors and not is_complete:
            raise max(self._errors, key=_gravity)

    def _settle(self, most: int) -> None:
        """Wait until at most so many pieces are running, and note what happened meanwhile."""
        while self._running > most or not self._events.empty():
            event = self._events.get()
            if isinstance(event, EndRequestedError):
                self._budget.close()
                if event.gives_up and any(_gives_up(error) for error in self._errors):
                    self._running = 0  # nobody waits for them any more
                    raise event
                if self._running and not any(map(_is_request, self._errors)):
                    self._on_wait()
            else:
                self._running -= 1
            if event is not None:
                self._errors.append(event)

    def _do(self, piece: Callable[[], object]) -> None:
        with _Handed(self._end_piece):
            piece()

    def _end_piece(self, error: BaseException | None) -> None:
        if error is not None:
            self._budget.close()  # here, before another thread can pay for a call
        self._events.put(error)


class _Handed:
    """Hands the error of its block over, None if there is none, in place of raising it."""

    def __init__(self, hand_over: Callable[[BaseException | None], None]) -> None:
        self._hand_over = hand_over

    def __enter__(self) -> None: ...

    def __exit__(self, _kind: object, error: BaseException | None, _trace: object) -> bool:
        self._hand_over(error)
        return True


def _is_request(error: BaseException) -> bool:
    return isinstance(error, EndRequestedError)


def _gives_up(error: BaseException) -> bool:
    return isinstance(error, EndRequestedError) and error.gives_up


def _gravity(error: BaseException) -> int:
    kinds = enumerate(BY_GRAVITY)
    return next((place for place, kind in kinds if isinstance(error, kind)), len(BY_GRAVITY))
