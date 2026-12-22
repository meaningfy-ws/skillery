"""The form of a use case file and its rows: the checkers and their text tests (never skipped).

Design D-1, D-2, D-8; invariants INV-1 (scenario ids) and INV-2 (rows).
"""
import re

# D-2: the first word of a scenario name; group 1 is the use case id
SCENARIO_ID = re.compile(r"^(UC-(?:W\d+|B\d+\.\d+))\.(?:MS|A\d+|E\d+[a-z])$")
REQUIREMENT = "### Requirement: "
SCENARIO = "#### Scenario: "


def requirements(text: str) -> list[tuple[str, list[str], list[str]]]:
    """Each requirement as (name, body lines before its first scenario, scenario names)."""
    found = []
    for line in text.splitlines():
        if line.startswith(REQUIREMENT):
            found.append((line.removeprefix(REQUIREMENT), [], []))
        elif found and line.startswith(SCENARIO):
            found[-1][2].append(line.removeprefix(SCENARIO))
        elif found and not found[-1][2]:
            found[-1][1].append(line)
    return found


def first_word(name: str) -> str:
    return name.split(" ", 1)[0]


def inv1_violations(text: str) -> list[str]:
    """INV-1: each scenario name starts with a D-2 id of its requirement's use case, none twice."""
    violations = []
    seen = set()
    for requirement, _, scenarios in requirements(text):
        for name in scenarios:
            match = SCENARIO_ID.match(first_word(name))
            if not match:
                violations.append(f"{name}: no scenario id")
            elif match[1] != first_word(requirement):
                violations.append(f"{match[0]}: under {first_word(requirement)}")
            elif match[0] in seen:
                violations.append(f"{match[0]}: twice")
            else:
                seen.add(match[0])
    return violations


VALID = """\
### Requirement: UC-W1 A client sends a request and gets an answer
#### Scenario: UC-W1.MS Main success
#### Scenario: UC-W1.A1 Cached answer
#### Scenario: UC-W1.E2a Invalid request
### Requirement: UC-B1.1 The service validates the request
#### Scenario: UC-B1.1.MS Main success
"""


def test_inv1_checker_finds_breaks():
    assert inv1_violations(VALID) == []
    breaks = {
        "UC-W1.E2a": VALID.replace("UC-W1.A1 Cached answer", "UC-W1.E2a Cached answer"),
        "UC-W2.MS": VALID.replace("UC-W1.MS Main success", "UC-W2.MS Main success"),
        "Main success": VALID.replace("UC-W1.MS Main success", "Main success"),
    }
    for name, text in breaks.items():
        found = inv1_violations(text)
        assert len(found) == 1, (name, found)
        assert name in found[0]
