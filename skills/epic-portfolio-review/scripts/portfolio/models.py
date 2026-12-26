"""The values of the portfolio facts report. No I/O; imports nothing of the package."""

from dataclasses import dataclass


class UnavailableError(Exception):
    """A capability the adapters need is missing; a service turns it into a Skip (D-8)."""

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


Unavailable = UnavailableError  # the name the package and its tests import


@dataclass(frozen=True, order=True)
class Line:
    """One line of a spine file, kept for evidence as `path:number`."""

    path: str
    number: int
    text: str

    @property
    def where(self):
        return f"{self.path}:{self.number}"


@dataclass(frozen=True, order=True)
class Commit:
    hash: str
    path: str = ""


@dataclass(frozen=True, order=True)
class Deletion:
    """A line a commit deleted from a path."""

    hash: str
    line: str


@dataclass(frozen=True, order=True)
class Issue:
    id: str
    title: str = ""


@dataclass(frozen=True, order=True)
class Change:
    """One open change; sorts by id."""

    id: str
    shaped: str = ""
    last_touch: str = ""
    ticked: int = 0
    tasks: int = 0
    last_run: str = ""
    recommended: int = 0
    position: str = ""
    header: str = ""


@dataclass(frozen=True, order=True)
class Flag:
    """A check's finding; sorts by check, change, evidence, detail."""

    check: str
    change: str
    evidence: str
    detail: str = ""


@dataclass(frozen=True, order=True)
class Skip:
    check: str
    reason: str


@dataclass(frozen=True)
class Report:
    changes: tuple = ()
    flags: tuple = ()
    skips: tuple = ()
    trace_lines: tuple = (0, 0)
