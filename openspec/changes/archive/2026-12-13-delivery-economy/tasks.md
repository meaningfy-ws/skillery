> Derives from: EPIC `delivery-economy` ([`proposal.md`](proposal.md)); design in [`design.md`](design.md), tables in [`plan-tables.md`](plan-tables.md).

Three build stages, one pull request each. Logic is test-first. Files per stage: `plan-tables.md#t-1-files-per-stage`.

**Re-planned 2026-12-13** (owner: "yes, re-plan AR and DE now"): this EPIC closes after stage 1.
Stage 2 waited for `workflow-engine` task 4.1 and stage 3 for `agent-runtime` stage 4; both moved word
for word to their own EPICs, [`review-restructure`](../../review-restructure/inputs/seed.md) (starts
after `workflow-engine` is archived) and [`test-control`](../../test-control/inputs/seed.md) (starts
after `role-rules` is archived). What is left is the close, which waits for nothing.

## 1. Merge policy (closes #451, #407, #395, #412)

- [x] 1.1 Stage start: `git fetch`; list what the siblings merged; rebase; confirm no sibling delta modifies a requirement this change modifies (`design.md#d-12-deltas-and-order`). If `workflow-engine`'s merge gate is already on `develop`, its key must leave out the hand-over note (O-1), and the `head-runs` example of 2.6 moves here. **Accept:** the result is one line in the PR body.
- [x] 1.2 `tests/test_merge_ready.py` from `inputs/merge-ready.trial.py` (`design.md#d-2-one-read-only-script-confirms-the-visible-command-merges`). **Accept:** its 20 cases, first red, then green with 1.3 and 1.4; the two commands are read out of `stage-loop.md`.
- [x] 1.3 `skills/epic-delivery/scripts/merge-ready.sh` from `inputs/merge-ready.draft.sh` (`design.md#d-2-one-read-only-script-confirms-the-visible-command-merges`). **Accept:** 1.2's script cases are green; the script holds no `gh pr merge`.
- [x] 1.4 `stage-loop.md` step 6: both commands, the restart limit, the merge report; remove the old command and the grant's variant; `agents/team-lead.md` and its feature state the new condition (`design.md#d-2-one-read-only-script-confirms-the-visible-command-merges`). **Accept:** 1.2 is green; no file says "unless the grant names green full gates".
- [x] 1.5 The setting in Prepare and *Authority*; T3 and the check ledger under `ci-lanes: all`; the Full gates row in `software.md` (`design.md#d-1-the-merge-setting-is-one-line-of-text-dec-9`, `design.md#d-3-ci-lanes-all-drops-t3-only-the-engines-merge-gate-must-follow`). **Accept:** every scenario of the `merge-policy` delta has its sentence in the skill; a repository that says nothing sees no change but the new command.
- [x] 1.6 The unattended rule in *Authority*; run `unattended-escalation.feature` by hand (`design.md#d-4-an-unattended-question-stops-the-stage-dec-10`). **Accept:** the note of that run is in `evidence/acceptance.md`.
- [x] 1.7 CHANGELOG, `make bundles`, `make skill-inventory`, `make validate` (`design.md#d-12-deltas-and-order`). **Accept:** all green.

## 2. A lighter review, restructured

Tasks 2.1 to 2.10: moved to [`review-restructure`](../../review-restructure/inputs/seed.md) (re-planned 2026-12-13).

## 3. Test control

Tasks 3.1 to 3.8: moved to [`test-control`](../../test-control/inputs/seed.md) (re-planned 2026-12-13).

## 4. Close (re-planned 2026-12-13; waits for nothing)

- [x] 4.1 Split: move the delta parts that only stage 2 implements (`pr-review-modes`, the review parts of `epic-delivery` and `subagent-dispatch`) to `openspec/changes/review-restructure/specs/`, and those that only stage 3 implements (`test-control`, `test-strategy`, `lean-project-templates`, the test parts of the others) to `openspec/changes/test-control/specs/`; leave here only what stage 1 built (`spec-stewardship`). **Accept:** every requirement left in this change's `specs/` has a test or a `@manual` scenario on `develop`; `make validate-spine` green.
- [x] 4.2 Docs for stage 1, where missing: the user manual's delivery page and `docs/environment/navigator.md` on `merge-on` and `ci-lanes`. **Accept:** `make validate` green.
- [x] 4.3 Archive (`spec-stewardship`); the closing note names #451, #407, #395 and #412 as closed and #360 as carried by `test-control`. **Accept:** the change is under `openspec/changes/archive/`; `make validate`, `make validate-spine` green.

## Roadmap

1.1 → … → 1.7 (merged, PR #459); then 4.1 → 4.2 → 4.3, waiting for nothing.
`review-restructure` after `workflow-engine` is archived; `test-control` after `role-rules` is
archived. Follow-up, not gated: read the DEC-8 measure on the next two delivered EPICs.

## Verification

`make validate`, `make validate-spine` and `npx --yes @fission-ai/openspec@1.4.1 validate delivery-economy --strict` are green at the close.
