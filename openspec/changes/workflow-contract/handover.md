# Hand-over: workflow-contract, after stage 2 (2026-12-16)

## Done
- Stage 1 (the schema defined once and navigator pinned to it, tasks 1.1 to 1.8), PR 573, merged.
- Stage 2 (the five advisory checks, the reach rule, the override rule, the rendered dependencies,
  tasks 2.1 to 2.9), PR 640 (merged by the merge command after this note). Review: no Critical; the
  floor is issue 641. Checker: pass. Task 2.9 (`claude plugin validate` on the 9 bundles, a
  throw-away install of `meaningfy-sales`): passed, RISK-9 not triggered; the report is in the PR body.
- Rebased on origin/develop before the PR (roadmap-lead had merged); only the generated roadmap
  pages conflicted and were regenerated.

## Decided since the PLAN
Delivery decisions of stage 2 are cited as "delivery D-15 to D-18" (`evidence/decisions-log.md`,
Delivery decisions); they collide in number with design D-15 to D-17. Earlier: delivery D-9 to D-14,
DEC-18 to DEC-23.

## Open
- For the owner, decided by recommendation: DEC-2 to DEC-17 (OQ-4), DEC-18 to DEC-22 (OQ-7), the
  stage-3 opponent lists (OQ-6), the advisory `due` dates, now 2026-12-30 (OQ-2).
- Before the next release: the owner approves the install change and runs the @manual desktop
  check (OQ-8; RISK-7, RISK-8). The install of `meaningfy-sales` already pulls core and consulting.
- Issue 574 items 2 to 7 and issue 641 stay open (floor lines).
- Not started: two `workflow.test.ts` ATTACK exclude tests are `todo` from before this EPIC.

## Next
Stage 3, tasks 3.1 to 3.9 (the 9 default workflow files migrate). Read first: `tasks.md` section 3,
`design.md` D-6 and D-5, INV-2, INV-3, RISK-3. Done per file when the five checks report no note for
it; the stage report lists each phase's opponent and its source. `skills/epic-delivery/` is shared
with roadmap-lead: keep edits to `epic-delivery.workflow.json` (3.2) minimal and resync with
origin/develop before the PR.

## Prompt
On feature/workflow-contract in the Orca worktree workflow-contract: Start on sonnet (lead). Act as
the team lead: deliver stage 3 of openspec/changes/workflow-contract from handover.md (bring the
branch up to date with origin/develop first); take the worktree claim first; one fresh session per stage.
