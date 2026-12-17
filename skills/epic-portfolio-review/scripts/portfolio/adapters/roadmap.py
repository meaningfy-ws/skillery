"""Reads `openspec/roadmap.yaml`: the issue entries (PF-5). Read-only."""
from pathlib import Path

from portfolio.models import Issue


class RoadmapAdapter:
    def __init__(self, repo):
        self.repo = Path(repo)

    def issues(self):
        import yaml  # imported here so a missing reader is one capability, not an import failure

        text = (self.repo / "openspec" / "roadmap.yaml").read_text(encoding="utf-8", errors="replace")
        entries = (yaml.safe_load(text) or {}).get("issues") or []
        return [Issue(str(e["id"]), str(e.get("title", ""))) for e in entries if isinstance(e, dict) and "id" in e]
