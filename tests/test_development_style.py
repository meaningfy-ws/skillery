"""The development-style data files: the styles and their phases (D-2)."""
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILLS = REPO / "skills"
ASSETS = SKILLS / "development-style" / "assets"


def _rows(path: Path) -> list[list[str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [line.split("\t") for line in lines if line.strip() and not line.startswith("#")]


def test_there_are_exactly_three_styles_with_their_paths_and_tiers() -> None:
    rows = _rows(ASSETS / "styles.tsv")
    assert sorted(rows) == [
        ["engineered", "setup,engineered", "standard"],
        ["low-code", "setup,discovery,platform,reassessment", "script"],
        ["prototype-first", "setup,discovery,fate", "script"],
    ]


def _blocks() -> dict[str, list[list[str]]]:
    blocks: dict[str, list[list[str]]] = {}
    for row in _rows(ASSETS / "phases.tsv"):
        blocks.setdefault(row[0], []).append(row[1:])
    return blocks


def _paths() -> dict[str, list[str]]:
    return {row[0]: row[1].split(",") for row in _rows(ASSETS / "styles.tsv")}


def test_every_style_starts_with_setup() -> None:
    for style, path in _paths().items():
        assert path[0] == "setup", style


def test_every_path_block_exists_and_every_block_is_used() -> None:
    used = {block for path in _paths().values() for block in path}
    assert used == set(_blocks())


def test_phases_are_numbered_in_order_within_each_block() -> None:
    for block, phases in _blocks().items():
        assert [n for n, _, _ in phases] == [str(i) for i in range(1, len(phases) + 1)], block


def test_discovery_is_held_once_and_shared() -> None:
    sharing = {style for style, path in _paths().items() if "discovery" in path}
    assert sharing == {"prototype-first", "low-code"}
    blocks = _blocks()
    discovery = {phase for _, phase, _ in blocks.pop("discovery")}
    for block, phases in blocks.items():
        assert not discovery & {phase for _, phase, _ in phases}, block


def test_every_owner_is_a_skill_or_planned() -> None:
    # development-style is named before its SKILL.md exists (task 1.4).
    skills = {path.parent.name for path in SKILLS.glob("*/SKILL.md")}
    for row in _rows(ASSETS / "phases.tsv"):
        assert row[3] in skills | {"planned", "development-style"}, row
