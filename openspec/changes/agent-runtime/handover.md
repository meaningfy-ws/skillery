# Hand-over: agent-runtime, after stage 3 and before stage 4

## Done
Stage 3 (tasks 3.1 to 3.9) is delivered in pull request 462: `role-inventory.json` replaces the
model matrix, the `role_inventory` lint holds each agent to its row, the activity and role tables
are rendered by `make skill-inventory`, and implementer and code-reviewer read Serena diagnostics
(`[tool.pyright]` in the project-setup template). Review: two grouped runs, 15 findings; one
promoted to Critical and fixed (an agent with no `tools` key escaped its row's ceiling, D-7), two
lead-fixed, the rest under the floor in the PR body. Stage check: 13 items, none unmet. Acceptance:
proof 4 and the diagnostics scenarios in [`evidence/acceptance.md`](evidence/acceptance.md).

## Decided since the PLAN
- D-7 gains one sentence: an agent with no `tools` key fails its row when the row has
  `tools.allow` (stage 3 review).

## Open
- 2.11 stays open (proof 2) until the follow-up EPIC for the description cuts passes; that EPIC is
  not shaped yet.
- The owner's global routing file: the one-line change in the PR 462 body is the owner's to apply.
- `--plugin-dir` does not register agents through the bundle's symlinks; acceptance ran from a copy
  with the symlinks resolved. Worth a skillery issue.
- Under the floor, candidates for stage 4: unguarded inventory reads in `skill_inventory._outputs`,
  type checks of `bundles` and `activities[].agents`, one home for `ROLE_INVENTORY`, a JSON Schema in
  place of the hand-written checks (shared with the stage-4 hook).
- **Order.** Stage 4's engine part (4.6, 4.7) waits for `workflow-engine` tasks 2.8, 2.10, 3.1
  and 3.2 (task 4.5 checks E-1 to E-5); 4.2 to 4.4 may ship alone.

## Next
Stage 4, task 4.1 (the spike first), with [`epic-delivery`](../../../skills/epic-delivery/SKILL.md).
Read `design.md` D-9 to D-12, T-1, T-4 and T-7. Check: `make validate`, `make validate-spine`, then
`npx openspec validate agent-runtime --strict`.

## Prompt
Act as the team lead. Deliver stage 4 of openspec/changes/agent-runtime from its handover.md, in a
new worktree on a branch from develop: read the siblings again (T-5), then run tasks 4.1 to 4.10.
Commit and push freely; open a PR into develop and ask me before merging.
