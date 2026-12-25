# Hand-over: orca-optional-lead, after stage 3

## Done
Stage 3 (tasks 3.1 to 3.3), PR #1031 (merged by the merge command after this note): the page `lead-without-orca.adoc`, the Orca pages labelled optional, the README and the changelog. Full gates passed on the head (5919 passed). The review had 0 Critical; a cold read of the page failed and its gaps were fixed in one pass (D-8); the checker passed it with 0 Critical.
Merged PRs of this EPIC: #1013, #1024, #1028.
Left under the floor, for the follow-up issue: W4 (the third daily start of the cron form probably does no work, an existing defect); W5 (reword the Purpose of `openspec/specs/stage-automation/spec.md` at the archive); the page line "`<id> live: pr`" should read "`<id> live: delivering, pr`" (checker, Important).

## Decided since the PLAN
D-7, D-8 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
Close: every build box is ticked. Write `evidence/acceptance-report.md` and open the close PR `docs: orca-optional-lead acceptance report`; do not merge it before the owner's accept (the standing accept-all applies only when every criterion passes). The `@manual` cron scenario (tests/features/roadmap-lead.feature) will likely stop at the stage 1 merge on the page's starting list; say so in the report's demo section.

## Prompt
On feature/orca-optional-lead: Start on sonnet. Act as the roadmap lead. Run the close of openspec/changes/orca-optional-lead from handover.md.
