"""The EPIC method leaves a low-code repository to its own path (#1168), whitespace collapsed."""

from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parent.parent / "skills"


def _collapsed(skill: str) -> str:
    return " ".join((SKILLS / skill / "SKILL.md").read_text(encoding="utf-8").split())


@pytest.mark.parametrize("skill", ["epic-planning", "epic-delivery"])
def test_the_epic_method_reads_the_style_before_its_first_step(skill: str) -> None:
    text = _collapsed(skill)
    guard = (
        "**Read the style first.** If the repository's settings (`skillery-conf.toml`, or "
        "`development-style.toml` in a repository not yet moved) say `style = \"low-code\"`, this "
        "method does not apply: say so, start no EPIC or stage, and follow `development-style` "
        "(a change on the platform: `platform-realisation`). Only an owner's decision recorded in "
        "`AGENTS.md` keeps the EPIC method."
    )

    assert guard in text
    assert text.index("## Workflow") < text.index(guard)
    first_step = {"epic-planning": "**Mark first.**", "epic-delivery": "### Sessions"}[skill]
    assert text.index(guard) < text.index(first_step)


def test_harden_names_the_parts_it_covers() -> None:
    assert (
        "The decision of a `harden` names the parts it covers, for example workflows, access "
        "rights and stored data, and the checks it adds. They hold for a change to those parts "
        "only; every other change, such as a label on a page, needs the change cycle of "
        "`platform-realisation` and the end-to-end checks of `ui-testing`, no more. If the "
        "decision names no parts, ask the owner once and record the answer in it."
    ) in _collapsed("development-style")
