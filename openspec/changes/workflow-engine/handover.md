# Hand-over: workflow-engine, stage 3 done, merged

## Done

- Stages 1 and 2 (merged earlier).
- Stage 3: tasks 3.1 to 3.9 on `feature/workflow-engine-stage-3`, PR #489 into `develop`, merged on
  local gates (DD-38, P-0009, P-0010). One builder per task (DD-33). The command hooks now decide;
  `register.tsx` tracks and answers `/navigator`; the status line and band are gone.
- The user's asks: the warn verdict is carried through `decideCall` (DD-35); `register.tsx` and `io.ts`
  are in the navigator tsconfig include (DD-34); nit 1 of #474 (an errored Bash call records no
  deviation) and nit 2 (a typed `/opsx:archive` warning reaches the model, DD-36).
- Challenge: L1+L2 critical=1 warning=8 suggestion=3; L3+L4+L5 critical=0 warning=8 suggestion=8.
  Accepted R3-1, R3-2, R3-3 (DD-42), fixed test-first in one pass; the rest is under the floor in
  DD-42. Checker: 14 of 14 met.

## Decided since the PLAN

DD-1 to DD-42 in `design.md`, *Delivery decisions*. Stage 3 added DD-33 to DD-42: DD-39 (the
re-gate rule is data, `activate.unlessTicked`), DD-40 (`_check_mods` impact HIGH, additive, not
stopped for under P-0010), DD-41 (what `hooks.json` registers), DD-42 (the review).

## Open

- `PostToolUseFailure` is an inferred event name: 4.6 confirms it live.
- DD-5 (Orca hides `systemMessage`) is still unverified by eye: 4.6.
- Spawn ledger: two spawns that claim at the same instant may both be refused (each reads the
  other's claim). It fails closed and a retry passes; not fixed.
- Dead after D-13: `state.pending`, `SetPending`, `lib/actions.ts`; the 4.1 brief removes them.
- Under the floor: the DD-42 list. Two belong to stage 4 by task: the band and buttons still named in
  `navigator.md`, and a Node 23.6 requirement line (4.3); the 300 ms budget measured through
  `hook.mjs` on a matched call (4.6).
- `agent-runtime` and `delivery-economy` are archived on `develop`: nobody to tell.

## Next

Stage 4 in this session or a fresh one, from `develop`: 4.1 first (with the dead-code removal),
then 4.2 to 4.5, 4.6 last. 4.6 needs the owner to run the `@manual` Orca demo, or to say skip.

## Prompt

Deliver stage 4 of `openspec/changes/workflow-engine` as the team lead, then accept and archive.
Read `handover.md`, `tasks.md` stage 4, and DD-39 to DD-42 of `design.md`.
