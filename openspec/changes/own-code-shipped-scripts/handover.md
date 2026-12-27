# Hand-over: own-code-shipped-scripts, after stage 13

## Done
Stage 13 (tasks 13.1 to 13.5), PR #1139 (open; merged by the roadmap lead's merge command after this note). It is the last build stage: every task of tasks.md is ticked.
Merged PRs of this EPIC: #1118 (stage 1), #1121 (stage 2), #1124 (stage 3), #1125 (stage 4), #1129 (stage 5), #1130 (stage 6), #1131 (stage 7), #1132 (stage 8), #1133 (stage 9), #1136 (stage 10), #1137 (stage 11), #1138 (stage 12). Gate: make validate and make validate-spine PASS on 07ea1cc, run once, last (D-46). `lead-precheck.py` keeps `BLE001` and `TID251` only: five named constants, `FailureError` with `Failure` as its alias, `_plan_line` taken out of `choose`, and `choose` takes the private dataclass `_Ask`; 21 keys are left under `skills/`, none with `PLR2004`. The gate's own probe passes with no listed file. The comparison with the installed release 5.4.0 gave the same exit code, stderr line and cron script but for the folder (evidence/compare-13.md). The close figures are in evidence/close.md. The epic-end review (correctness, design) found 0 Critical and the tester no difference between head and base; three of thirteen findings were corrected in documents and ten are under the floor in #1119 (D-57); the check passed with no unmet item (D-58).

## Decided since the PLAN
D-54 to D-58 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
The close: the acceptance report. A fresh session, after PR #1139 is merged, writes `evidence/acceptance-report.md` and opens the close PR `docs: own-code-shipped-scripts acceptance report`; then, on the developer's `accept` or their standing acceptance for this EPIC, the docs, the archive and the close-out (epic-delivery, stage loop, The close). Read first: proposal.md for the success measure; evidence/close.md and evidence/compare-13.md for the figures; evidence/decisions-log.md D-54 to D-58; issue #1119 for the findings under the floor of every stage, among them the missing CHANGELOG lines of stages 8 to 13.

## Prompt
On feature/own-code-shipped-scripts: Start on the Fable model, claude-fable-5-2 (the owner's rule for the own-code EPICs). Act as the team lead. Run the close of openspec/changes/own-code-shipped-scripts from handover.md: the acceptance report.
