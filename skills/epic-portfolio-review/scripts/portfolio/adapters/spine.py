"""Reads the spine's files: the open changes, their text, the archive and the catalogue names. Read-only."""

import re
from pathlib import Path

from portfolio.models import Line

SCOPE = ("proposal.md", "design.md", "tasks.md", "handover.md")
_DATE = r"\d{4}-\d{2}-\d{2}"
_NUMBERED = re.compile(r"^##\s+\d+\.")
_ANY_H2 = re.compile(r"^##\s")
_TASK = re.compile(r"^\s*-\s+\[([ xX])\]\s*(\d+\.\d+[a-z]?\b)?")
_RUN = re.compile(rf"run\s+\d+,\s*{_DATE}")
_ARCHIVE = "archive"  # the folder of the archived changes, no open change
_UNTICKED = " "  # what stands in the box of a task that is not ticked
_BY_RECOMMENDATION = "by recommendation"
_NEXT_HEADING = "## Next"


class SpineAdapter:
    def __init__(self, repo):
        self.repo = Path(repo)
        self.base = self.repo / "openspec" / "changes"

    def _folders(self):
        if not self.base.is_dir():
            return []
        return [
            f
            for f in sorted(self.base.iterdir())
            if f.is_dir() and f.name != _ARCHIVE and not f.name.startswith(".")
        ]

    def _lines(self, change, name):
        path = self.base / change / name
        if not path.is_file():
            return []
        rel = path.relative_to(self.repo).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        return [Line(rel, n, line) for n, line in enumerate(text.splitlines(), 1)]

    def changes(self):
        return [f.name for f in self._folders() if (f / "proposal.md").is_file()]

    def folders_without_proposal(self):
        return [f.name for f in self._folders() if not (f / "proposal.md").is_file()]

    def header(self, change):
        out = []
        for line in self._lines(change, "proposal.md"):
            if line.text.startswith("## "):
                break
            if line.text.strip():
                out.append(line)
        return out

    def ticks(self, change):
        ticks, section, count = {}, None, 0
        for line in self._lines(change, "tasks.md"):
            if _NUMBERED.match(line.text):
                section, count = re.match(r"^##\s+(\d+)\.", line.text).group(1), 0
            elif _ANY_H2.match(line.text):
                section = None
            elif section is not None and (m := _TASK.match(line.text)):
                count += 1
                ticks[m.group(2) or f"{section}.{count}"] = m.group(1) != _UNTICKED
        return ticks

    def last_run_line(self, change):
        runs = [
            line
            for line in self._lines(change, "evidence/clarity-gate.md")
            if _RUN.search(line.text)
        ]
        return runs[-1] if runs else None

    def scope_text(self, change):
        return [line for name in SCOPE for line in self._lines(change, name)]

    def recommendation_lines(self, change):
        return [line for line in self.scope_text(change) if _BY_RECOMMENDATION in line.text.lower()]

    def handover_next(self, change):
        out, inside = [], False
        for line in self._lines(change, "handover.md"):
            if _ANY_H2.match(line.text):
                inside = line.text.strip() == _NEXT_HEADING
            elif inside:
                out.append(line)
        return out

    def archived(self):
        arch = self.base / _ARCHIVE
        found = (
            [re.fullmatch(rf"({_DATE})-(.+)", f.name) for f in sorted(arch.iterdir())]
            if arch.is_dir()
            else []
        )
        return [(m.group(2), m.group(1)) for m in found if m]

    def _names(self, folder, files):
        path = self.repo / folder
        if not path.is_dir():
            return []
        return sorted(
            p.stem if files else p.name
            for p in path.iterdir()
            if p.is_file() == files and not p.name.startswith(".")
        )

    def skill_names(self):
        return self._names("skills", False)

    def agent_names(self):
        return self._names("agents", True)

    def mod_names(self):
        return self._names("mods", False)
