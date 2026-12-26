"""Reads the git history with read commands only (D-2: list arguments, no optional locks)."""

import os
import re
import subprocess

from portfolio.models import Commit, Deletion, Unavailable

# D-5: a trace commit counts only for a path outside these
_NOT_WORK = ("openspec/", "CHANGELOG.md", "docs/development/roadmap.")
_ROADMAP = "openspec/roadmap.yaml"
_NUL = "\x00"  # between a commit's hash and its message, as `%x00` writes it


class GitAdapter:
    def __init__(self, repo):
        self.repo = str(repo)
        self._ready = False

    def _run(self, *args):
        try:
            return subprocess.run(
                ["git", "-C", self.repo, *args],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
            )
        except FileNotFoundError:
            raise Unavailable("git is not installed") from None

    def _check(self):
        """The repository is git's own top level and has a commit; else Unavailable (D-8)."""
        top = self._run("rev-parse", "--show-toplevel")
        if top.returncode != 0:
            raise Unavailable("no git repository")
        if os.path.realpath(top.stdout.strip()) != os.path.realpath(self.repo):
            raise Unavailable("the folder is inside another git repository")
        if self._run("rev-parse", "--verify", "-q", "HEAD").returncode != 0:
            raise Unavailable("the repository has no commit")
        self._ready = True

    def _git(self, *args):
        if not self._ready:
            self._check()
        done = self._run(*args)
        return done.stdout if done.returncode == 0 else ""

    def shaped(self, change):
        dates = self._git(
            "log",
            "--follow",
            "--diff-filter=A",
            "--format=%as",
            "--",
            f"openspec/changes/{change}/proposal.md",
        ).split()
        return dates[-1] if dates else None

    def last_touch(self, change):
        return (
            self._git("log", "-1", "--format=%as", "--", f"openspec/changes/{change}").strip()
            or None
        )

    def _messages(self):
        """(hash, message) of every commit, newest first."""
        parts = self._git("log", "--format=%H%x00%B%x01").split("\x01")
        return [tuple(p.strip("\n").split(_NUL, 1)) for p in parts if _NUL in p]

    def trace_commits(self, change):
        trace = re.compile(rf"(?m)^(?:Refs|Trace): {re.escape(change)}\b")
        found = []
        for full, message in self._messages():
            if not trace.search(message):
                continue
            paths = self._git(
                "diff-tree", "--root", "--no-commit-id", "--name-only", "-r", full
            ).split("\n")
            outside = [p for p in paths if p and not p.startswith(_NOT_WORK)]
            if outside:
                found.append(Commit(full[:8], outside[0]))
        return found

    def trace_count(self):
        messages = self._messages()
        trace = re.compile(r"(?m)^(?:Refs|Trace): ")
        return sum(1 for _, message in messages if trace.search(message)), len(messages)

    def deleted_lines(self, path, issue):
        added = self._git(
            "log", "-S", f"id: {issue}", "--format=%H", "--reverse", "--", _ROADMAP
        ).split()
        if not added:
            return []
        deleted, current = [], ""
        for line in self._git(
            "log", f"{added[0]}..HEAD", "-p", "--format=%x00%H", "--", path
        ).splitlines():
            if line.startswith("\x00"):
                current = line[1:9]
            elif line.startswith("-") and not line.startswith("---") and line[1:].strip():
                deleted.append(Deletion(current, line[1:].strip()))
        return deleted
