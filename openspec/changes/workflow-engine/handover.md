# Hand-over: workflow-engine, stage 2 done, in review

## Done

- Stage 1: tasks 1.1 to 1.6 (spikes, engine comparison, fixtures, the owner's decision).
- Stage 2: tasks 2.1 to 2.10 on `feature/workflow-engine-stage-2`, rebased on `origin/develop`
  (2026-12-13), `make validate` green, pushed as a **draft PR into `develop`**. Not merged: the
  merge needs the owner's yes (P-0009).
- Challenge: two grouped review runs and the adversarial tester after 2.8; 52 findings, with
  inputs and dispositions, in [`evidence/review-stage-2.md`](evidence/review-stage-2.md).
- Fix pass: C-1 to C-9 of DD-28 fixed test-first. `guard-adversarial.test.ts` is in `lib` and has
  58 tests, all green. What the fix pass settled is DD-31.
- Check: the checker passed with two title nits, fixed by the lead.

## Decided since the PLAN

DD-1 to DD-32 in `design.md`, *Delivery decisions*. DD-1, DD-11, DD-12 and DD-32 are the owner's.
DD-32 (building never blocks; the spawn rule in every mode; the workflow `stage` field) amended the
stage-2 PR before merge. Stage 3.2 wires `decideCall` into the hook: carry the `warn` verdict
through it as `register.tsx` does for commit and archive.

## Open

- The owner may overrule DD-7 (Orca prompts count as a person's) and DD-29 (the leak list).
- Nobody looked at the Orca window to confirm that `systemMessage` is not shown (DD-5).
- Under the floor: F-1 to F-13 (DD-30, DD-31). F-1 comes back when 3.2 wires the hook.
- `agent-runtime` stage 4 waits for 3.1 and 3.2; delivery-economy stage 2 waits for 4.1. Tell
  those sessions if the numbers change.
- `hooks.yaml`: agent-runtime stage 4 edits the `rules-first` entry and this change the
  `navigator-*` entries. Whoever lands second rebases.

## Next

1. The owner merges the stage-2 PR.
2. Stage 3 in a fresh session, from `develop`: 3.1, then 3.2, then the rest of the stage in
   `tasks.md` order.

## Prompt

Deliver stage 3 of `openspec/changes/workflow-engine` as the team lead, starting with 3.1 and 3.2.
Read `handover.md`, `tasks.md` stage 3, and DD-24 to DD-31 of `design.md`.
