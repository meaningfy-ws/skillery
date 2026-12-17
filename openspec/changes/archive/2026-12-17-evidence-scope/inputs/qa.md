# Q&A record: evidence-scope

**Secondary input, never groomed.**

## Round 1, 2026-12-12

- **Q-1. Where do the lessons go?** Options: a direct PR; a stage of `delivery-economy`; a new EPIC.
  Recommended: a new small EPIC, `evidence-scope`.
  **Answer (owner):** not a direct PR ("no i want to add these lessons learned into an epic"); then,
  on the new EPIC: "yes i trust your recommendations, go ahead". → DEC-1

The recommendation the owner accepted also named the scope (seven skills), the no-gos (proofs, release
contracts, hooks, review lenses), the held-out rule staying in `evaluate-catalogue`, the reuse of the
draft, and model runs only with approval. → DEC-2, DEC-3, DEC-5, DEC-6

## Set by the shaper under that trust, for the owner to check

- Appetite MEDIUM, not small: it adds one capability and touches six neighbours (DEC-1).
- The text merges only after the three cases are run before and after (DEC-4).
- No waiting between this EPIC and its siblings (DEC-7).
- The risks and the six proof points.

The owner had these put to them and answered on 2026-12-12: "yes, go ahead and derive the plan".

## Round 2, 2026-12-12: changed while deriving the PLAN

**Answer (owner):** "Accept all": the two changes below and the scenarios in `specs/`. → DEC-4, proof 3

- **Five cases, not three** (DEC-4, design D-4): with three, proof points 5 and 6 had no case.
- **Proof point 3 narrowed** (design D-3). It said "the commit is not the head of the diff range". That
  fails every stage with two tasks, because a builder's gate runs on its own task's commit. It now
  asks whether a file the item covers changed after that commit.

## Round 3, 2026-12-12: the paper read completely

Asked whether all lessons were saved, the shaper said no and named what was missing. **Answer
(owner):** "yes, do that and read the skimmed part properly too, and then update the existent epics".

- Added: the second reading in `seed.md`; design D-8 (five lines, and one for `formal-reasoning`); one
  requirement in `specs/epic-delivery`, one scenario in `specs/test-strategy`. No case changed, so
  D-8's lines are "not measured" (D-7).
- The owner has not yet read the new requirement and scenario.
- Passed to siblings: `delivery-economy` Q26, `agent-runtime` *Open*, `workflow-engine` Q-13.

## Open

- **Q-2. The spend for the five cases (DEC-4).** The PLAN sets 32 runs (design D-6). The unit cost
  comes from 2 calibration runs, which need their own approval first.

## Closed

- **Q-3. The invariants.** INV-1 and INV-2 in `design.md`. **Answer (owner), 2026-12-12:** "Confirm
  both".
