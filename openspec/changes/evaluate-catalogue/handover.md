# Hand-over: evaluate-catalogue, after stage 1

## Done
Stage 1 (tasks 1.1 to 1.4): calibration ($0.010 of $5.00) and the route proof on `test-strategy`
($0.348 of $1.00), both as dated rows in `inputs/approvals.md`. The route works end to end. "Before"
fired 4 of 10 should-trigger queries and no near-miss; a 289-character candidate, tested and not
applied, fired 7 of 10 (tuning 2/5 to 5/5, held-out 2/5 to 2/5). Evidence:
`inputs/evidence/test-strategy.md`. Q-1 answered: batch A stays, as DD-4 redefines it.

## Decided since the PLAN
DD-8 (calibration reading) and DD-9 (candidate held). Both in `evidence/decisions-log.md`, Delivery decisions.

## Open
- `test-strategy` is held by `review-restructure` (DD-5): its description is unchanged; the candidate
  waits, and "before" is rerun on the description then current.
- A grader's `max: 0` is still unconfirmed: no near-miss fired in 60 runs.
- Stage 2 needs the owner's approval (task 2.1): 96 runs by D-5, measured at about $0.0045 per outcome
  run and $0.0029 per trigger query (60 runs), so roughly $0.5 to $1 with graders; present it as one question.
- Issue #445 is still open on GitHub; the owner may close it with a pointer to `agent-runtime`.

## Next
Stage 2, tasks 2.1 to 2.5: present the estimate and wait. Read first: tasks.md §2, design.md D-2, D-5,
D-8, DD-5, DD-8, DD-9.

## Prompt
Act as the team lead. Stage 1 of openspec/changes/evaluate-catalogue is merged; start stage 2 from
handover.md: present the stage 2 estimate to the owner and wait for the amount.
