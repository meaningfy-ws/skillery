# Hand-over: generic-task-test-profiles, after stage 3

## Done
Stage 3 (the rows and the proofs), tasks 3.1 to 3.5, PR #466, rebased on `develop` (after #459,
#462, #465, #468, #471), reviewed in two grouped runs, checked once; not merged, the owner merges
(P-0009). The acceptance demo ran: the verdict is **sharpen before ship** (D-68).

## Decided since the PLAN
D-66 (task 3.2's base, the `echo` flag and the discard rule), D-67 (the stage-3 findings fixed: run
evidence trimmed into `evidence/baseline/runs-3.2.json`, pointers to `guardrails`
`references/adversarial-reader.md` §1, the B-1 refusal and O-5 cells corrected, the CHANGELOG line
qualified; `mktemp` paths accepted), D-68 (the verdict).

## Open
- **A further stage, not yet in the PLAN** (D-68): fix the offer read that a one-shot run skips
  (B-1), and the sales follow-up that reaches no profile through `sales-conversations` (B-4,
  stage-3 finding W4); then rerun the pairs (task 3.2's recipe). Shape it first with
  `epic-planning` and the clarity gate (≥ 9/10), then deliver it.
- O-5 for B-3 is the lead's assessment at the owner's request (`evidence/acceptance.md`); the owner
  may overrule it.
- Floor findings of stage 3: PR #466, *Delivery decisions* (W2 test constants, S2 `matrix_errors`
  asserts, the stage-1 and planted-flaw evidence with local paths already on `develop`, and others).
- The CHANGELOG's Unreleased line for the profiles ships with the next release unless the further
  stage changes it.
- `tests/evals/README.md`'s trigger method does not measure on Claude Code 2.1.333 (D-58); it
  belongs to `evaluate-catalogue`.
- #467 renames the review lenses L1 to L5; this change's files name them only in PR text and
  evidence.
- Before the archive: rebase on `develop` and reconcile the `test-strategy` delta with
  `openspec/specs/test-strategy` as archived by `activity-test-profiles` (PR #437).
- After the archive: tell `orchestrate-external-skills` (its stage 2 waits on this EPIC, DEC-21).

## Next
A shaping session for the further stage. Read first: design.md D-11, D-38, D-66, D-67, D-68;
`evidence/acceptance.md`; `evidence/baseline.md`; `evidence/baseline/with/B-1.md` (why the read was
skipped) and `with/B-4.md`; `skills/sales-conversations/SKILL.md`.

## Prompt
Act as the planner (epic-planning). Pull develop, then shape the further stage of
openspec/changes/generic-task-test-profiles that D-68 asks for, from handover.md: add it to the
PLAN (design.md and tasks.md) and run the clarity gate. Ask me the open questions in one round.
