# Hand-over: retire-scenario-sign-off, before shaping

## Done
Seed recorded in [`retire-scenario-sign-off-seed.md`](retire-scenario-sign-off-seed.md), with the owner's words, the case and every place
the sign-off lives today. Rule R-0033 (vault) already stops planners asking for it.

## Open
- Shaping questions, asked in the shaping session.

## Next
Shape the EPIC and derive its PLAN (`epic-planning`). Starts after `flow-delivery` is archived.

## Prompt
Act as the epic planner. Shape openspec/changes/retire-scenario-sign-off from inputs/seed.md, then
derive the clarity-gated PLAN. Read epic-planning, bdd-gherkin, test-strategy and epic-delivery
(verification-validation.md). Ask me your shaping questions in at most two rounds, each with your
recommendation. Once the PLAN is gated, commit, open the PR and merge it on green make validate and
make validate-spine without asking.
