# Hand-over: contracts-in-code, after stage 3

## Done
Stages 1 to 3 (tasks 1.2 to 3.5), PR #783, PR #785 and PR #787 (merged by the merge command after this note).
Merged PRs of this EPIC: #726 (plan), #783, #785, #787.

## Decided since the PLAN
Four delivery decisions (evidence/decisions-log.md, Delivery decisions): the review floor of stages 1 to 3 and the option (a) reading of the brief line.

## Open
Stage 4 is paid runs (D-7). Tasks 4.1 and 4.4 each say show the owner before starting, and `inputs/approvals.md` has no owner row for the trigger set or the lens scenario. Owner: approve the trigger run (`tests/evals/triggers/design-by-contract.json`, 10 + 10 queries, ablation with-without) with `answer contracts-in-code: approved 4.1`; 4.4 then waits for its own row. Recommendation: approve.

## Next
Stage 4, task 4.1, the paid runs (tasks 4.1 to 4.4). Read first: tasks.md §4, design.md (Paid runs) and `inputs/approvals.md`. Show the owner the trigger set before 4.1 starts and the lens scenario before 4.4 starts; each needs an owner row in `inputs/approvals.md`. Issue #784 holds the findings of stages 1 to 3 under the floor; the *Kind* column collision with the six write-path kinds is worth a rename if the stage has room.

## Prompt
On feature/contracts-in-code: Start on sonnet (guardrails §5). Act as the roadmap lead. Deliver stage 4 of openspec/changes/contracts-in-code from handover.md.
