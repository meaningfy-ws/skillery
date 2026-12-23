# Hand-over: commercial-portfolio, revised 2026-12-22

## Done

- Tasks 1.1 to 3.12 are ticked: stages 1 and 2, 3.1 and 3.2 in PR 593, 3.3 and 3.4 in PR 605, 3.5 in
  PR 780, 3.6 to 3.12 in PR 861.
- Stage 4, task 4.5: the place of a package comes from the installation's offer catalogue (D-12);
  the set-up pages say no package ships; failure case in `evidence/failure-case-install-config.md`.
- Stage 4, three fix rounds on `proposal-writing` and its templates (D-15), the third approved by the
  owner; the ten runs of round 3 are made and not counted (`evidence/acceptance.md`, round 3).

## Decided since the PLAN

- D-15: the citing rule is carried into `proposal-writing` and its two templates.
- D-16: the lead's deviations in stage 4, kept and listed; only the headless runs count.
- The owner, 2026-12-22: coordination of the remaining implementation passes from the owner's
  session to the roadmap lead (`skillery-lead`); the owner's words are in `evidence/decisions-log.md`.

## Open

- Stage 4 stops on the owner after fix round 4 (commit c7249651; counted by the fix builder, no second reader). Task 4.1: five of six pass, terms missing has one uncited fact. Task 4.2: decision deliverable on A passes; on B it again produced a deliverable without reading its package. Decide: a fifth fix round, a second-reader count of round 4 and the acceptance report with 4.1 and 4.2 as they stand, or a change of what counts. Answer with `answer commercial-portfolio: <text>`.

## Next

The roadmap lead coordinates from here. Stage 4, one pull request into develop:

1. Finish task 4.1: a second reader (not the builder) counts the round 3 outputs as
   `evidence/acceptance.md` defines (a), (b), (c), and fills its round 3 table. The outputs, the
   placeholder packages, the prompts and the run script are on this machine in
   `~/.config/orca/chat-scratch/c7d71d2110e926d8f59f88e6fc53bc23/cp-stage4/` (`headless5/`,
   `vault/`, `loose/`, `prompts/`, `run2.sh`); nothing of them is committed. The third proposal B
   run gave no draft: re-run it once. A run with an uncited fact leaves the task open; no fourth fix
   round without the owner.
2. Then task 4.2 (judge the two decision deliverable runs of round 3), task 4.3 (no field change
   proposed so far) and task 4.4: the acceptance report to the owner, whose verdict is his.
3. The stage's review set and check, the full gates, the pull request, as the stage loop says.
4. Held on the owner: OT-1 to OT-11 of `tasks.md` before the archive (RISK-10).

## Prompt

Continue the `commercial-portfolio` EPIC (`openspec/changes/commercial-portfolio`) at stage 4, task
4.1, on `feature/commercial-portfolio`. Read `tasks.md`, this note and `evidence/acceptance.md`
first. Runs are headless, with the branch's bundles, as `evidence/acceptance.md` says. Run
`make lint` and `make bundles` while editing and `make validate` before every push. Commits:
`type: summary`, Why, What, Trace, no AI attribution.
