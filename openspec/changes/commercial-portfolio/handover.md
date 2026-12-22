# Hand-over: commercial-portfolio, revised 2026-12-22

## Done

- Tasks 1.1 to 3.12 are ticked: stages 1 and 2, 3.1 and 3.2 in PR 593, 3.3 and 3.4 in PR 605, 3.5 in
  PR 780, 3.6 to 3.12 in PR 861.
- Stage 4, task 4.5: the place of a package comes from the installation's offer catalogue (D-12);
  the set-up pages say no package ships; failure case in `evidence/failure-case-install-config.md`.
- Stage 4, runs of 4.1 and 4.2 on placeholder packages, three rounds, in `evidence/acceptance.md`;
  `proposal-writing` and its templates now carry the citing rule (D-15).

## Decided since the PLAN

- D-15: the citing rule is carried into `proposal-writing` and its two templates.
- D-16: the lead's deviations in stage 4, kept and listed; only the headless runs count.

## Open

Stage 4 stopped after the second fix round (stage loop). Task 4.1 is not met on every run: in round 2
the proposal on placeholder B left one fact uncited in one run of three, and the terms-missing run
one; every run adds one unmarked line that the fix itself put into the SoW template. The owner
decides:

1. A third fix round (recommended): remove that template line, add a source slot to the numbered
   reasons of the proposal template, re-run. Two small edits, causes known.
2. Accept the runs as they are and record the remaining items as known limits.
3. Change what "every commercial fact cited" must mean for acceptance.

Answer with `answer commercial-portfolio: <1, 2 or 3>`.

## Next

1. On the owner's answer: task 4.1 (the third round or the record), then task 4.2 (the decision
   deliverable runs were not repeated after D-15 and are not judged), task 4.3 (no field change
   proposed so far) and task 4.4 (the owner's verdict). Read first: `evidence/acceptance.md`,
   `tasks.md` §4, and `design.md` on the placeholder packages and D-12.
2. Held on the owner: OT-1 to OT-11 of `tasks.md` before the archive (RISK-10).

## Prompt

Continue the `commercial-portfolio` EPIC (`openspec/changes/commercial-portfolio`) at stage 4, task
4.1, on `feature/commercial-portfolio`, with the owner's answer to `## Open`. Read `tasks.md`, this
note and `evidence/acceptance.md` first. Runs are headless, with the branch's bundles, as
`evidence/acceptance.md` says. Run `make lint` and `make bundles` while editing and `make validate`
before every push. Commits: `type: summary`, Why, What, Trace, no AI attribution.
