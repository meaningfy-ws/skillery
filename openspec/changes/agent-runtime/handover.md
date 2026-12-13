# Hand-over: agent-runtime, after stage 2 and before stage 3

## Done
Stage 2 (tasks 2.1 to 2.12) is delivered in pull request 458: the description caps and
`metadata.invocation` in lint, the typed procedures, the steward nudge and schedule, the three
meaningfy-core wrappers, `agent_audit.py listing`, the docs. Review: two grouped runs, 12 findings
fixed, the rest under the floor in the PR body. Stage check: 29 items, the two unmet ones closed by
the owner's decisions below. Acceptance: [`evidence/acceptance.md`](evidence/acceptance.md).

## Decided since the PLAN
- D-14 (review decisions): [`plan-tables.md`](plan-tables.md) T-9, since `design.md` is at its
  byte budget.
- Task 2.12 added: the fault that stops delegation, and `@manual` scenarios for every stage 2
  scenario without a test (owner, 2026-12-13).
- TC-16 names `brainstorming` as its external example (owner accepted, 2026-12-13).
- Proof 2 is not met: with superpowers on, 16 entry skills show a name only; with it off, all are
  described. The owner chose to cut the descriptions further in a **follow-up EPIC**; 2.11 stays
  open until it passes (2026-12-13).

## Open
- **The follow-up EPIC** for the cuts is not shaped yet (`epic-planning`); it needs a cap or a
  ranking that survives the other plugins' fill (L1-W2).
- The scheduled run's path with usage data and a flagged rule was not run (Langfuse was down), and
  the Windows form of the read rule is untested.
- **Order.** Stage 3 rebases on pull request 442 (still open). Stage 4's engine part waits for
  `workflow-engine` tasks 2.8, 2.10, 3.1 and 3.2.
- openspec 1.13.2 `validate --strict` now requires a MODIFIED block to keep every scenario name of
  the current spec.

## Next
Stage 3, task 3.1, with [`epic-delivery`](../../../skills/epic-delivery/SKILL.md). Read `design.md`,
T-1 and T-5. Check: `make validate`, `make validate-spine`, then
`npx openspec validate agent-runtime --strict`.

## Prompt
Act as the team lead. Deliver stage 3 of openspec/changes/agent-runtime from its handover.md, in a
new worktree on a branch from develop: read the siblings again (T-5), then run tasks 3.1 to 3.9.
Commit and push freely; open a PR into develop and ask me before merging.
