# Hand-over: agent-runtime, after the PLAN and before delivery

## Done
The PLAN is written and gated at 9.2 of 10 ([`evidence/clarity-gate.md`](evidence/clarity-gate.md)):
[`design.md`](design.md), [`plan-tables.md`](plan-tables.md), [`tasks.md`](tasks.md) and nine spec
deltas. No code has changed.

## Decided since the PLAN
none.

## Open
- **The owner has not signed off the scenarios** in `specs/` yet; stage 2 waits for it. The readings
  D-3, D-9 and D-10 are confirmed (2026-12-13).
- **Order.** Stages 2 and 3 wait for no sibling; stage 3 rebases on pull request 442. Tasks 4.6 and 4.7
  wait for `workflow-engine`, whose owner still chooses harden, replace or module only.
- **E-2 decides stage 4:** our rules must run with no active workflow, and the engine's spec says it
  guards nothing then. Its session has no technical objection; the owner has the question.
- `design.md` is almost at its budget of 16,384 bytes; new detail goes to `plan-tables.md`.

## Next
Stage 2, task 2.1, with [`epic-delivery`](../../../skills/epic-delivery/SKILL.md). Read `design.md`
(D-1 to D-5, D-12), T-2, T-3, T-5 and T-7.
Check: `make validate`, then
`npx --yes @fission-ai/openspec@1.4.1 validate agent-runtime --strict`.

## Prompt
Act as the team lead. Deliver stage 2 of openspec/changes/agent-runtime from its handover.md: check that
the owner has signed off the scenarios, read the siblings again (T-5), then run tasks
2.1 to 2.11. Commit nothing and push nothing without my yes.
