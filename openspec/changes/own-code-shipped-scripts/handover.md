# Hand-over: own-code-shipped-scripts, after stage 9

## Done
Stage 9 (tasks 9.1 and 9.2), PR #1133 (merged by the merge command after this note).
Merged PRs of this EPIC: #1118 (stage 1), #1121 (stage 2), #1124 (stage 3), #1125 (stage 4), #1129 (stage 5), #1130 (stage 6), #1131 (stage 7), #1132 (stage 8), #1133 (stage 9). Gate: make validate and make validate-spine PASS on a892c46. The keys of `branch_state.py` and `census.py` are gone; `closeout.py` keeps `PLR0913`, `stage-feed.py` `BLE001` and `TID251`, `stop-gate.py` `BLE001`; 22 keys are left under `skills/`. The review and the tester found no Critical finding and the check passed with no unmet item; eleven lines and four oddities went to issue #1119, all the same at the base, among them three gaps of `stop-gate.py` that can leave a merge unchecked (a JSON-escaped script name, a later call with no readable number, a line over 1,000,000 characters). For the next stages: a mutation run can take only the mutants of the lines that change, by `--mutant '<file name>:<line>@'`, in seconds in place of the whole run (D-40 (3)); the form `<path>@<line>:*` matches nothing; a builder asked to stop after its tests may start its edits before the lead's "go", so the lead runs the new test files in a copy of the base (`git archive <base>`) to prove the order; the whole suite with `--basetemp` on a second filesystem (`/home`) fails one test of `tests/test_branch_census.py`, so the temporary folder stays on the root filesystem; workers write their scratch and reports under `.gates/stage-<n>/` of the worktree, and the lead copies each report to a folder of its own; both builders ran past the task targets of ten minutes and sixty tool calls.

## Decided since the PLAN
D-40, D-41, D-42 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
Stage 10, task 10.1 (the worktree claim, alone; the stage is tasks 10.1 to 10.3, one file, `meaningfy-git-workflow/scripts/worktree_claim.py`). Read first: tasks.md preamble and §10; in design.md the decisions headed "A changed line with no test gets one first" (the five unattended scripts get the mutation run in every case), "What cleaning a file means" (`TID251` stays; `B904` stays where the raised exception can leave the script uncaught; `PLR0913` stays where a test or another file calls the function), "The unattended scripts are compared with the installed release" (its first command, for task 10.3, on a base that is not red), "The comparison report" (its Help text row for `take`, `release` and `show`), INV-1 to INV-3, RISK-1; evidence/baseline.md for the script's key and its seven test files (name the ones that really use it); evidence/compare-7.md for the form of a stage that starts with a mutation run; D-11, D-33, D-35 and D-40 (3) for the form of a mutation run; issue 741 (a live claim is never read as dead).

## Prompt
On feature/own-code-shipped-scripts: Start on the Fable model, claude-fable-5-2 (the owner's rule for the own-code EPICs). Act as the team lead. Deliver stage 10 of openspec/changes/own-code-shipped-scripts from handover.md.
