# Hand-over: own-code-shipped-scripts, after stage 7

## Done
Stage 7 (tasks 7.1 to 7.3), PR #1131 (merged by the merge command after this note).
Merged PRs of this EPIC: #1118 (stage 1), #1121 (stage 2), #1124 (stage 3), #1125 (stage 4), #1129 (stage 5), #1130 (stage 6), #1131 (stage 7). Gate: make validate and make validate-spine PASS on f2730ca. The integrity guard has no key left; 24 keys are left under `skills/`. The review and the tester found no Critical finding and the check passed with no unmet item; nine lines went to issue #1119, of which the checker would give one an issue of its own: an added `xfail` line with `skipif` and `which(` in a comment passes the guard's skip rule, at the base too. For a mutation run: `$TMPDIR` is unset in a worker's shell, so the brief names a scratch folder; under load the run needs `--jobs 10 --timeout-factor 6`; one test file and `--max-time 1500` keep it inside 30 minutes, and 1,500 s decided about 390 of 2,275 mutants; a `--mutant` selector is a substring of the printed row, `<file>:<line>@`, taken from `fermut list` only for lines that hold a mutant, since one selector with no match stops the whole run (D-33, D-35). This repository registers no Hypothesis profile `tester`: a tester's brief leaves `--hypothesis-profile=tester` out.

## Decided since the PLAN
D-33, D-34, D-35, D-36 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
Stage 8, task 8.1 (`rulebook/scripts/rules.py`; the stage is tasks 8.1 to 8.3). Read first: tasks.md preamble and §8; in design.md the decisions headed "A changed line with no test gets one first", "A task removes its codes from the list first, then fixes", "What cleaning a file means" (its rows for `PLR2004`, `B904`, `DTZ011`, `E731`, `N818`, `C901`, `PLR0912` and `PLR0915`; `TID251` stays), "The comparison report" (its Help text row: every subcommand of `rules.py`), INV-1 to INV-3; evidence/baseline.md for the script's lowest Python (3.11) and its 28 test files; evidence/compare-7.md; D-32 for the form of `N818`.

## Prompt
On feature/own-code-shipped-scripts: Start on the Fable model, claude-fable-5-2 (the owner's rule for the own-code EPICs). Act as the team lead. Deliver stage 8 of openspec/changes/own-code-shipped-scripts from handover.md.
