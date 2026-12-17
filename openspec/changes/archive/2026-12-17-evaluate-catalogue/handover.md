# Hand-over: evaluate-catalogue, deferred 2026-12-16 after stage 1

## Done
Deferred by owner decision on 2026-12-16 (merged into `scenario-runner`, which absorbs none of the
remaining tasks); resumes after it is archived. Stage 1 (tasks 1.1 to 1.4): calibration ($0.010 of
$5.00) and the route proof on `test-strategy` ($0.348 of $1.00), both as dated rows in
`inputs/approvals.md`. "Before" fired 4 of 10 should-trigger queries and no near-miss; a 289-character
candidate, tested and not applied, fired 7 of 10. Evidence: `inputs/evidence/test-strategy.md`.

## Decided since the PLAN
DD-8 (calibration reading) and DD-9 (candidate held). Both in `evidence/decisions-log.md`, Delivery decisions, with the deferral of 2026-12-16.

## Open
Nothing starts before `scenario-runner` is archived. Todos T-1 to T-6 under Open in `proposal.md`.

## Next
On resume: re-derive the PLAN from stage 2 (T-1 to T-4), re-gate, then present the stage 2 estimate
(about 96 runs, $0.5 to $1 with graders, from the 2026-12-14 unit costs) as one question.

## Prompt
Only after `scenario-runner` is archived: Act as the planner. Re-derive the PLAN of
openspec/changes/evaluate-catalogue from stage 2 (the gated PLAN is at 1ab93eaf), following the
resume line in evidence/decisions-log.md and the Open todos in proposal.md; re-gate it; then hand the stage 2 estimate to the owner.
