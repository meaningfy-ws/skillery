# Hand-over: role-rules, after stage 2

## Done
Stage 1, PR #511 (merge 1d1f3bf0): spawn, bypass and kill role rules, spawn and bypass in `warn`.
Stage 2, PR #516 (merged by the merge command after this note): test control. Builders are denied
the heavy lanes and `env-sync`, `no-poll-loops` denies tail waits, and an opt-in test-queue profile
(`--test-queue`) adds the queue, testmon selection, `--dist loadgroup` and a lane check that keeps
quarantined tests out. Review: two grouped runs (34 findings, 3 accepted and fixed, D-30); one
checker, verdict pass; acceptance in `evidence/acceptance.md` §5–7.

## Decided since the PLAN
D-15 to D-30 in `plan-tables.md` T-4, with who decided and the undo. Merges use P-0009 (D-16).
Stage 2: D-27 lane guard, D-28 linkml pin 1.12.1 (the click conflict with rdf-persistence), D-29
the delivery-baseline todo moved into the feature file (review-restructure archived in #514
mid-stage, branch rebased onto develop 7f396450), D-30 the review's fixes.

## Open
Findings under the floor (T-4, stage 1 and stage 2 lists). Todos under 1.18 in `tasks.md`, and the
delivery-baseline todo in its feature file. `evidence/drafts.md` waits for the owner's yes, with
nothing posted: the switch-to-deny issue, the closing notes for #327, #441 and #446, and §5 (the
rdf-persistence issue that would drop the library from test-control's dependencies).

## Next
Close 3.1: archive by `spec-stewardship` (sync the deltas into `openspec/specs/`, move the change to
`openspec/changes/archive/`), fill `evidence/docs-owed.md`, gates, PR, merge.

## Prompt
Act as the team lead. Close openspec/changes/role-rules (task 3.1) from handover.md: archive it by
spec-stewardship, then merge.
