# Hand-over: own-code-shipped-scripts, after stage 8

## Done
Stage 8 (tasks 8.1 to 8.3), PR #1132 (merged by the merge command after this note).
Merged PRs of this EPIC: #1118 (stage 1), #1121 (stage 2), #1124 (stage 3), #1125 (stage 4), #1129 (stage 5), #1130 (stage 6), #1131 (stage 7), #1132 (stage 8). Gate: make validate and make validate-spine PASS on 1651e8c. `rulebook/scripts/rules.py` keeps `TID251` alone; 24 keys are left under `skills/`. The review and the tester found no Critical finding and the check passed with no unmet item; eleven lines and three oddities went to issue #1119, five of them bugs of `rules.py` that predate the stage (a line break in a field of `add` writes a note that cannot be parsed, with exit 0; four tracebacks where exit 3 or one line is expected). For the next stages: `evidence/baseline.md`'s count of test files per script matches by file name and can be too high (28 for `rules.py`, two in fact), so the builder of the first task names the files that really use the script; coverage with `patch = subprocess` in a settings file sees a script its tests start as a child process, but not one started with `python -I`; a brief names a scratch folder, since `$TMPDIR` is unset in a worker's shell, and the lead keeps its briefs and the reports outside a folder a worker may clean (two briefs and one report of stage 8 were lost from `/tmp` before the check); a tester's brief leaves `--hypothesis-profile=tester` out and asks for no `xfail` test, since a test of a rejected finding is deleted.

## Decided since the PLAN
D-37, D-38, D-39 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
Stage 9, task 9.1 (the branch scripts of `meaningfy-git-workflow`; the stage is tasks 9.1 and 9.2, five files). Read first: tasks.md preamble and §9; in design.md the decisions headed "A changed line with no test gets one first" (its lines on a script started as an isolated child process: `stop-gate.py` showed 0 of 161 lines at planning, so the mutation run takes coverage's place there), "A task removes its codes from the list first, then fixes", "What cleaning a file means" (`BLE001` and `TID251` stay), "The comparison report" (its Help text row for each script that builds an argument parser), INV-1 to INV-3; evidence/baseline.md for the five scripts' keys and lowest Python; evidence/compare-8.md; D-11, D-33 and D-35 for the form of a mutation run; D-32 for the form of `N818`.

## Prompt
On feature/own-code-shipped-scripts: Start on the Fable model, claude-fable-5-2 (the owner's rule for the own-code EPICs). Act as the team lead. Deliver stage 9 of openspec/changes/own-code-shipped-scripts from handover.md.
