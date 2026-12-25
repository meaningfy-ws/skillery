# Q&A record: own-code-scenario-count

Secondary input, kept as evidence; `proposal.md` is the primary truth.

need: implemented no: no file holds a count of the feature scenarios by kind, and no test executes a feature file (no BDD runner in `pyproject.toml`, no step definition); 111 comment lines in 16 feature files (`# Proved by:`, `# Proven by:`) already name the pytest test behind a scenario · needed by the owner, for the BDD decision that `own-code-gate` DEC-7 defers · extends the feature files' own `@manual` tag and `Proved by` comments, read as they are; new, because no count exists: one table in this change's evidence · smallest: one list of the scenarios with a class each, one table tallied from it, one question to the owner; left out: tags, moved files, a counting script, step definitions, a runner

fit: 4 · general shape (no code, no model, no decision record changes) · consulted: `own-code-gate` DEC-7; `own-code-repository-tools` DEC-6, `own-code-repository-tools` DEC-7 (both at commit `076e2187`)

Seeds: `seeds/owner-seed.md`, `seeds/split-decision.md`. Read on 2026-12-25: the review
`/var/tmp/own-code-epics-review.md` (sections 3, 5, 6, 7); the old proposal, design, tasks, inputs
and evidence of `own-code-repository-tools` at `076e2187`; `own-code-gate` at `331559c8` (proposal);
`openspec/roadmap.yaml`; rules P-0019 and P-0020; the 61 feature files under `tests/` (counted, not
sorted).

Measured on 2026-12-25 at `c0b43434`:

| Fact | Value |
|---|---|
| Feature files under `tests/` | 61: `tests/features/` 36, `tests/features/agents/` 18, `tests/manual/` 7 |
| Scenarios (`Scenario:` 475, `Scenario Outline:` 132) | 607: 382, 166 and 59 in the three folders |
| `@manual` tags | 85; on the `Feature:` line in all 7 files of `tests/manual/` and in files of `tests/features/` |
| Comment lines `# Proved by` or `# Proven by` | 111 in 16 files |
| A scenario keyword inside a doc string | none |
| BDD runner or step definition | none |

## Answers taken from `own-code-repository-tools` (round 1, answered 2026-12-25)

The owner, relayed by the coordinator, verbatim: "Accept all as recommended (Recommended)". The
questions in full are in that change's `inputs/round1.md` at `076e2187`. They are not asked again.

## Q4: What does sorting the feature files produce?
- Asked because: `own-code-gate` DEC-7 asks for the sort and does not say what it leaves behind
- Options: A a table in the evidence, no feature file edited · B a tag per feature or scenario and a lint check · C files moved into folders
- Answer: A
- → DEC-1

## Q5: Where is the BDD decision taken?
- Asked because: the size of the EPIC would otherwise depend on a count nobody has
- Options: A at the end, put to the owner with the count; executable scenarios are a new EPIC · B in the middle, and the code scenarios become executable here
- Answer: A
- → DEC-2

## Q6: What must the EPIC prove? (item 6 of the old list)
- Asked because: the test-scenario interview
- Answer: as proposed: the sorting table adds up to the number of scenarios in the feature files
- → INV-1 of `design.md`

## Q7: Which facts must stay true?
- Asked because: the invariants interview. The old answer held no row about the table; the two rows
  of `design.md` restate facts the owner accepted: Q6 item 6 (the table adds up) and the "So" of
  `own-code-repository-tools` DEC-6 (no feature file is edited or moved).
- Answer: as accepted in Q4 and Q6
- → INV-1, INV-2

## The split (owner, 2026-12-25)
- Asked because: the review found three outcomes that share no file in one EPIC
- Answer: split, all three outcomes kept (`seeds/split-decision.md`)
- → this EPIC; `Starts after: none`

## Risks

The old risks RISK-1 to RISK-5 concern `tools/` and the tests; none is about the count. The risks of
this outcome are derived in `design.md` (RISK-1 to RISK-3) and go to the owner in
`closing-round.md`.

## Not asked in a round, written to the closing round

Nothing blocks the shape. Two points the old material leaves open for this outcome are the kind
(the old EPIC was `development`; this one writes no code) and a fourth figure of the table (the
scenarios a comment already ties to a test). Both are in `closing-round.md` with options.
