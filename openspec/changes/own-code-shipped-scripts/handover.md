# Hand-over: own-code-shipped-scripts, after stage 11

## Done
Stage 11 (tasks 11.1 and 11.2), PR #1137 (merged by the roadmap lead's merge command after this note).
Merged PRs of this EPIC: #1118 (stage 1), #1121 (stage 2), #1124 (stage 3), #1125 (stage 4), #1129 (stage 5), #1130 (stage 6), #1131 (stage 7), #1132 (stage 8), #1133 (stage 9), #1136 (stage 10), #1137 (stage 11). Gate: make validate and make validate-spine PASS on 9d9f48f, run once, last (D-46). `check-handover.py` leaves the Ruff list: `NotFound` is `NotFoundError` with the old name as alias, five named constants for `PLR2004`; 21 keys are left under `skills/`. The mutation run of the changed lines killed every mutant (D-48). The review found 0 Critical and 3 Warnings, all under the floor; the check found no Critical finding and three unmet items, settled as D-49 (the review the lead had skipped by mistake, the count, the comparison rows). For the next stages: the appetite is MEDIUM, so no stage is a small stage and the review runs every time; a builder's mutation run of one small test file takes `--no-schemata --jobs 4` under `timeout 600` (D-48 (2)); `make roadmap` before the head's test run.

## Decided since the PLAN
D-43 to D-49 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
Stage 12, task 12.1 (the lead's automations, alone; tasks 12.1 to 12.3, one file `epic-delivery/scripts/lead-automation.py`, with the comparison with the installed release at its end, task 12.3). Read first: tasks.md preamble and §12; in design.md the decisions "A changed line with no test gets one first", "What cleaning a file means", "The comparison report", "The unattended scripts are compared with the installed release", INV-1 to INV-3; evidence/baseline.md for the script's key (`TID251` stays) and its test files; evidence/compare-11.md and compare-10.md for the form of a stage; D-43, D-45 and D-48 for the form of a mutation run. While the lead's claim is live the precheck answers `live: claim` (D-45 (4)).

## Prompt
On feature/own-code-shipped-scripts: Start on the Fable model, claude-fable-5-2 (the owner's rule for the own-code EPICs). Act as the team lead. Deliver stage 12 of openspec/changes/own-code-shipped-scripts from handover.md.
