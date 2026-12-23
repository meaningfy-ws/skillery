# Hand-over: product-discovery, after the automatic acceptance demo

## Done
The acceptance report and the demo record, `evidence/acceptance.md`, in the close PR #891 (not merged).
Merged PRs of this EPIC: #877, #879, #887.
`develop` is merged into the branch (54afc749); `make validate`, `validate-spine`, `prototype-static` and
`prototype-e2e` passed on that commit, locally.

## Decided since the PLAN
D-13 to D-19 (evidence/decisions-log.md, Delivery decisions). Findings under the floor: issue #880.
The owner had the demo of task 4.1 run and assessed automatically (2026-12-23).

## Open
The owner's answer to PR #891, `accept product-discovery` or `reject product-discovery: <what is wrong>`: none is
recorded (2026-12-23). PR #891 is not merged before it. The demo does not pass: scenarios 5, 6 and 7 and the D-18
check fail (evidence/acceptance.md). Task 4.1 stays unticked. The `validate` workflow is disabled.

## Next
Close of task 4.1, on the owner's answer. On reject: a fix stage, then the demo again. On accept: the docs stage, then 4.2 on the archive branch, which also
reconciles D-19 with design.md D-2 and the scenario "Approval makes the rows planned".

## Prompt
On feature/product-discovery: Start on sonnet. Act as the team lead. Take the owner's answer to the close PR of
openspec/changes/product-discovery from handover.md and evidence/acceptance.md.
