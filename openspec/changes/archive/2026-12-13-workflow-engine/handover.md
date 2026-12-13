# Hand-over: workflow-engine, stage 4 done, merged

## Done

- Stages 1 to 3 (merged earlier).
- Stage 4: tasks 4.1 to 4.5 and 4.7 on `feature/workflow-engine-stage-4`, PR #494 into `develop`,
  merged on local gates (P-0009, P-0010). One builder per task.
  - 4.1: the gates that guard ship, merge, publish and archive in release, epic-delivery,
    documentation and modelling are `check` gates; dead `actions.ts` exports, `state.pending` and
    `SetPending` removed (DD-43).
  - 4.2: one test per workflow file over T-2 (shaping, architecting, contract and sales share
    `shaping-workflows.test.ts`); 31 old tests rewritten onto `GatePassed`; `{change}` resolves in a
    file gate's glob (`globMatches`); `make -n` is no full-gates run again.
  - 4.3: `navigator.md`, `mods.md`, `workflow-engine.md`, four skills' navigator text, the bundle
    description. 4.4: band scenarios rewritten, `workflow-engine.feature`, the `@manual` Orca demo
    `workflow-engine-orca-demo.feature`. 4.5: CHANGELOG Unreleased.
  - 4.7 (scope added by the owner, DD-44): no fresh-session offer at a stage merge inside an open
    EPIC; `navigator.md` out of `EXEMPT`.
- Challenge: L1+L2 critical=0 warning=4 suggestion=4; L3+L4+L5 critical=0 warning=4 suggestion=8.
  Accepted R4-1 to R4-4 (DD-45), fixed in one pass; the rest is under the floor in DD-45. Checker:
  14 of 14 met.
- `readPlanSignal`, its caller and the epic-delivery `reviews` block are unchanged by stage 4
  (review-restructure builds on them).

## Decided since the PLAN

DD-1 to DD-45 in `design.md`. Stage 4 added DD-43 (what 4.1 removed, 4.1 and 4.2 land together),
DD-44 (4.7 added; the rule sits in `hygiene.ts`), DD-45 (the review). T-2 in `plan-tables.md` now
notes DD-32's warn verdict for a ship or an archive in a building workflow.

## Open

- 4.6: the owner runs `tests/features/workflow-engine-orca-demo.feature` in Orca, or says skip. It
  also confirms `PostToolUseFailure`, DD-5 (Orca hides `systemMessage`) and the 300 ms budget.
- The `tasks.md` boxes 4.1 to 4.5 and 4.7 are ticked in the archive PR (only this note may change
  after the gate commit).
- Spawn ledger race (stage 3): fails closed, a retry passes; not fixed.
- Under the floor: the DD-42 and DD-45 lists.

## Next

The close, in this session: `evidence/acceptance.md` (4.6, the verdict is the owner's),
`evidence/docs-owed.md`, tick the boxes, `make validate`, archive per `spec-stewardship`
(`openspec validate workflow-engine --strict`), one PR into `develop`.

## Prompt

Close `openspec/changes/workflow-engine` as the team lead: record acceptance and docs owed, tick
4.1 to 4.7, archive. Read this note, `tasks.md` stage 4 and DD-43 to DD-45.
