# Hand-over: agent-runtime, after task 4.4 and before task 4.5

## Done
Stage 4, tasks 4.1 to 4.4, on branch `feature/agent-runtime-stage-4` (its own pull request):
- 4.1 spike: all four hook questions answered yes on Claude Code 2.1.346; no PLAN fallback applies
  ([`evidence/spike-hooks.md`](evidence/spike-hooks.md)).
- 4.2 `no-poll-loops` gives a wrapped sleep loop the bare verdict (`bash -c`, `env`, `nohup`, `sudo`,
  shell options; nesting capped at 4).
- 4.3 `rules-first` gives a subagent its role's rules at `SubagentStart` (D-11); the builder card
  and `team-and-briefs.md` item 5 follow.
- 4.4 `agent_audit.py agents` counts how subagents ran (T-4).

Review: two grouped runs, 15 findings; three promoted to Critical and fixed (INV-2 bypasses behind
shell and long options; agent bodies against D-11), the rest under the floor in the PR body. Stage
check: pass, every item of 4.1 to 4.4 and both accepted findings met; the `@manual` results are
due in 4.10.

## Decided since the PLAN
- INV-2 note and the end of D-11 record the three promoted findings.

## Open
- The `@manual` scenarios of `role-inventory.feature` and the agent features need the hook
  installed, so they run after a release that carries it.
- Under the floor, worth a follow-up: one `KNOWN_TYPES` (audit and digest have drifted); the
  Python and JavaScript role lookups both checked against `tests/fixtures/role-lookup.json`; the
  `Rules (rules-first):` header as a named contract between the hook and the audit.
- Carried: unguarded inventory reads in `skill_inventory._outputs`, type checks of `bundles` and
  `activities[].agents`, one home for `ROLE_INVENTORY`, a JSON Schema for the inventory.
- 2.11, the owner's routing-file line and the `--plugin-dir` symlink issue stay as after stage 3.
- **Order.** 4.5 to 4.10 wait for `workflow-engine` tasks 2.8, 2.10 (done locally, not merged), 3.1
  and 3.2 (engine stage 3, after its stage 2 merges).

## Next
Task 4.5 (check E-1 to E-5) once the engine tasks are merged, with
[`epic-delivery`](../../../skills/epic-delivery/SKILL.md). Read `design.md` D-9, D-10, T-6. Check:
`make validate`, `make validate-spine`, then `npx openspec validate agent-runtime --strict`.

## Prompt
Act as the team lead. Deliver stage 4 tasks 4.5 to 4.10 of openspec/changes/agent-runtime from its
handover.md, in a new worktree on a branch from develop, once workflow-engine 2.8, 2.10, 3.1 and 3.2
are merged: read the siblings again (T-5) first. Ask me before pushing or merging.
