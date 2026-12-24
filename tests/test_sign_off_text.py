"""Text invariant of integrity-guard DEC-1: no live text asks the developer to sign off scenarios (R-0033).

No line of the file list matches the sign-off pattern, unless the line holds `R-0033` or the heading
that CHK-10 cites.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "skills/project-setup/assets/templates/docs/modules/ROOT/pages/develop"

FILES = (
    ROOT / "skills/bdd-gherkin/SKILL.md",
    ROOT / "skills/epic-planning/SKILL.md",
    ROOT / "skills/test-strategy/references/inventory.md",
    ROOT / "skills/test-strategy/references/shaping.md",
    TEMPLATES / "agents.adoc",
    TEMPLATES / "testing.adoc",
    ROOT / "skills/test-strategy/SKILL.md",
)

# Live pages that also use sign-off for other things (the review gate): only a line naming scenarios counts.
PAGES = (
    ROOT / "docs/modules/ROOT/pages/development/index.adoc",
    ROOT / "docs/modules/ROOT/pages/practice/ai-coding/build-lifecycle.adoc",
    ROOT / "docs/modules/ROOT/pages/practice/roles-and-raci.adoc",
)

PATTERN = re.compile(r"signs? (them |the scenarios )?off|sign-off", re.IGNORECASE)
WIDE = re.compile(r"sign(s|ed)? (them |the scenarios )?off|sign-off", re.IGNORECASE)
CITED_HEADING = "Scenario sign-off and the traceability check"


def _offending(path: Path) -> list[str]:
    return [
        f"{path.relative_to(ROOT)}:{n}: {line.strip()}"
        for n, line in enumerate(path.read_text().splitlines(), 1)
        if PATTERN.search(line) and "R-0033" not in line and CITED_HEADING not in line
    ]


def _offending_scenarios(path: Path) -> list[str]:
    return [
        f"{path.relative_to(ROOT)}:{n}: {line.strip()}"
        for n, line in enumerate(path.read_text().splitlines(), 1)
        if WIDE.search(line) and "scenario" in line.lower() and "R-0033" not in line
    ]


def test_no_scenario_sign_off_text():
    found = [hit for path in FILES for hit in _offending(path)]
    found += [hit for path in PAGES for hit in _offending_scenarios(path)]
    assert found == []
