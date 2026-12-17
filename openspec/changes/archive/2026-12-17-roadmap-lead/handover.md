# Hand-over: roadmap-lead, after stage 7

## Done
Stage 7, the last build stage, PR #653 (merged by the merge command after this note): the automation
renderer (7.1), the rewritten bot page with the repo setup command (7.2), the six `@manual` scenarios
(7.3), P-0012 settled through the rulebook (7.4), the changelog line and the demo record table (7.5).
Epic-end review (correctness and design): one Critical finding fixed, the rest under the floor; the
checker passed. Gates `make validate-quiet` PASS and `make validate-spine` 0 failed on `daddf77`.
Merged PRs of this EPIC: #627, #631, #634, #636, #637, #638, #649, #653 (the epic-end set lists the
files they share).

## Decided since the PLAN
Decisions 31 and 32 of `evidence/decisions-log.md` (Delivery decisions): task 7.5 splits at what a
session can do, and the epic-end review's findings with those under the floor.

## Open
none

## Next
Accept, docs, archive: the EPIC close. Read first: the close section of design.md, stage-loop.md
(After the last build stage), evidence/acceptance-report.md (every scenario still "not run"; the owner
installs `docs/environment/orca-bot.md` from the release and runs
`tests/features/roadmap-lead.feature`), and the under-the-floor lines of decision 32. The lead writes
the acceptance report and opens the close PR, and never accepts.

## Prompt
On feature/roadmap-lead: Start on opus (guardrails §5). Act as the team lead. Close the EPIC
openspec/changes/roadmap-lead from handover.md: load epic-delivery and follow its close (accept, docs,
archive).
