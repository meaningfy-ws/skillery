# Hand-over: low-code-realisation, after stage 5

## Done
Stage 5, tasks 4.3 and 5.1 to 5.3 (ownership and trigger probes, the first-use page, the changelog and README rows, the moved scenarios), with 4.4 and 4.5 ticked in tasks.md: the stage PR, merged by the merge command after this note. Review (correctness, design, one cold read): one Critical (the stale roadmap page) and two Major fixed as Critical (the first-use page: live and test variable names and addresses, load and target explained); Minor findings under the floor, issue 973. Checker: unmet=0. Full gate PASS on head 61851e14 (make validate, validate-spine).
Merged PRs of this EPIC: #958 (plan), #975 (stage 1), #982 (stages 2 and 3), and this stage's.

## Decided since the PLAN
See the last two Delivery decisions of evidence/decisions-log.md: the stage 5 check, and the owner's decision that task 5.4, the trial and its measure, runs after the release and deploy as an after-the-fact owner check under Open todos in tasks.md. The success measure (low-code faster than engineered on time and operations) is not yet measured; the engineered baseline is ready for the comparison.

## Open
none

## Next
Close: write evidence/acceptance-report.md and open the close PR `docs: low-code-realisation acceptance report`. The owner accepted in chat on 2026-12-24 ("okay i accept the prototype first , low code and not yet for a new release, lets wait for head to tail epic first, then release"); quote it verbatim with its date in the report, and state plainly that the success measure is not yet measured. No release: it waits for the head-to-tail-flow EPIC and the owner's yes.

## Prompt
On feature/low-code-realisation: start on sonnet. Act as the roadmap lead; follow skills/epic-delivery/references/roadmap-lead.md for openspec/changes/low-code-realisation from handover.md.
