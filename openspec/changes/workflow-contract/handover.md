# Hand-over: workflow-contract, after stage 3 (2026-12-16)

## Done
- Stage 1 (the schema, navigator pinned to it, tasks 1.1 to 1.8), PR 573, merged.
- Stage 2 (the five advisory checks, reach rule, override rule, rendered dependencies, tasks 2.1 to
  2.9), PR 640, merged.
- Stage 3 (the 9 default workflow files migrate, tasks 3.1 to 3.9), the PR merged by the merge command
  after this note. The five checks report 0 findings on all 9 files; `make mods` and `make lint` are
  green. Review: no Critical, no Warning; the floor is 3 Info (delivery D-20). Checker: pass.
  `epic-delivery.workflow.json` changed only in the phase fields and the two `same_as` entries.
- Merged develop (24 commits) into the branch before the PR; no conflict.
- Not blocking, kept in `tasks.md` Open todos and the log: OQ-1, OQ-2, OQ-4, OQ-6 (the owner reads
  the opponent lists in the PR body), OQ-7, OQ-8, issues 574 and 641, the two `todo` ATTACK tests.

## Decided since the PLAN
Delivery D-19 and D-20 (`evidence/decisions-log.md`, Delivery decisions). Earlier: delivery D-9 to
D-18, DEC-18 to DEC-23.

## Open
none

## Next
Stage 4, tasks 4.1 to 4.3 (the five stage-2 rows become blocking; docs; CHANGELOG), then the close:
accept, docs current, archive. Read first: `tasks.md` section 4, `design.md` D-5 and D-8, INV-2,
INV-3. Run `make lint` with `TMPDIR` on `/home` if the root disk is still out of inodes.

## Prompt
On feature/workflow-contract in the Orca worktree workflow-contract: Start on sonnet (lead). Act as
the team lead: deliver stage 4 of openspec/changes/workflow-contract from handover.md (bring the
branch up to date with origin/develop first); take the worktree claim first; one fresh session per stage.
