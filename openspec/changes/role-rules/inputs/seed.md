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
archived, so E-1 to E-5 are a stage-start check, not a wait. `test-control` is folded into this EPIC
(next section), so it no longer waits for it.

## Test control (folded in from test-control, 2026-12-13)

The owner approved the consolidation on 2026-12-13: the former EPIC `test-control` is part of this
one. It was split from `delivery-economy` on the same day; its stage 3 needed the role mechanism
that tasks 4.6 and 4.7 above build. Like the rest of this EPIC, it **waits for `workflow-engine`'s
archive** and for nothing else.

**Source:** `delivery-economy`'s design D-8 to D-11 and D-13, plan table T-2, the `test-control`,
`test-strategy` and `lean-project-templates` deltas and the stage 3 parts of the others. Anchors
below point to `delivery-economy`'s files, archived on 2026-12-13 under
`openspec/changes/archive/2026-12-13-delivery-economy/`. Its closing session moved those delta parts
into `specs/` (`test-control`, `test-strategy`, `lean-project-templates`, `subagent-dispatch`); in
`specs/subagent-dispatch/spec.md` they now sit beside this EPIC's own requirement. The MODIFIED
requirements carry the final text of all stages and apply on top of the living specs.

The work has two halves:

- **(a) Builder denials and the no-poll-loops hook.** They build on the per-role mechanism of the
  tasks above (4.6, 4.7): denials are data in the role inventory, and the hook learns three `tail`
  shapes. Tasks 3.1 to 3.3.
- **(b) The test-queue profile and the three test rules.** The optional queue profile in
  `project-setup` (`test-control.mk`), the three rules in `test-strategy`, the builder brief's guards
  line. Tasks 3.4 to 3.8. These need no role mechanism; shaping may split them into a stage that
  starts first.

**Open from delivery-economy, the owner's, deferred by the owner to the stage that runs them:**
O-2 (before 3.8: approval to run the baseline) and O-4 (before 3.4).

### The moved tasks, word for word (delivery-economy tasks.md, stage 3)

Numbered 3.x as in the source; shaping renumbers them into this EPIC's stages.

- [ ] 3.1 Entry: task 2.10 is done; `agent-runtime` stages 2 to 4 are on `develop`; read the merged schema and how it tells a builder from the lead; check the siblings as in 1.1 and where `evaluate-catalogue` stands (`design.md#d-10-builder-denials-use-agent-runtimes-mechanism-dec-5-dec-11`). **Accept:** one line in the PR body; a mechanism that cannot hold the list goes to the owner.
- [ ] 3.2 `no-poll-loops`: the three shapes, the message and the `hooks.yaml` text, test-first (`design.md#d-9-no-poll-loops-learns-three-tail-shapes-dec-5`). **Accept:** every example of `wait-hook.feature` is a test case; `make mods` green.
- [ ] 3.3 Builder denials as data in the merged mechanism (`design.md#d-10-builder-denials-use-agent-runtimes-mechanism-dec-5-dec-11`). **Accept:** each command of the list is denied for a builder and runs for the lead; `make test-changed` runs for both.
- [ ] 3.4 Seed order in Prepare, guards line in `builder-brief.md`, T1 wording, the three rules in `software.md` (`design.md#d-8-three-rules-in-test-strategy-beside-the-ladder`, `design.md#d-10-builder-denials-use-agent-runtimes-mechanism-dec-5-dec-11`). **Accept:** `tests/test_test_strategy.py` green; `guardrails` unchanged.
- [ ] 3.5 `project-setup`: the lane variables, `test-control.mk`, the flag, pins from the newest tag, ignore line (`design.md#d-11-the-queue-profile-is-one-optional-make-file-dec-4`). **Accept:** `make -n` output of every lane without the flag is the same as before the change; the scaffold probe is green.
- [ ] 3.6 The lane-check test template, and the `--test-queue` tests of `plan-tables.md#t-2-tests-written-moved-or-rewritten` (`design.md#d-11-the-queue-profile-is-one-optional-make-file-dec-4`). **Accept:** it fails on a lane without `loadgroup`; `project-setup` is within its budget with no new exception.
- [ ] 3.7 CHANGELOG, `make bundles`, `make skill-inventory`, `make validate` (`design.md#d-12-deltas-and-order`). **Accept:** all green.
- [ ] 3.8 Run by hand `test-queue-for-parallel-sessions.feature`, `builder-heavy-lanes.feature` and, with the owner's approval (O-2), `delivery-baseline.feature` (`design.md#d-13-baseline-and-success-measure`). **Accept:** results in `evidence/acceptance.md`; without approval, the baseline is recorded as not run.

### Note for shaping

3.1's "task 2.10 is done" and "`agent-runtime` stages 2 to 4" become: `review-restructure` need not be
done (no shared file is known; check at stage start), and the role mechanism is this EPIC's own
earlier stage. Tasks 3.2, 3.4 and 3.5 need neither; shaping may put them in a stage that starts
first.
