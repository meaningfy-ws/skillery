# Hand-over: agent-runtime, after task 4.4, before the close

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
- **Re-planned 2026-12-13** (owner): 4.5 to 4.10 moved to the EPIC `role-rules`
  (`../role-rules/inputs/seed.md`), which starts after `workflow-engine` is archived. This EPIC
  closes with §5 of `tasks.md`, which waits for nothing.

## Next
§5 of `tasks.md`: split the deltas, docs for 4.2 to 4.4, close 2.11, archive. Read
[`spec-stewardship`](../../../skills/spec-stewardship/SKILL.md) for the archive. Check:
`make validate`, `make validate-spine`, then `npx openspec validate agent-runtime --strict`.

## Prompt
Act as the team lead. Close openspec/changes/agent-runtime by §5 of its tasks.md, in a new worktree
on a branch from develop: move the role-rules parts of the deltas to openspec/changes/role-rules,
add the missing docs, close 2.11 as recorded, archive with spec-stewardship. Ask me nothing (rule
P-0010): commit, push, open the PR and merge it once make validate and make validate-spine are green
and the review is done.
