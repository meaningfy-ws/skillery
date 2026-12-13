# Hand-over: workflow-engine, stage 2 built, fix pass next

## Done

- Stage 1: tasks 1.1 to 1.6 (spikes, engine comparison, fixtures, the owner's decision).
- Stage 2: tasks 2.1 to 2.10 built and committed on `feature/workflow-engine-stage-2`, rebased on
  `origin/develop` (2026-12-13) with `make validate` green. **Not pushed, no PR.**
- Challenge: two grouped review runs and the adversarial tester after 2.8. All 52 findings, with
  inputs and dispositions: [`evidence/review-stage-2.md`](evidence/review-stage-2.md).

## Decided since the PLAN

DD-1 to DD-30 in `design.md`, *Delivery decisions*. DD-1, DD-11 and DD-12 are the owner's. DD-27 to
DD-30 sort the review: C-1 to C-9 Critical (DD-28), accepted leaks (DD-29, the owner may overrule),
under the floor F-1 to F-12 (DD-30).

## Open

- The owner may overrule DD-7 (Orca prompts count as a person's) and DD-29 (the leak list).
- Nobody looked at the Orca window to confirm that `systemMessage` is not shown (DD-5).
- `agent-runtime` stage 4 waits for tasks 2.8, 2.10, 3.1 and 3.2; delivery-economy stage 2 waits
  for 4.1. Tell those sessions if the numbers change.
- `hooks.yaml`: agent-runtime stage 4 edits the `rules-first` entry, this change the `navigator-*`
  entries; whoever lands second rebases.

## Next

1. One fixer (a builder brief, test-first) for C-1 to C-9 of DD-28. It first moves
   `evidence/guard-adversarial.test.ts.txt` to `mods/navigator/lib/guard-adversarial.test.ts`
   (32 of 56 tests red), adds each R1 Critical input as a row in `guard.test.ts`, and makes all
   green. Files: `mods/navigator/lib/shell.ts`, `guard.ts` and their tests; nothing else.
2. `make bundles`, then `make validate` once; fold the regenerated bundle into the fix commit.
3. Check per the stage loop (LARGE: the checker), then the PR as a draft with the three result lines
   of the evidence file under `Results`. Push and PR need the owner's yes, which was given on
   2026-12-13 for the draft PR of this stage.
4. This note's next version is the PR's last commit.

## Prompt

Deliver the fix pass of stage 2 of `openspec/changes/workflow-engine` as the team lead. Read
`handover.md`, then DD-27 to DD-30 of `design.md` and `evidence/review-stage-2.md`.
