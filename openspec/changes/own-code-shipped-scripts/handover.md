# Hand-over: own-code-shipped-scripts, after stage 10

## Done
Stage 10 (tasks 10.1 to 10.3), PR #1136 (merged by the roadmap lead's merge command after this note).
Merged PRs of this EPIC: #1118 (stage 1), #1121 (stage 2), #1124 (stage 3), #1125 (stage 4), #1129 (stage 5), #1130 (stage 6), #1131 (stage 7), #1132 (stage 8), #1133 (stage 9), #1136 (stage 10). Gate: make validate and make validate-spine PASS on 81b5fe4, run once, after the review, the tester and the check (D-46). The key of `worktree_claim.py` keeps `PLR0913` and `TID251`; 22 keys are left under `skills/`. The review and the tester found no Critical finding; the check found every task item met and one item of the PR body unmet, settled as D-47; eleven findings and four oddities went to issue #1119, all the same at the base, among them four ways a hostile claim file, lock or pid variable ends the claim script with a traceback (each fails closed). The comparison of D-9 was taken while the roadmap lead's claim on the worktree was live, so both scripts answered `own-code-shipped-scripts live: claim, delivering` and the precheck did not reach the choice of an item (D-45 (4)); stages 12 and 13 will meet the same while a lead holds the claim. For the next stages: a `fermut` run takes `--timeout 600`, and `--no-schemata` where it takes one small test file, since its schemata mode can wait for ever with no child process and ignores `--max-time` (D-45 (1)); a mutation run of several test files can pass the harness limit of 50 minutes; the ticks of `tasks.md` make the roadmap page stale and two tests red until `make roadmap`, so the lead runs it before the head's test run; the full gates can run once, last, when the review, the tester and the check read the task gates and the head's suite in their place and every log line is written before them (D-46); the builder of 10.1 ran past the task target of ten minutes.

## Decided since the PLAN
D-43, D-44, D-45, D-46, D-47 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
Stage 11, task 11.1 (the hand-over check, alone; the stage is tasks 11.1 and 11.2, one file, `epic-delivery/scripts/check-handover.py`, key `N818`, `PLR2004`). Read first: tasks.md preamble and §11; in design.md the decisions headed "A changed line with no test gets one first" (the five unattended scripts get the mutation run in every case), "What cleaning a file means" (`N818`: the class renamed with the old name as alias, raise sites left, D-32; it stays where the name can be printed), "The comparison report", INV-1 to INV-3, RISK-1 and RISK-3 (commit f23c9388 of other work changed `check-handover.py` and `tests/test_check_handover_pr.py` on `develop` during stage 10: the stage's base holds it once the branch is synced); evidence/baseline.md for the script's key and its test files (name the ones that really use it); evidence/compare-10.md for the form of a stage that starts with a selected mutation run; D-11, D-33, D-40 (3), D-43 and D-45 (1) for the form of a mutation run. Stage 11 has no comparison of D-9 (it runs at the end of stages 10, 12 and 13).

## Prompt
On feature/own-code-shipped-scripts: Start on the Fable model, claude-fable-5-2 (the owner's rule for the own-code EPICs). Act as the team lead. Deliver stage 11 of openspec/changes/own-code-shipped-scripts from handover.md.
