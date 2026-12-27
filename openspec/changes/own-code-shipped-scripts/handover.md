# Hand-over: own-code-shipped-scripts, after stage 12

## Done
Stage 12 (tasks 12.1 to 12.3), PR #1138 (merged by the roadmap lead's merge command after this note).
Merged PRs of this EPIC: #1118 (stage 1), #1121 (stage 2), #1124 (stage 3), #1125 (stage 4), #1129 (stage 5), #1130 (stage 6), #1131 (stage 7), #1132 (stage 8), #1133 (stage 9), #1136 (stage 10), #1137 (stage 11), #1138 (stage 12). Gate: make validate and make validate-spine PASS on 8c9cac8, run once, last (D-46). `lead-automation.py` keeps `TID251` only: three named constants for `PLR2004`; 21 keys are left under `skills/`. The mutation run of the changed lines killed every mutant (D-50). The second command of the design's comparison with the installed release prints the same script for the release 5.4.0 and the checkout but for the folder. The review found 0 Critical, the tester 6 findings that the base has too, all ten under the floor (D-52); the check passed with no unmet item (D-53). For the next stage: the appetite is MEDIUM, so the review runs; stage 13 is the last build stage, so the epic-end set takes the place of its run; a builder's mutation run of one small test file takes `--no-schemata --jobs 4` under `timeout 600` (D-48 (2)); `make roadmap` before the head's test run; the PR body gets every result line before the checker reads it.

## Decided since the PLAN
D-50 to D-53 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
Stage 13, task 13.1 (the lead's precheck, alone, and the close; tasks 13.1 to 13.5, the file `epic-delivery/scripts/lead-precheck.py`, the gate's probe in `tests/test_own_code_gate.py` (13.2), the comparison with the installed release (13.4) and `evidence/close.md` (13.5)). Read first: tasks.md preamble and §13 (13.3 is the riskiest task); in design.md the decisions "A changed line with no test gets one first", "What cleaning a file means", "The comparison report", "The unattended scripts are compared with the installed release", "The gate's own probe must not need a listed file", INV-1 to INV-3, RISK-1 and RISK-7; evidence/baseline.md for the script's key (`BLE001` and `TID251` stay) and its test files; evidence/compare-12.md and compare-10.md for the form of a stage; D-43, D-45, D-48 and D-50 for the form of a mutation run. The first command of that comparison needs a base that is not red, and while the lead's claim is live the precheck answers `live: claim` (D-45 (4)).

## Prompt
On feature/own-code-shipped-scripts: Start on the Fable model, claude-fable-5-2 (the owner's rule for the own-code EPICs). Act as the team lead. Deliver stage 13 of openspec/changes/own-code-shipped-scripts from handover.md.
