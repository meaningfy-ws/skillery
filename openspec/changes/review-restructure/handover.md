# Hand-over: review-restructure, after stage 1

## Done
Stage 1, PR #497 (merged by the merge command after this note).

## Decided since the PLAN
DD-1, DD-2, DD-3, DD-4 (design.md, Delivery decisions).

## Open
- Task 2.10 (folded in by #493) is re-checked at stage 2's start against the task-size caps and
  the decisions; a break re-runs clarity-gate on the changed part only.
- The GitNexus index lags while the MCP server holds the graph lock; `detect_changes` then
  over-reports. Confirm callers with `git grep`.
- `lead-economy` landed first (#498) and stage 1 merged develop in; `design.md` sits 3 bytes under
  its budget, so stage 2's decisions need terse wording or the exempt list.

## Next
Stage 2, task 2.1. Read first: tasks.md §2, design.md D-2 to D-4 and D-7 to D-9,
plan-tables.md T-1 and T-4, inputs/ (the folded scenario sign-off seed and handover,
from-flow-delivery.md).

## Prompt
Start on sonnet (guardrails §5). Act as the team lead. Deliver stage 2 of openspec/changes/review-restructure from handover.md.
