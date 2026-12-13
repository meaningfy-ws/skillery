> Derives from: EPIC `delivery-economy` ([`proposal.md`](proposal.md)); design in [`design.md`](design.md), tables in [`plan-tables.md`](plan-tables.md).

Three build stages, one pull request each. Logic is test-first. Files per stage: `plan-tables.md#t-1-files-per-stage`.

## 1. Merge policy (closes #451, #407, #395, #412)

- [x] 1.1 Stage start: `git fetch`; list what the siblings merged; rebase; confirm no sibling delta modifies a requirement this change modifies (`design.md#d-12-deltas-and-order`). If `workflow-engine`'s merge gate is already on `develop`, its key must leave out the hand-over note (O-1), and the `head-runs` example of 2.6 moves here. **Accept:** the result is one line in the PR body.
- [x] 1.2 `tests/test_merge_ready.py` from `inputs/merge-ready.trial.py` (`design.md#d-2-one-read-only-script-confirms-the-visible-command-merges`). **Accept:** its 20 cases, first red, then green with 1.3 and 1.4; the two commands are read out of `stage-loop.md`.
- [x] 1.3 `skills/epic-delivery/scripts/merge-ready.sh` from `inputs/merge-ready.draft.sh` (`design.md#d-2-one-read-only-script-confirms-the-visible-command-merges`). **Accept:** 1.2's script cases are green; the script holds no `gh pr merge`.
- [x] 1.4 `stage-loop.md` step 6: both commands, the restart limit, the merge report; remove the old command and the grant's variant; `agents/team-lead.md` and its feature state the new condition (`design.md#d-2-one-read-only-script-confirms-the-visible-command-merges`). **Accept:** 1.2 is green; no file says "unless the grant names green full gates".
- [x] 1.5 The setting in Prepare and *Authority*; T3 and the check ledger under `ci-lanes: all`; the Full gates row in `software.md` (`design.md#d-1-the-merge-setting-is-one-line-of-text-dec-9`, `design.md#d-3-ci-lanes-all-drops-t3-only-the-engines-merge-gate-must-follow`). **Accept:** every scenario of the `merge-policy` delta has its sentence in the skill; a repository that says nothing sees no change but the new command.
- [x] 1.6 The unattended rule in *Authority*; run `unattended-escalation.feature` by hand (`design.md#d-4-an-unattended-question-stops-the-stage-dec-10`). **Accept:** the note of that run is in `evidence/acceptance.md`.
- [x] 1.7 CHANGELOG, `make bundles`, `make skill-inventory`, `make validate` (`design.md#d-12-deltas-and-order`). **Accept:** all green.

## 2. A lighter review, restructured (closes #391, #392, #424, #385; re-shaped 2026-12-13, DEC-20)

- [ ] 2.1 Entry: `workflow-engine`'s task 4.1 is on `develop` and its merge gate leaves out the hand-over note (O-1); re-read the migrated file and `reviewError`; check the siblings as in 1.1; rewrite `tests/features/review-sets.feature` to the new sets before any build (`design.md#d-5-the-review-sets-dec-14-dec-16-to-dec-18`). **Accept:** one line in the PR body and the feature names no old set; otherwise the stage does not start.
- [ ] 2.2 Navigator, test-first: `LENSES` as the three ids with the D-14 map in the error, `epic_end`, a `small_stage` with 0 reviewers, the ceiling; the invariant test against `meaningfy-code-review`'s table (`design.md#d-5-the-review-sets-dec-14-dec-16-to-dec-18`, `design.md#invariants`). **Accept:** `make mods` green with the navigator rows of `plan-tables.md#t-2-tests-written-moved-or-rewritten`.
- [ ] 2.3 The `reviews` block and the `apply` criteria (`matrix` and `model-matrix.json` unchanged), worded for the merge policy (`design.md#d-5-the-review-sets-dec-14-dec-16-to-dec-18`). **Accept:** the file loads with no report; `plan-tables.md#t-5-the-review-sets` holds in the test.
- [ ] 2.4 `epic-delivery`: review sets by pointer, the lens-to-role rule (`team-and-briefs.md:17`) and one result line per lens from a grouped run (`team-and-briefs.md:57`), the small-stage count and PR line, the security-surface line on every stage, the tester's condition and its brief with the security checklist, the scoped epic-end input with its commands, the list of merged PRs in the hand-over note, the floor's issue, the option *fix every finding*, reviewer brief with the skip list (`design.md#d-5-the-review-sets-dec-14-dec-16-to-dec-18`, `design.md#d-7-the-floors-list-moves-to-one-follow-up-issue-dec-7`). **Accept:** no sentence of the skill names the old sets or repeats the file's table.
- [ ] 2.5 The one edit of `meaningfy-code-review` (three lenses, the four-step diff-driven procedure, cap, calibration), with `agents/code-reviewer.md` and its feature (`design.md#d-6-one-edit-of-meaningfy-code-review`). **Accept:** `make lint` green; refusal text and the D-14 answer equal in agent, feature and delta; the skill's body is smaller than before.
- [ ] 2.6 Live text that names a lens or an old set: the files of T-1 stage 2, `navigator.md` with the `head-runs` example, `trigger_probes.yaml`, `epic-delivery.feature` (`design.md#d-14-the-id-map-and-old-references-dec-14`, `design.md#d-3-ci-lanes-all-drops-t3-only-the-engines-merge-gate-must-follow`). **Accept:** a search for `\bL[1-5]\b` outside `openspec/changes/archive/`, old result lines and the CHANGELOG map finds only levels, not lenses, each listed in the PR body.
- [ ] 2.7 `session-retrospective`: the *Review cost* section, test-first (`design.md#d-15-the-review-cost-record-dec-19`). **Accept:** its row of `plan-tables.md#t-2-tests-written-moved-or-rewritten` is green.
- [ ] 2.8 CHANGELOG with **BREAKING** for the ids (with the D-14 map), the sets and the cap; `make bundles`, `make skill-inventory`, `make validate` (`design.md#d-12-deltas-and-order`). **Accept:** all green.
- [ ] 2.9 Run `review-sets.feature` and `review-report-cap.feature` by hand (`design.md#d-6-one-edit-of-meaningfy-code-review`). **Accept:** both reports are in `evidence/acceptance.md`.
- [ ] 2.10 At the start of stage 3, before anything is archived: run the *Review cost* report over stage 2's own sessions and write `evidence/review-cost.md` (`design.md#d-15-the-review-cost-record-dec-19`). **Accept:** the file holds runs, tokens and accepted findings per lens for stage 2.

## 3. Test control (closes #360, #363, #366, #367)

- [ ] 3.1 Entry: task 2.10 is done; `agent-runtime` stages 2 to 4 are on `develop`; read the merged schema and how it tells a builder from the lead; check the siblings as in 1.1 and where `evaluate-catalogue` stands (`design.md#d-10-builder-denials-use-agent-runtimes-mechanism-dec-5-dec-11`). **Accept:** one line in the PR body; a mechanism that cannot hold the list goes to the owner.
- [ ] 3.2 `no-poll-loops`: the three shapes, the message and the `hooks.yaml` text, test-first (`design.md#d-9-no-poll-loops-learns-three-tail-shapes-dec-5`). **Accept:** every example of `wait-hook.feature` is a test case; `make mods` green.
- [ ] 3.3 Builder denials as data in the merged mechanism (`design.md#d-10-builder-denials-use-agent-runtimes-mechanism-dec-5-dec-11`). **Accept:** each command of the list is denied for a builder and runs for the lead; `make test-changed` runs for both.
- [ ] 3.4 Seed order in Prepare, guards line in `builder-brief.md`, T1 wording, the three rules in `software.md` (`design.md#d-8-three-rules-in-test-strategy-beside-the-ladder`, `design.md#d-10-builder-denials-use-agent-runtimes-mechanism-dec-5-dec-11`). **Accept:** `tests/test_test_strategy.py` green; `guardrails` unchanged.
- [ ] 3.5 `project-setup`: the lane variables, `test-control.mk`, the flag, pins from the newest tag, ignore line (`design.md#d-11-the-queue-profile-is-one-optional-make-file-dec-4`). **Accept:** `make -n` output of every lane without the flag is the same as before the change; the scaffold probe is green.
- [ ] 3.6 The lane-check test template, and the `--test-queue` tests of `plan-tables.md#t-2-tests-written-moved-or-rewritten` (`design.md#d-11-the-queue-profile-is-one-optional-make-file-dec-4`). **Accept:** it fails on a lane without `loadgroup`; `project-setup` is within its budget with no new exception.
- [ ] 3.7 CHANGELOG, `make bundles`, `make skill-inventory`, `make validate` (`design.md#d-12-deltas-and-order`). **Accept:** all green.
- [ ] 3.8 Run by hand `test-queue-for-parallel-sessions.feature`, `builder-heavy-lanes.feature` and, with the owner's approval (O-2), `delivery-baseline.feature` (`design.md#d-13-baseline-and-success-measure`). **Accept:** results in `evidence/acceptance.md`; without approval, the baseline is recorded as not run.

## Docs stage and close

Plain lines, no checkbox. The acceptance demo, mandatory at LARGE. Docs: the user manual's delivery
and project-setup pages and `docs/environment/navigator.md`. Issue #360 closes last. Archive.

## Roadmap

1.1 → 1.2 → 1.3 → 1.4 → 1.5 → 1.6 → 1.7; after `workflow-engine` 4.1: 2.1 → 2.2 → 2.3 → 2.4 → 2.5 →
2.6 → 2.7 → 2.8 → 2.9; at stage 3's start 2.10; after `agent-runtime` stages 2 to 4: 3.1 → (3.2, 3.3, 3.4, 3.5 → 3.6) → 3.7 → 3.8.
Follow-up, not gated: read the DEC-8 measure on the next two delivered EPICs.

## Verification

`make validate`, `make validate-spine` and `npx --yes @fission-ai/openspec@1.4.1 validate delivery-economy --strict` are green at each stage's head, and T-3's eight rows have a result.
