# Seed: test control (split from delivery-economy, 2026-12-13)

The owner re-planned on 2026-12-13 ("yes, re-plan AR and DE now"): `delivery-economy` closes after
its stage 1; its stage 3, which needs the role mechanism that `agent-runtime` tasks 4.6 and 4.7 were
to build (now the EPIC `role-rules`), becomes this EPIC, so no stage waits for another EPIC's stage
(`flow-delivery`, seed item 1).

**Starts after:** `role-rules` is archived. Nothing else.

**Source:** `delivery-economy`'s design D-8 to D-11 and D-13, plan table T-2, the `test-control`,
`test-strategy` and `lean-project-templates` deltas and the stage 3 parts of the others. Anchors below
point to `delivery-economy`'s files, archived on 2026-12-13 under
`openspec/changes/archive/2026-12-13-delivery-economy/`. Its closing session moved those delta
parts into this change's `specs/` (`test-control`, `test-strategy`, `lean-project-templates`,
`subagent-dispatch`); the MODIFIED requirements carry the final text of all stages and apply on top
of the living specs.

**Open from delivery-economy, the owner's:** O-2 (before 3.8: approval to run the baseline) and O-4
(before 3.4).

## The moved tasks, word for word (delivery-economy tasks.md, stage 3)

- [ ] 3.1 Entry: task 2.10 is done; `agent-runtime` stages 2 to 4 are on `develop`; read the merged schema and how it tells a builder from the lead; check the siblings as in 1.1 and where `evaluate-catalogue` stands (`design.md#d-10-builder-denials-use-agent-runtimes-mechanism-dec-5-dec-11`). **Accept:** one line in the PR body; a mechanism that cannot hold the list goes to the owner.
- [ ] 3.2 `no-poll-loops`: the three shapes, the message and the `hooks.yaml` text, test-first (`design.md#d-9-no-poll-loops-learns-three-tail-shapes-dec-5`). **Accept:** every example of `wait-hook.feature` is a test case; `make mods` green.
- [ ] 3.3 Builder denials as data in the merged mechanism (`design.md#d-10-builder-denials-use-agent-runtimes-mechanism-dec-5-dec-11`). **Accept:** each command of the list is denied for a builder and runs for the lead; `make test-changed` runs for both.
- [ ] 3.4 Seed order in Prepare, guards line in `builder-brief.md`, T1 wording, the three rules in `software.md` (`design.md#d-8-three-rules-in-test-strategy-beside-the-ladder`, `design.md#d-10-builder-denials-use-agent-runtimes-mechanism-dec-5-dec-11`). **Accept:** `tests/test_test_strategy.py` green; `guardrails` unchanged.
- [ ] 3.5 `project-setup`: the lane variables, `test-control.mk`, the flag, pins from the newest tag, ignore line (`design.md#d-11-the-queue-profile-is-one-optional-make-file-dec-4`). **Accept:** `make -n` output of every lane without the flag is the same as before the change; the scaffold probe is green.
- [ ] 3.6 The lane-check test template, and the `--test-queue` tests of `plan-tables.md#t-2-tests-written-moved-or-rewritten` (`design.md#d-11-the-queue-profile-is-one-optional-make-file-dec-4`). **Accept:** it fails on a lane without `loadgroup`; `project-setup` is within its budget with no new exception.
- [ ] 3.7 CHANGELOG, `make bundles`, `make skill-inventory`, `make validate` (`design.md#d-12-deltas-and-order`). **Accept:** all green.
- [ ] 3.8 Run by hand `test-queue-for-parallel-sessions.feature`, `builder-heavy-lanes.feature` and, with the owner's approval (O-2), `delivery-baseline.feature` (`design.md#d-13-baseline-and-success-measure`). **Accept:** results in `evidence/acceptance.md`; without approval, the baseline is recorded as not run.

## Note for shaping

3.1's "task 2.10 is done" and "`agent-runtime` stages 2 to 4" become: `review-restructure` need not be
done (no shared file is known; check at stage start), and `role-rules` is archived. Tasks 3.2, 3.4
and 3.5 need neither; shaping may split them into a stage that starts first, or into their own EPIC
that starts now.
