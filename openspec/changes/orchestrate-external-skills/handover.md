# Hand-over: orchestrate-external-skills, re-planned after the park

## Parked
2026-11-17: the owner parked this EPIC's implementation. opencode was then retired for good
(P-0008, `docs/environment/opencode-retired.md`); the rest of the EPIC is Claude Code only (D-28).

## Done
Stage 1 (1a PR #266, 1b PR #302): both forks registered, all 24 skills read in full.
2026-12-05: the remaining PLAN (stages 2 to 4) checked against `develop` `5d636db` and revised,
D-28 to D-35 (design.md, Delivery decisions). Gate runs 3 and 4 (the planner's, 2026-12-05);
2026-12-13: independent run 5 failed at 8.7, the lead fixed its findings (owner: "registered" as
in D-11) and re-measured on `73721353`; run 6 in `evidence/clarity-gate.md`.

## Decided since the PLAN
D-17 to D-27 (stages 1a, 1b and the lean-skills revision); D-28 to D-35 (2026-12-05): opencode
moot, moved paths, the precise dependency on `generic-task-test-profiles` (D) and the 2a/2b cut,
eight references, Vale delivered, room for the pointer lines, stage 2b's doc updates, the attack.

Owner round 2026-12-05 (`inputs/owner-round-2026-12-05.md`), all recommendations accepted:
DEC-22 (appetite MEDIUM, logged re-shape) and D-36 to D-39 (the split confirmed, MEDIUM review
set and demo, DEC-18 kept, `code-reviewer` merges two lines, UC-W13 repointed).

## Open
- Follow-up (DEC-23): trim `design.md` (about 34 KB) toward the MEDIUM budget of 12 KB, as its own
  piece of work; the owner accepted the overrun for delivery.
- D stage 1 is merged (PR #439); 2b's pull request and stage 3 wait for PR #442 (D stage 2) to be
  merged (D-30).

## Next
After the gate, at MEDIUM: stage 2a (tasks 2.1, 2.2) at once; the 2b drafts
(2.3, 2.5, the four references outside I-1) beside it. Read first: tasks.md §3, design.md D-9 to
D-12 and D-28 to D-39 (D-17 to D-27 are history in `evidence/delivery-log.md`), proposal DEC-22, `specs/skill-orchestration/spec.md`, both conflict files in
`inputs/`, and D's design D-30 and D-38.

## Prompt
Act as the team lead. Deliver stage 2a of openspec/changes/orchestrate-external-skills from
handover.md.
