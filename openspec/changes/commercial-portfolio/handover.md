# Hand-over: commercial-portfolio, after stage 4

## Done

- Stage 4, PR #889 (merged by the merge command after this note): task 4.5 and four fix rounds.
  Tasks 4.1, 4.2 and 4.4 stay open (D-21); the owner rejected the stage 4 result (D-20).
- Merged PRs of this EPIC: #593, #605, #780, #861, #889.
- Tasks 1.1 to 3.12 are ticked.

## Decided since the PLAN

D-15 to D-21 (`evidence/decisions-log.md`, *Delivery decisions*).

## Open

none

## Next

Stage 5, task 5.1: record the failure cases and find why the written rules did not hold
(`tasks.md`). Then 5.2 to 5.5, one pull request into develop. 5.1 is not started.

Held on the owner: OT-1 to OT-11 of `tasks.md` before the archive (RISK-10).

The round 4 packages and catalogue in `/tmp/cp-r4-vault` are gone; 5.1 rebuilds them.

## Prompt

On `feature/commercial-portfolio`: act as the team lead and deliver stage 5 of
`openspec/changes/commercial-portfolio` from task 5.1. Read `tasks.md`, this note,
`evidence/acceptance.md` and D-20 first; first run
`git fetch origin && git merge --ff-only origin/develop`. Nothing is archived. Run `make lint` and
`make bundles` while editing and `make validate` before every push. Commits: `type: summary`, Why,
What, Trace, no AI attribution.
