# Hand-over: own-code-shipped-scripts, after the docs stage

## Done
The docs stage, as PR #1141. The EPIC changed no use case, architecture, installation or user-facing behaviour, so no page is owed (`evidence/docs-owed.md`); what was owed is in `CHANGELOG.md`: three lines under Changed for the scripts of stages 8 to 13 (`rules.py`; `branch_state.py`, `census.py`, `closeout.py`, `worktree_claim.py`; `check-handover.py`, `lead-automation.py`, `stop-gate.py`, `stage-feed.py`, `lead-precheck.py`), with the codes that stay on the Ruff list and the four renamed exceptions (`Usage` and `Refused` of `rules.py`, `NotFound` of `check-handover.py`, `Failure` of `lead-precheck.py`), which closes finding 5 of the stage 13 comment on issue #1119 (D-57 (9)). The full gates (`make validate`, `make validate-spine`) ran once, green, on 508e0e52; the PR is merged into `develop` by the lead's merge command after this note. The owner accepted the EPIC on 2026-12-27 (D-59, `evidence/acceptance.md`, PR #1140); all thirteen build stages are merged.

## Decided since the PLAN
D-54 to D-59 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
The archive per `spec-stewardship`, with the review-cost record before it (`session-retrospective`, *Review cost*). Then the close-out, once the archive PR has merged: `meaningfy-git-workflow`'s `scripts/closeout.py own-code-shipped-scripts` on the main checkout (epic-delivery, stage loop, The close).

## Prompt
On feature/own-code-shipped-scripts: Start on the Fable model, claude-fable-5-2 (the owner's rule for the own-code EPICs). Act as the team lead. Continue the close of openspec/changes/own-code-shipped-scripts from handover.md: the review-cost record and the archive, then the close-out after the archive PR merges.
