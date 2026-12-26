# Hand-over: own-code-shipped-scripts, after stage 6

## Done
Stage 6 (tasks 6.1 to 6.3), PR #1130 (merged by the merge command after this note).
Merged PRs of this EPIC: #1118 (stage 1), #1121 (stage 2), #1124 (stage 3), #1125 (stage 4), #1129 (stage 5), #1130 (stage 6). Gate: make validate and make validate-spine PASS on c5c47ca. No code stays in the keys of the stage's nine files; 25 keys are left under `skills/`. Five exceptions took a name ending in `Error`, each old name still importable as an alias. With a key deleted, `PLR2004` in this repository's settings also counts compared strings, so a file holds more findings than `evidence/baseline.md` gives: a brief should say to count with the project's `ruff.toml`. Builders that share a worktree format their own files with `ruff format <files>`, never `make format`; the lead runs `make format` once after the reports (D-30). The ticks of `tasks.md` make the roadmap page stale: `make roadmap` before the comparison's test run. For `N818` the form is the class renamed and the alias added, raise sites left (D-32).

## Decided since the PLAN
D-30, D-31, D-32 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
Stage 7, task 7.1 (the integrity guard, alone; the stage is tasks 7.1 to 7.3). Read first: tasks.md preamble and §7; in design.md the decisions headed "A changed line with no test gets one first" (its mutation command, with D-11: the guard is one of the five unattended scripts and gets the mutation run in every case), "A task removes its codes from the list first, then fixes", "What cleaning a file means" (its rows for `C901`, `N818` and `B905`), "The comparison report", INV-2 (the guard imports the standard library only) and the error-matrix row for a mutation run over 30 minutes; evidence/baseline.md for A-3's trial on `check_test_integrity.py`; evidence/compare-6.md.

## Prompt
On feature/own-code-shipped-scripts: Start on the Fable model, claude-fable-5-2 (the owner's rule for the own-code EPICs). Act as the team lead. Deliver stage 7 of openspec/changes/own-code-shipped-scripts from handover.md.
