"""Text invariants of mutation-on-changed-code (design.md D-4, D-5; INV-3, INV-4).

T-1 the tester's brief, T-2 the ledger, T-3 the ADQ reason, T-4 measuring.md.
"""

from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / "skills"
BRIEFS = SKILLS / "epic-delivery" / "references" / "team-and-briefs.md"


def _section(path, heading):
    """The text under a `## ` heading, up to the next one."""
    return path.read_text(encoding="utf-8").split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]


def test_adq_mutation_row_keeps_its_reason_and_names_the_tester():
    matrix = (SKILLS / "test-strategy" / "references" / "software.md").read_text(encoding="utf-8")
    row = next(line for line in matrix.splitlines() if "weekly mutation runs dropped" in line)
    cells = [cell.strip() for cell in row.strip("|").split("|")]
    assert cells[0] == "ADQ"
    assert cells[1].startswith("Not covered: weekly mutation runs dropped")
    assert (
        "the tester runs mutation on changed code in the Critical tier (`epic-delivery`)"
        in cells[1]
    )
    assert cells[2:] == ["none yet", "none yet", "none yet", "the developer", "accepted"]


def test_measuring_says_how_to_read_a_changed_code_run():
    section = _section(SKILLS / "test-suite-care" / "references" / "measuring.md", "Mutation (W-8)")
    for part in (
        "`make mutate-changed",
        "`<file>:<line>: survivor: <original> -> <replacement>`",
        "stderr",
        "killed",
        "survived",
        "undecided",
        "untested",
        "`mutation not run: <reason>`",
        "equivalent (a non-empty reason)",
        "open",
        "`ty`",
        "counted nowhere",
    ):
        assert part in section, part


def test_ledger_has_the_mutation_row_after_the_tester():
    lines = (
        (SKILLS / "epic-delivery" / "references" / "stage-loop.md")
        .read_text(encoding="utf-8")
        .splitlines()
    )
    tester = next(i for i, line in enumerate(lines) if line.startswith("| Adversarial tester "))
    row = lines[tester + 1]
    assert row.startswith("| Mutation on changed code")
    for part in (
        "Critical tier (`assurance-profile`)",
        "after the riskiest task",
        "MEDIUM: only by a `D-n`",
        "`test-suite-care` `references/measuring.md`",
        "| Tester; the lead reads every row and decides the open ones |",
    ):
        assert part in row, part


def test_tester_brief_holds_the_mutation_step():
    section = _section(BRIEFS, "Adversarial tester")
    brief = [line for line in section.splitlines() if line.startswith(">")]
    added = [
        line
        for line in brief
        if "mutat" in line.lower() or "beartype" in line or "survivor" in line
    ]
    assert len(added) <= 4
    assert all(len(line) <= 200 for line in added), [len(line) for line in added]
    text = " ".join(line.removeprefix("> ") for line in added)
    for rule in (
        # when (DEC-1, DEC-4, INV-4)
        'only `tier = "critical"`',
        "no profile = Standard",
        "`mutation` not `off`",
        "after the riskiest task",
        "MEDIUM: if a `D-n` asks",
        "make mutate-changed BASE=<base> HEAD=<head>",
        "brief's range ends",
        # the count line, or why there is none
        "stderr line as printed",
        "`mutation: no, <reason>`",
        "a condition or `make` fails",
        "undecided, untested, or 0 killed and 0 survived",
        # one row per survivor, one ending each (INV-3)
        "A row per survivor",
        "`<file:line> <mutant>: killed <test>`",
        "`equivalent: <reason>`",
        "`open`",
        ".gates/<stage>-mutation.txt",
        "path, 3 counts, open rows",
        "`test-suite-care` `references/measuring.md`",
    ):
        assert rule in text, rule
    assert (
        "lead reads the rows file and returns a report with a missing row, ending or reason"
        in section
    )
