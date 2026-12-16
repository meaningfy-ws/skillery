# Hand-over: lean-shaping-planning, stage 4 waiting on two held changes

## Done
Stage 4, task 4.1, one PR per migrated id: `stage-sessions` (#617, its archive leftover closed),
`roadmap-status-label` (#618; delivered in 8179cb04, acceptance and archive open),
`context-economy` (#619), `orca-binding` (#620), `workflow-contract` (#621), `evidence-scope`
(#622), `evaluate-catalogue` (#623), `dependency-lint` (#624), `scenario-runner` (#625),
`commercial-portfolio` (#626). Merged PRs of this EPIC: #611, #612, #614, #615, #617 to #626.

## Decided since the PLAN
D-20 to D-24 (`evidence/decisions-log.md`, Delivery decisions): `branch-discipline` and
`roadmap-dates` are held and skipped; a migration's check is DEC-12's; the migration scope; the
`stage-sessions` leftover; `commercial-portfolio` migrated active, not parked (its DEC-15 conflict
is in its own log for the owner).

## Open
- Blocker: `branch-discipline` and `roadmap-dates` are still held (worktrees on
  `feature/branch-discipline` and `feature/roadmap-dates`), so `.lean-migration-pending` is not
  empty; 4.2 and 4.3 wait (error matrix). Issue #613 item 5 closes at 4.2.

## Next
When both are released: task 4.1 for each (D-9), then 4.2 and 4.3 together in one PR with the
epic-end review set (correctness, design; D-21). Then the EPIC close: accept, docs, archive.
Read first: `tasks.md` §4, `design.md` D-9, D-10, `plan-shapes.md`. Regenerate the roadmap pages
with the hand-over note (`make roadmap`), or the merge check refuses.

## Prompt
On `feature/lean-shaping-planning` (up to date with `develop`), start on opus (guardrails §5). Act as the team lead. Continue stage 4 of openspec/changes/lean-shaping-planning from handover.md once `branch-discipline` and `roadmap-dates` are released.
