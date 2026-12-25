# Q&A record: own-code-gate

need: no, and a living spec forbids it (`openspec/specs/quality-checks/spec.md`, "skillery SHALL NOT run the checks on its own code") · needed by the owner and every builder at `make validate` · extends `skills/project-setup/references/modernizing-existing-projects.md` (*Adopting the shared checks*), `ruff.toml.tmpl`, `mypy-ratchet.ini` and `check_test_integrity.py` · smallest: the scaffold's Ruff, formatter and mypy settings run on `tools/`, `skills/` and `tests/`, with a list of files still to clean; left out: any refactoring, contracts, feature files, architecture records

fit: 4 · development shape · consulted: the drivers, ADR-0012, ADR-0021, ADR-0022

## Round 1 (sent 2026-12-25, waiting for the owner)

## Q: May skillery's own Python be held to the checks its scaffold gives other projects?
- Asked because: `harden-checks-and-tests` DEC-12 and the living spec forbid it
- Answer:

## Q: Which checks block in the first EPIC?
- Asked because: the size of the first EPIC depends on it
- Answer:

## Q: What does the ratchet hold: a list of files, or a count of findings per file?
- Asked because: the success measure depends on it
- Answer:

## Q: What stops somebody adding a file to the list?
- Asked because: the integrity guard, run whole, would have stopped 9 of the last 14 commits
- Answer:

## Q: Is all the Python reformatted once, or area by area?
- Asked because: 276 of 313 files change, shipped scripts included
- Answer:

## Q: Which EPICs follow, and in which order?
- Asked because: the seed is more than one appetite
- Answer:

## Q: Do the feature files stay documents?
- Asked because: the seed asks for BDD, and no test runs a feature file
- Answer:

## Q: Which other behaviour must the first EPIC prove, and which other fact must stay true?
- Asked because: the test-scenario and invariant interviews
- Answer:

## Q: What outside this work could go wrong, how likely and how bad?
- Asked because: the risk interview
- Answer:
