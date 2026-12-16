# Hand-over: workflow-contract, after stage 1

## Done
Stage 1 (the schema defined once and navigator pinned to it, tasks 1.1 to 1.8), PR #573 (merged by
the merge command after this note), on `feature/workflow-contract`. Review: no Critical; the
under-the-floor findings are in issue #574. Checker: pass.
Merged PRs of this EPIC: none before this one.

## Decided since the PLAN
D-9 to D-14 (`evidence/delivery-decisions.md`; `design.md`, Delivery decisions points there).

## Open
- For the owner, decided by recommendation while away: DEC-2 to DEC-17 (OQ-4), the stage-3 opponent
  lists and DEC-16 ids (OQ-6), the advisory `due` dates (OQ-2), D-9 (name-only override) and D-10.
- The roadmap needs `devops-opponents` (DEC-16) before task 4.1 (RISK-6); the lead adds the row.
- Issue #574 holds the stage 1 findings under the floor, among them the schema accepting
  `{name, gates}` without `extends` (INV-1 gap).
- `skill-types` and `agent-contract` run in parallel and share `tools/repo_lint/registry.yaml`;
  the later one to merge rebases (and `roadmap.yaml`).
- Not started: two `workflow.test.ts` ATTACK exclude tests are `todo` from before this EPIC.

## Next
Stage 2, task 2.1 (the five advisory phase contract checks in `tools/repo_lint/checks/workflow_contract.py`).
Read first: `tasks.md` section 2, `design.md` D-5, INV-2, INV-3, `proposal.md#key-decisions` DEC-13.

## Prompt
Start on sonnet (lead). Act as the team lead: deliver stage 2 of openspec/changes/workflow-contract
from handover.md, on feature/workflow-contract in the Orca worktree workflow-contract (bring it up to
date with origin/develop first); one fresh session per stage.
