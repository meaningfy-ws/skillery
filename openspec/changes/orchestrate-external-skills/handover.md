# Hand-over: orchestrate-external-skills, after stage 2b

## Done
Stage 1 (1a PR #266, 1b PR #302); stage 2a PR #460 (merged with `--admin`, D-41). Stage 2b
(tasks 2.3 to 2.8), PR #461: the `skill-orchestration` skill, its eight bundle tables (55 rows)
and generated install table; the `plugin:skill` parse fix (2.8); probes and the 20-query trigger
set; the `meaningfy-core` entry; UC-W13 `partial`; setup guide, README, CHANGELOG. Full gates
green on `0ed1265e` and, after the one fix, on `f610bfe9`. Two grouped reviews, 14 findings, one
accepted (L2-W1, re-labelled Critical, lead-fixed), 13 under the floor; checker pass. Merged by
the watch-and-merge command after this note, on the owner's approval.

## Decided since the PLAN
D-17 to D-27 history (`evidence/delivery-log.md`); D-28 to D-39 (2026-12-05); D-11 "registered"
(owner, 2026-12-13); D-40, D-41; D-42 (2b's builders, the bare-name lookup for `plugin:skill`,
the management row with no owner, the stage-3 pointer list, the review decisions).

## Open
- Acceptance demo 2b (D-37): ask "which skill for preparing a negotiation?" in a session with the
  bundles installed; offered to the owner at the merge, verdict to `evidence/acceptance-2b.md`.
- Task 2.7's last step: the leads of the active changes were told through the coordinator session
  that a new skill now needs a row (D-11).
- Follow-ups: task 3.0 (L4-W1, the "in no row" message names the file) and the near-miss in 4.4
  (L5-W1). DEC-23: trim `design.md` (now about 41 KB) toward 12 KB.
- Gate run 6 minors left open: anchors, no `@manual` scenario for the demos, D-13's column 3.

## Next
Stage 3 at MEDIUM: task 3.0 (test first), then 3.1 to 3.5. The pointer list is D-42's, not
D-13's forecast. Read first: tasks.md §4, design.md D-13, D-14, D-33, D-39, D-42,
`specs/skill-orchestration/spec.md` (pointer-line requirement), `specs/sales-method-ownership/spec.md`.

## Prompt
Act as the team lead. Deliver stage 3 of openspec/changes/orchestrate-external-skills from
handover.md.
