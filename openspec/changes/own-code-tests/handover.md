# Hand-over: own-code-tests, after the acceptance

## Done
Stage 3 merged (PR #1108), the last build stage. The close PR `docs: own-code-tests acceptance report`
holds `evidence/acceptance-report.md` (every criterion of sections 5 and 6 reads pass) and
`evidence/acceptance.md`, the acceptance under the owner's standing instruction of 2026-12-20
("accept all"). Gate: make validate PASS on the close head. Merged PRs: #1102, #1106, #1108, and the close PR #1110.

## Decided since the PLAN
D-1 to D-17 (evidence/decisions-log.md, Delivery decisions). Floor-rejected findings: issue #1103.

## Open
none

## Next
The docs stage and the archive: the EPIC changed no use case, architecture, installation or user-facing
behaviour, so write "no docs owed" in `evidence/docs-owed.md`, then archive `own-code-tests` per
`spec-stewardship` (the review-cost record first), merge the archive PR after the local gates, and run
the close-out (`scripts/closeout.py own-code-tests`). A colleague works on this repository in parallel
(owner, 2026-12-26): fetch and merge origin/develop before the gates and again before the merge command.

## Prompt
On feature/own-code-tests: Start on opus. Act as the roadmap lead: run the docs stage and the archive of openspec/changes/own-code-tests from handover.md.
