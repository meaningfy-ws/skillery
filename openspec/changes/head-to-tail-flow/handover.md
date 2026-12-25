# Hand-over: head-to-tail-flow, after stage 3

## Done
Stage 3, PR #1001 (merged by the merge command after this note).
Merged PRs of this EPIC: #983, #992, #998, #1001.

## Decided since the PLAN
D-10 to D-26 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
Stage 4, task 4.1, the last build stage. Read first: tasks.md §4, evidence/measure.md, evidence/cases.md, the design.md decisions the tasks cite, D-11 to D-15.
Second walk: keep `~/walks/head-to-tail/` with the baseline and the CLI binary `claude-2.1.358`; use the same settings as the baseline (D-11, D-12). The baseline ran on a loaded machine (D-14), so its elapsed times are disturbed. The low-code trial has not run (D-15).
Issue #999 before the walk: W3 (name the shared Chromium download in evidence/measure.md) and S3-W1 (the first component row with a package makes the derive check refuse until `make architecture-derive OVERWRITE=1`; the baseline met this in turn 17).
The fix commits to cherry-pick on the pin are those of tasks 3.1 to 3.9 in PR #1001.
A new line in the decisions log starts `<date> · D-n ·`, or `check-handover.py` refuses the note. The epic-end review set replaces the stage's own run.

## Prompt
On feature/head-to-tail-flow: Start on opus (guardrails §5). Act as the team lead. Deliver stage 4 of openspec/changes/head-to-tail-flow from handover.md.
