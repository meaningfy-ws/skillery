# Hand-over: workflow-contract, after stage 1 and the group C re-shape (2026-12-16)

## Done
- Stage 1 (the schema defined once and navigator pinned to it, tasks 1.1 to 1.8), PR 573, merged.
  Review: no Critical; the floor is issue 574. Checker: pass.
- 2026-12-16, logged re-shape (owner decision: merge group C into one main EPIC): this EPIC is the
  main one (`proposal.md#key-decisions` DEC-18 to DEC-22); `dependency-lint` deferred with its
  folder kept (its DEC-15). Moved in: the `loads` reach rule (task 2.6) and the rendering of
  `requires` into `plugin.json` (tasks 2.8 and 2.9, re-audit 3.4). PLAN re-derived (stage 1 untouched),
  attacked and re-gated (`evidence/clarity-gate.md`). Record: `inputs/qa.md`, round 5.

## Decided since the PLAN
Delivery D-9 to D-14 (`evidence/delivery-decisions.md`); the re-shape DEC-18 to DEC-22 and design
D-15 to D-17. Design ids D-9, D-10 and delivery ids D-9 to D-14 collide: cite delivery ones with
the file name.

## Open
- For the owner, decided by recommendation: DEC-2 to DEC-17 (OQ-4), DEC-18 to DEC-22 (OQ-7), the
  stage-3 opponent lists (OQ-6), the advisory `due` dates (OQ-2), delivery D-9 and D-10.
- Before the next release: the owner approves the install change and runs the @manual desktop
  check (OQ-8; RISK-7, RISK-8).
- Issue 574 items 2 to 7 stay open; item 1 is task 2.7.
- The lead's shared-file edits for the re-shape (roadmap groups and summaries) are listed in the
  re-shape report, not here.
- Not started: two `workflow.test.ts` ATTACK exclude tests are `todo` from before this EPIC.

## Next
Stage 2, tasks 2.1 to 2.9 (five advisory checks, the reach rule, the override rule, the rendered
dependencies and their manual check). Read first: `tasks.md` section 2, `design.md` D-5, D-15,
D-17, INV-2, INV-3, INV-6, RISK-9, `proposal.md#key-decisions` DEC-13, DEC-19. Task 2.9 runs
`claude plugin validate` on the 9 bundles and a throw-away install; a failure stops the stage
before its merge, for the owner.

## Prompt
Start on sonnet (lead). Act as the team lead: deliver stage 2 of openspec/changes/workflow-contract
from handover.md, on feature/workflow-contract in the Orca worktree workflow-contract (bring it up to
date with origin/develop first); one fresh session per stage.
