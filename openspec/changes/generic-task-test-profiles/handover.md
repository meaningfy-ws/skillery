# Hand-over: generic-task-test-profiles, after stage 2

## Done
Stage 2 (the profiles), tasks 2.0 to 2.11, PR #442, develop merged in, reviewed twice, merged by
the owner (P-0009) after this note.

## Decided since the PLAN
D-52 to D-65 (design.md, after D-51). Stage 2: D-58 (what an isolated run is), D-59 (the
`meaningfy-voice` description), D-60 (the lawyer runs locally), D-61 (reader accepted on round 6),
D-62 (the sales agent starts the reader only; DEC-10's effect withdrawn), D-63 (review and hand
runs), D-64 (the description cut to the 200-character reference cap; re-measured, meets the bar;
amends D-58's isolation), D-65 (the second review).

## Open
- Isolation on Claude Code 2.1.346 (D-64): `CLAUDE_CODE_SYNC_PLUGINS=0` no longer stops the plugin
  sync; the scratch config also needs a `settings.json` setting every `@synced` plugin to `false`
  in `enabledPlugins`. Check the init event of one run before any batch.
- Task 3.3a: the stage-2 Warnings left by the second review (D-65).
- Task 3.2 redoes the four *without* runs isolated per D-58, beside the *with* runs (owner).
- Task 3.3: one CHANGELOG line, not two (D-62); two issues to file (RISK-11; read-only reviewer
  agents for `sales-operations`).
- Task 3.5, the demo, also shows: the scheduled sales scenario with a thread that meets the cc
  rule (not shown in 2.7); whether an installed session opens `references/adversarial-reader.md`
  (`evidence/agent-scenarios.md`, *Not met as worded*).
- `tests/evals/README.md`'s trigger method does not measure on Claude Code 2.1.333 (D-58); it
  belongs to `evaluate-catalogue`: the owner passes this note on when that change resumes.
- Before the archive: rebase on `develop` and reconcile the `test-strategy` delta with
  `openspec/specs/test-strategy` as archived by `activity-test-profiles` (PR #437).
- After the archive: tell `orchestrate-external-skills` (its stage 2 waits on this EPIC, DEC-21).
- Floor findings of stage 2 left as they are: the PR, *Delivery decisions*.

## Next
Stage 3, task 3.1. Read first: tasks.md § 3, design.md D-10, D-14, D-15, D-17, D-26, D-33, D-46,
D-52, D-58, D-62; the spec delta `test-strategy` and `openspec/specs/test-strategy` on `develop`;
`evidence/baseline.md` and `evidence/baseline/inputs.md`. The isolated-run recipe: D-58 as
amended by D-64, `evidence/planted-flaw.md`, *Setup*, and
`inputs/evidence/triggers-meaningfy-voice.md`, *Shipped text, re-measured*.

## Prompt
Act as the team lead (epic-delivery). Pull develop, then deliver stage 3 of
openspec/changes/generic-task-test-profiles from handover.md, in a new worktree off develop on a
new branch, the main checkout's .venv and node_modules linked in. Do not merge: when the PR is
ready, write "make validate green on <head sha>" in its body and tell the owner the PR number
(there is no agent-skills coordinator session; the owner merges).
