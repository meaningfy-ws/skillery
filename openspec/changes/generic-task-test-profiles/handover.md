# Hand-over: generic-task-test-profiles, stage 4 planned

## Done
Stage 3 (tasks 3.1 to 3.5): PR #466, not merged; the verdict is **sharpen before ship** (D-68).
Stage 4 is shaped and planned on `docs/gttp-stage-4-plan`, stacked on #466 (Q-24): owner round 8
(`inputs/qa.md`, Q-24 to Q-27), DEC-18 in `proposal.md`, D-69 to D-72 in `design.md`, tasks § 4,
the `sales-method-ownership` delta (two scenarios), and the clarity gate's run 11 at 9.1/10 pass
(`evidence/clarity-gate.md`). The developer signed off the stage-4 scenarios
(`evidence/acceptance.md`).

## Decided since the PLAN
D-66 to D-68 (stage 3). For stage 4: DEC-18 (one pointer line in `sales-conversations`), D-69
(shape, branches, review set), D-70 (diagnose B-1 first, classes C1 to C4, fixes F-A and F-B), D-71
(the pointer and its test), D-72 (the reruns of B-1 and B-4, the stop rule, the $3 cap).

## Open
- The owner merges #466; then this branch is rebased on `develop` and its PR goes to `develop`.
- O-5 for B-3 is the lead's assessment; the owner may overrule it at the stage-4 demo (D-72).
- Floor findings of stage 3: PR #466, *Delivery decisions*.
- #467 renames the review lenses; the stage-4 text names them without ids.
- `tests/evals/README.md`'s trigger method belongs to `evaluate-catalogue` (D-58).
- Before the archive: rebase on `develop` and reconcile the `test-strategy` delta with
  `openspec/specs/test-strategy` (PR #437). After it: tell `orchestrate-external-skills` (DEC-21).

## Next
Stage 4, task 4.0, once #466 is merged. Read first: design.md D-66 to D-72, tasks § 4, RISK-19 to
RISK-22, `evidence/baseline.md` (task 3.2's recipe), `evidence/acceptance.md`.

## Prompt
Act as the team lead (epic-delivery). Pull develop, then deliver stage 4 of
openspec/changes/generic-task-test-profiles from handover.md, in a new worktree off develop on a
new branch, the main checkout's .venv and node_modules linked in. Do not merge: when the PR is
ready, write "make validate green on <head sha>" in its body and tell the owner the PR number.
