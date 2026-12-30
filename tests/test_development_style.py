"""The development-style data files: styles, phases, questions and gate (D-2)."""

import subprocess
from pathlib import Path

import pytest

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


def test_no_phase_of_the_low_code_path_is_planned() -> None:
    blocks = _blocks()
    planned = [
        (block, n)
        for block in _paths()["low-code"]
        for n, _, owner in blocks[block]
        if owner == "planned"
    ]
    assert planned == []


def test_the_three_questions_their_wording_styles_and_ranks() -> None:
    assert _rows(ASSETS / "questions.tsv") == [
        ["1", "Is a business user steering the work live?", "prototype-first", "2"],
        [
            "2",
            "Is the first goal to learn what to build, more than to build it?",
            "prototype-first",
            "2",
        ],
        [
            "3",
            "Will the result run on a low-code platform the organisation operates?",
            "low-code",
            "1",
        ],
    ]


def _resolve(answers: tuple[bool, ...]) -> str:
    """The style of the yes with the lowest rank; engineered when all are no."""
    rows = _rows(ASSETS / "questions.tsv")
    yes = [
        (int(rank), style)
        for (_, _, style, rank), answer in zip(rows, answers, strict=False)
        if answer
    ]
    return min(yes)[1] if yes else "engineered"


@pytest.mark.parametrize(
    ("live", "learn", "platform", "style"),
    [
        (False, False, False, "engineered"),
        (True, False, False, "prototype-first"),
        (False, True, False, "prototype-first"),
        (True, True, False, "prototype-first"),
        (False, False, True, "low-code"),
        (True, False, True, "low-code"),
        (False, True, True, "low-code"),
        (True, True, True, "low-code"),
    ],
)
def test_every_answer_set_gives_one_style(
    live: bool, learn: bool, platform: bool, style: str
) -> None:
    assert _resolve((live, learn, platform)) == style
    assert style in _paths()


def test_the_gate_has_six_rows() -> None:
    assert sorted(_rows(ASSETS / "gate.tsv")) == [
        ["low-code", "carry-on", "low-code"],
        ["low-code", "hand-over", "low-code"],
        ["low-code", "harden", "low-code"],
        ["prototype-first", "discard", "prototype-first"],
        ["prototype-first", "drop", "prototype-first"],
        ["prototype-first", "promote", "engineered"],
    ]


def test_the_seed_form_holds_the_fate_decision() -> None:
    seed = (SKILLS / "product-discovery" / "assets" / "prototype-seed.md").read_text("utf-8")
    section = seed.split("\n## Fate decision\n", 1)[1].split("\n## ", 1)[0].lower()
    for field in (
        "outcome",
        "decision id",
        "content approved by",
        "promotion approved by",
        "kept part",
    ):
        assert field in section, field


def test_the_prototype_commit_is_kept_by_a_tag() -> None:
    """#880: a squash merge drops the commit the seed names."""
    seed = (SKILLS / "product-discovery" / "assets" / "prototype-seed.md").read_text("utf-8")
    section = seed.split("\n## Prototype commit\n", 1)[1].split("\n## ", 1)[0]
    assert "tag `prototype/<change id>`" in section
    body = " ".join((SKILLS / "product-discovery" / "SKILL.md").read_text("utf-8").split())
    assert "Commit the prototype, push it as tag `prototype/<id>`" in body


def test_discovery_ends_in_the_fate_decision_not_in_delete_or_keep() -> None:
    body = " ".join((SKILLS / "product-discovery" / "SKILL.md").read_text("utf-8").split())
    assert "delete `prototype/`, or keep it" not in body


@pytest.mark.parametrize(
    ("style", "order"),
    [
        (
            "prototype-first",
            "load the **development-style** skill before you act, and get the fate decision "
            "before you build anything.",
        ),
        ("low-code", "load the **development-style** skill before you act."),
    ],
)
def test_the_written_agents_line_orders_the_skill(tmp_path: Path, style: str, order: str) -> None:
    script = SKILLS / "project-setup" / "scripts" / "scaffold.sh"
    subprocess.run(
        ["bash", str(script), "-p", "trial", "-n", "Trial", "--style", style],
        cwd=tmp_path,
        check=True,
        capture_output=True,
    )
    lines = (tmp_path / "AGENTS.md").read_text("utf-8").splitlines()
    assert f"- **Development style:** {style} (skillery-conf.toml): {order}" in lines


def test_the_interview_lists_the_phases_with_their_owners() -> None:
    interview = SKILLS / "project-setup" / "references" / "interview.md"
    text = " ".join(interview.read_text("utf-8").split())
    assert "list the chosen style's phases in order, each with its owner" in text


def test_the_skill_offers_no_way_past_discovery() -> None:
    body = " ".join((SKILLS / "development-style" / "SKILL.md").read_text("utf-8").split())
    assert "Never offer to skip the prototype" in body
    assert "With no prototype yet, ask what the tool is for" in body


def test_a_promotion_names_the_new_tier_in_the_tier_line() -> None:
    body = " ".join((SKILLS / "development-style" / "SKILL.md").read_text("utf-8").split())
    step = body[body.index("3. Raise the assurance tier") : body.index("4. Re-run")]
    assert "name the new tier in the tier line of `AGENTS.md`" in step


def test_every_archetype_of_a_lighter_style_gets_the_critical_questions() -> None:
    interview = SKILLS / "project-setup" / "references" / "interview.md"
    text = " ".join(interview.read_text("utf-8").split())
    assert "only the `critical` assurance questions, whatever the archetype" in text


def test_only_promote_changes_a_style() -> None:
    changing = {outcome for style, outcome, after in _rows(ASSETS / "gate.tsv") if style != after}
    assert changing == {"promote"}
