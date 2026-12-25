"""What the services ask of the outside world (D-11). Adapters implement these; a missing capability
raises `models.Unavailable`."""

from typing import Protocol

from portfolio.models import Commit, Deletion, Issue, Line


class SpineReader(Protocol):
    def changes(self) -> list[str]: ...  # ids of the open changes, sorted
    def header(
        self, change: str
    ) -> list[Line]: ...  # `proposal.md` lines before the first `## `, blanks dropped
    def ticks(
        self, change: str
    ) -> dict[str, bool]: ...  # task id `N.M` -> ticked, numbered sections only
    def last_run_line(self, change: str) -> Line | None: ...  # last run line of the gate log
    def recommendation_lines(
        self, change: str
    ) -> list[Line]: ...  # lines saying "by recommendation"
    def scope_text(
        self, change: str
    ) -> list[Line]: ...  # lines of proposal, design, tasks, handover
    def handover_next(self, change: str) -> list[Line]: ...  # lines of `## Next` in `handover.md`
    def folders_without_proposal(self) -> list[str]: ...
    def archived(self) -> list[tuple[str, str]]: ...  # (id, date) of `archive/YYYY-MM-DD-<id>`
    def skill_names(self) -> list[str]: ...
    def agent_names(self) -> list[str]: ...
    def mod_names(self) -> list[str]: ...  # D-4 subtracts mod names from the archived siblings


class GitHistory(Protocol):
    def shaped(
        self, change: str
    ) -> str | None: ...  # date of the oldest commit adding `proposal.md`
    def last_touch(self, change: str) -> str | None: ...
    def trace_commits(
        self, change: str
    ) -> list[Commit]: ...  # `Refs:`/`Trace:` commits, first path outside `openspec/`
    def trace_count(self) -> tuple[int, int]: ...  # commits with a trace line, all commits
    def deleted_lines(
        self, path: str, issue: str
    ) -> list[Deletion]: ...  # lines of path deleted after `id: <issue>` was added


class RoadmapReader(Protocol):
    def issues(self) -> list[Issue]: ...
    def position(self, change: str) -> str: ...
