# Hand-over: own-code-shipped-scripts, after the owner's accept

## Done
The owner accepted the EPIC on 2026-12-27 (`accept own-code-shipped-scripts`, on Orca item 309, the close PR #1140), knowing that one measurement of the acceptance report reads fail: 2 of the 34 findings the Ruff list still hides (`SIM115` in `phase_times.py`, D-14) are of none of the three kinds the success measure names. The record is `evidence/acceptance.md`, added to the close PR #1140 with the decision D-59; the PR is merged into `develop` by the lead's merge command after this note, once the full gates are green on its head. All thirteen build stages are merged: #1118, #1121, #1124, #1125, #1129, #1130, #1131, #1132, #1133, #1136, #1137, #1138, #1139.

## Decided since the PLAN
D-54 to D-59 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
The docs stage. The EPIC changed no use case, architecture, installation or user-facing behaviour, so the lead writes `evidence/docs-owed.md`; what is owed is `CHANGELOG.md`: the lines for the scripts of stages 8 to 13 (`rules.py`, `branch_state.py`, `census.py`, `closeout.py`, `worktree_claim.py`, `stage-feed.py`, `stop-gate.py`, `check-handover.py`, `lead-automation.py`, `lead-precheck.py`), naming the renamed exceptions (issue #1119, the stage 13 comment, finding 5; D-57 (9)). Then the archive per spec-stewardship, with the review-cost record before it, and the close-out once the archive PR has merged (epic-delivery, stage loop, The close).

## Prompt
On feature/own-code-shipped-scripts: Start on the Fable model, claude-fable-5-2 (the owner's rule for the own-code EPICs). Act as the team lead. Continue the close of openspec/changes/own-code-shipped-scripts from handover.md: the docs stage, then the archive, then the close-out.
