"""The affected check (scenario-runner D-10, INV-4): which scenarios need a new verdict.

A scenario is affected when the D-7 hash of what it covers differs from its `baseline.json`, or it has
no baseline. A scenario that cannot be loaded or hashed is listed too (fail closed). Writes nothing.
"""

from dataclasses import dataclass
from pathlib import Path

from tools.scenarios import baseline, layout, record
from tools.scenarios.refusal import Refused


@dataclass(frozen=True)
class Affected:
    id: str
    path: Path
    reason: str


def find_scenarios(root: str | Path) -> list[Path]:
    """Scenario folders under `root` (those with a `scenario.yaml`), in path order; `input/` is not searched."""
    root = Path(root)
    if not root.is_dir():
        return []
    found: list[Path] = []
    for marker in sorted(
        root.rglob("scenario.yaml"), key=lambda p: (len(p.parts), p)
    ):  # outer folders first
        folder = marker.parent
        if not any(parent in folder.parents for parent in found):
            found.append(folder)
    return sorted(found)


def affected(repo: str | Path, root: str | Path) -> list[Affected]:
    """The scenarios under `root` whose covered content differs from their baseline, or that have none."""
    out: list[Affected] = []
    for folder in find_scenarios(root):
        try:
            scenario = layout.load_scenario(folder)
        except (layout.LayoutError, OSError, ValueError) as exc:
            out.append(Affected(folder.name, folder, f"layout: {exc}"))
            continue
        try:
            current = record.covers_hash(repo, scenario.covers, folder)
        except (ValueError, OSError) as exc:
            out.append(Affected(scenario.id, folder, f"cannot hash: {exc}"))
            continue
        try:
            base = baseline.load(folder)
        except Refused:
            out.append(Affected(scenario.id, folder, "baseline unreadable"))
            continue
        if base is None:
            out.append(Affected(scenario.id, folder, "no baseline"))
        elif base.get("covers_hash") != current:
            out.append(Affected(scenario.id, folder, "content differs from the baseline"))
    return out
