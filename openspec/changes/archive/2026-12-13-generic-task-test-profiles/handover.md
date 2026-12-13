# Hand-over: generic-task-test-profiles, stage 4 delivered

> **Closed 2026-12-13.** Task 4.6 done: Proven, the owner accepted (design D-74), the change is
> archived. The *Open* and *Next* lists below are history.

## Done
Stage 4 (tasks 4.0 to 4.5) is on `feature/generic-task-test-profiles-stage-4`, in a PR into
`develop` that is not merged yet. B-1 was diagnosed as C2, and F-B is now in `proposal-writing`
step 5 and `executive-communication` step 1. D-71's pointer is in `sales-conversations`, *After*,
step 2. The tests and the `@manual` scenario are in `tests/`. The pairs were rerun after stage 4
(`evidence/baseline.md`, `evidence/baseline/runs-4.json`, `evidence/b1-diagnosis.md`).

## Decided since the PLAN
D-73 (stage 4's delivery: C2 and F-B; RISK-15 found commits outside this EPIC, so the *without*
runs were made again; one discard; the CHANGELOG clause).

## Open
- The owner merges the stage-4 PR.
- Task 4.6, the acceptance demo. The owner answers O-5 for B-1 (the *with* run started the
  reader) and B-4 (it did not), and may overrule B-3's yes. The scheduled sales scenario is run
  once more by hand (RISK-19). **Proven** needs O-5 yes for two of B-1, B-3 and B-4. Below that,
  the owner chooses: ship as is, drop a profile, or re-shape. There is no second fix loop (D-72).
- B-4's skip: the pointer was read and not followed. If the owner wants this fixed, it needs a
  re-shape, not a fix in this stage.
- On the outcome, the CHANGELOG qualifier "the reader did not always run" goes only if Proven
  (D-72).
- Before the archive: reconcile the `test-strategy` delta with `openspec/specs/test-strategy`
  (PR #437). After it: tell `orchestrate-external-skills` (DEC-21).
- `tests/evals/README.md`'s trigger method belongs to `evaluate-catalogue` (D-58).

## Next
Task 4.6 with the owner, once the stage-4 PR is merged. Read first: D-72, D-73,
`evidence/baseline.md` *The pairs after stage 4*, `evidence/acceptance.md`.

## Prompt
Act as the team lead (epic-delivery). Pull develop, then run task 4.6 (the acceptance demo) of
openspec/changes/generic-task-test-profiles from handover.md with the owner. Record the verdict in
evidence/acceptance.md. If Proven, archive the change (spec-stewardship); otherwise follow the
owner's choice.
