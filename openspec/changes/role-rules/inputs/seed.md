# Seed: role rules in the engine (split from agent-runtime, 2026-12-13)

The owner re-planned on 2026-12-13 ("yes, re-plan AR and DE now"): `agent-runtime` closes after its
stage 4 tasks 4.1 to 4.4; the tasks that wait for `workflow-engine` become this EPIC, so no stage
waits for another EPIC's stage (`flow-delivery`, seed item 1).

**Starts after:** `workflow-engine` is archived. Nothing else.

**Source:** `agent-runtime`'s design D-9, D-10 and T-6, plan tables T-1 and T-4, the `role-inventory`
delta and `role-inventory.feature`. Anchors below point to `agent-runtime`'s files; after it is
archived they live under `openspec/changes/archive/2026-12-13-agent-runtime/`. The closing session
of `agent-runtime` (task 5.1) moved the delta parts that 4.6 and 4.7 implement into this change's
`specs/`: in `role-inventory`, the repository file, denied commands for subagents only, and the
spawn, bypass and kill rules; in `subagent-dispatch`, the `fork-reason:` line of a fork (a MODIFIED
delta on the requirement as `agent-runtime` archived it). Shaping writes the proposal around them.

## The moved tasks, word for word (agent-runtime tasks.md, stage 4)

- [ ] 4.5 Entry check for the engine: E-1 to E-5 on `develop`, from its tasks 2.8, 2.10, 3.1 and 3.2 (`design.md#d-9-stage-4-needs-five-things-from-the-engine-whichever-it-is-dec-25`). E-2 first: a rule of ours must run with no active workflow. **Accept:** each need has a file and a line; a missing one is an issue on `workflow-engine`, and 4.6 and 4.7 wait while 4.2 to 4.4 may ship as their own pull request.
- [ ] 4.6 `lib/role-rules.ts`: role of a call, inventory and repository file, match, the three rules, the built-in kill patterns, test-first (`design.md#d-10-spawn-and-bypass-rules-warn-kill-rules-deny-dec-14-dec-17`, `plan-tables.md#t-1-the-role-inventory`). Depends on 4.1, 4.5. **Accept:** the test rows of T-7; INV-2 as a property; a run over the recorded spawns and bypasses is in `evidence/role-rules-replay.md` with the calls that would have warned or been denied.
- [ ] 4.7 The rules in the engine's list, the inventory linked into the mod's `data/` (one entry in `MOD_DATA`, `tools/bundle_gen/gen.py`), ids in `strict.ts` and `hooks.yaml`. Depends on 4.6. **Accept:** through the real hook, with no active workflow, one spawn warns and one builder's `pkill -f` is denied; `make mods` green.
- [ ] 4.8 Docs: `docs/environment/navigator.md` (the three rules, the repository file, what does not work without the bundle), `docs/development/hooks.md`, `mods.md`, CHANGELOG; `make bundles`, `make skill-inventory`, `make validate`, `make validate-spine`. **Accept:** all green.
- [ ] 4.9 Draft the issue for the switch to deny with its measure (`design.md#d-10-spawn-and-bypass-rules-warn-kill-rules-deny-dec-14-dec-17`) and the closing notes for #327, #441 and #446; post them only after the owner's yes. **Accept:** the drafts are in `evidence/`.
- [ ] 4.10 Acceptance: `implementer.feature` (wrapped poll, `pkill -f`, rules at start) and `role-inventory.feature` by hand; `agent_audit.py agents` over this stage's own sessions. **Accept:** proofs 5, 6 and 7 are in `evidence/acceptance.md`; an Opus run outside its role is explained or fixed.

Then, from the old roadmap: the switch to deny, in its own pull request, after one delivered EPIC
(D-10).

## Note for shaping

Task 4.5's escape hatch ("4.6 and 4.7 wait") disappears: this EPIC starts only when the engine is
archived, so E-1 to E-5 are a stage-start check, not a wait. `test-control` waits for this EPIC.
