"""Reads `openspec/roadmap.yaml`: the issue entries (PF-5) and the derived position. Read-only; a missing
capability raises `Unavailable` (D-8)."""

from pathlib import Path

from portfolio.models import Issue, Unavailable

_ID = "id"  # the key an issue entry must hold


class RoadmapAdapter:
    def __init__(self, repo):
        self.repo = Path(repo)

    def issues(self):
        path = self.repo / "openspec" / "roadmap.yaml"
        if not path.is_file():
            raise Unavailable("no openspec/roadmap.yaml")
        try:
            import yaml  # imported here so a missing reader is one capability, not an import failure
        except ImportError:
            raise Unavailable("no yaml reader (PyYAML) to read openspec/roadmap.yaml") from None
        entries = (yaml.safe_load(path.read_text(encoding="utf-8", errors="replace")) or {}).get(
            "issues"
        ) or []
        return [
            Issue(str(e[_ID]), str(e.get("title", "")))
            for e in entries
            if isinstance(e, dict) and _ID in e
        ]

    def position(self, change):
        """The derived position, labelled as read without the roadmap's group or predecessor (D-8)."""
        try:
            from skillery_roadmap import derive

            label = derive.position(self.repo, change, derive.changes(self.repo)).label
        except Exception as error:  # absent or raising: the column is skipped, with the reason
            raise Unavailable(
                f"skillery_roadmap gave no position ({type(error).__name__})"
            ) from None
        return f"{label} (no group or predecessor)"
