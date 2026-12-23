# Hand-over: commercial-portfolio, revised 2026-12-23

## Done

- Tasks 1.1 to 3.12 are ticked: stages 1 and 2, 3.1 and 3.2 in PR 593, 3.3 and 3.4 in PR 605, 3.5 in
  PR 780, 3.6 to 3.12 in PR 861.
- Stage 4, task 4.5: the place of a package comes from the installation's offer catalogue (D-12);
  the set-up pages say no package ships; failure case in `evidence/failure-case-install-config.md`.
- Stage 4, four fix rounds (D-15, D-17); round 4 counted by a second reader (D-18). Tasks 4.1 and 4.2
  stay open: B and terms missing fail 4.1, and `decision-package` does not decline on B. The summary for
  the owner is in `evidence/acceptance.md`, *Acceptance demo (4.4)*.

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

The roadmap lead coordinates from here. Stage 4, one pull request into develop:

1. The stage's review set and check, the full gates, the pull request, as the stage loop says.
2. Task 4.4: the owner's verdict on `evidence/acceptance.md`.
3. Held on the owner: OT-1 to OT-11 of `tasks.md` before the archive (RISK-10).

## Prompt

Continue the `commercial-portfolio` EPIC (`openspec/changes/commercial-portfolio`) on
`feature/commercial-portfolio`: the stage 4 review set and check, then the pull request into develop.
Read `tasks.md`, this note and `evidence/acceptance.md` first. No further fix round (D-18). Run
`make lint` and `make bundles` while editing and `make validate` before every push. Commits:
`type: summary`, Why, What, Trace, no AI attribution.
