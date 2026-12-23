# Hand-over: commercial-portfolio, revised 2026-12-23

## Done

- Tasks 1.1 to 3.12 are ticked: stages 1 and 2, 3.1 and 3.2 in PR 593, 3.3 and 3.4 in PR 605, 3.5 in
  PR 780, 3.6 to 3.12 in PR 861.
- Stage 4, task 4.5: the place of a package comes from the installation's offer catalogue (D-12);
  the set-up pages say no package ships; failure case in `evidence/failure-case-install-config.md`.
- Stage 4, four fix rounds (D-15, D-17); round 4 counted by a second reader (D-18). Tasks 4.1 and 4.2
  stay open: B and terms missing fail 4.1, and `decision-package` does not decline on B. The summary for
  the owner is in `evidence/acceptance.md`, *Acceptance demo (4.4)*.

- The owner rejected the stage 4 result on 2026-12-23; stage 5, a fix stage, is planned (D-20).

## Decided since the PLAN

- D-15: the citing rule is carried into `proposal-writing` and its two templates.
- D-16: the lead's deviations in stage 4, kept and listed; only the headless runs count.
- D-17 and D-18, the owner, 2026-12-23: a fourth, last fix round; then a second-reader count and the
  acceptance report with the open results, no fifth round.
- The owner, 2026-12-22: coordination of the remaining implementation passes from the owner's
  session to the roadmap lead (`skillery-lead`); the owner's words are in `evidence/decisions-log.md`.

## Open

none

## Next

Stage 5, task 5.1: record the failure cases and find why the written rules did not hold
(`tasks.md`). Then 5.2 to 5.5, one pull request into develop.

Stage 4's pull request 889 is open and unmerged, and this plan's commit is on it. The lead settles
it before stage 5's pull request: recommended, merge it with 4.1, 4.2 and 4.4 open, since the branch
carries one pull request at a time.

Held on the owner: OT-1 to OT-11 of `tasks.md` before the archive (RISK-10).

The round 4 packages and catalogue in `/tmp/cp-r4-vault` are gone; 5.1 rebuilds them.

## Prompt

Continue the `commercial-portfolio` EPIC (`openspec/changes/commercial-portfolio`) on
`feature/commercial-portfolio`: stage 5 from task 5.1. Read `tasks.md`, this note,
`evidence/acceptance.md` and D-20 first. Nothing is archived. Run `make lint` and `make bundles` while
editing and `make validate` before every push. Commits: `type: summary`, Why, What, Trace, no AI
attribution.
