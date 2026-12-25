# Q&A record: own-code-gate

need: no, and a living spec forbids it (`openspec/specs/quality-checks/spec.md`, "skillery SHALL NOT run the checks on its own code") · needed by the owner and every builder at `make validate` · extends `skills/project-setup/references/modernizing-existing-projects.md` (*Adopting the shared checks*), `ruff.toml.tmpl`, `mypy-ratchet.ini` and `check_test_integrity.py` · smallest: the scaffold's Ruff, formatter and mypy settings run on `tools/`, `skills/` and `tests/`, with a list of files still to clean; left out: any refactoring, contracts, feature files, architecture records

fit: 4 · development shape · consulted: the drivers, ADR-0012, ADR-0021, ADR-0022

## Round 1 (sent 2026-12-25, not answered by the owner)

The coordinator that relays the questions stopped before an answer came. Its run told the planner to
decide and to report the choice. Each answer below is therefore the planner's assumption, equal to
its recommendation, and **not** the owner's word. The owner confirms or corrects them on the draft
pull request.

## Q1: May skillery's own Python be held to the checks its scaffold gives other projects?
- Asked because: `harden-checks-and-tests` DEC-12 and the living spec forbid it
- Options: A yes, in `make validate`, advisory in CI · B no, only refactor
- Assumed: A
- → DEC-1

## Q2: Which checks block in the first EPIC?
- Asked because: the size of the first EPIC depends on it
- Options: A Ruff, the formatter and strict types · B also Semgrep, import contracts and coverage
- Assumed: A
- → DEC-2

## Q3: What does the ratchet hold?
- Asked because: the success measure depends on it
- Options: A a list of failing files per rule · B a stored count per file and rule. The coordinator's
  brief expected a count that can only fall; A is weaker, because a listed file can gain findings
- Assumed: A
- → DEC-3

## Q4: What stops somebody adding a file to the list?
- Asked because: the integrity guard, run whole, would have stopped 9 of the last 14 commits
- Options: A its settings-file part only · B the whole guard · C review
- Assumed: A
- → DEC-4

## Q5: Is all the Python reformatted once, or area by area?
- Asked because: 276 of 313 files change, shipped scripts included
- Options: A once, alone in its pull request · B with each area's refactoring
- Assumed: A
- → DEC-5

## Q6: Which EPICs follow, and in which order?
- Asked because: the seed is more than one appetite
- Options: A the four of DEC-6 · B also an EPIC for contracts, with icontract in the platform tool ·
  C only the first now
- Assumed: A
- → DEC-6

## Q7: Do the feature files stay documents?
- Asked because: the seed asks for BDD, and no test runs a feature file
- Options: A yes · B make the scenarios about code executable, as a further EPIC · C sort them first,
  in `own-code-repository-tools`
- Assumed: A
- → DEC-7

## Q8: What else must the first EPIC prove or keep true?
- Asked because: the test-scenario and invariant interviews
- Answer: none received. Proposed by the planner, for the PLAN:
  - Scenarios: a new finding in a clean file fails `make validate`; a file taken off the list must be
    clean; an entry added without a decision id fails; the reformatted code has the same syntax tree.
  - Invariant: every Python file is clean or listed. Holds: a listed file with a finding. Breaks: an
    unlisted file with a finding, and a green gate.
  - Invariant: a script copied into other repositories imports only what it imports today. Holds: a
    layout change. Breaks: a settings fix that adds an import from outside the standard library.

## Q9: What outside this work could go wrong, how likely and how bad?
- Asked because: the risk interview
- Answer: none received. The PLAN's session asks again before its Risks are written.
