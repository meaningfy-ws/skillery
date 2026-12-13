> Derives from: EPIC `review-restructure` ([`proposal.md`](proposal.md)), DEC-1 to DEC-9; design in [`design.md`](design.md), tables in [`plan-tables.md`](plan-tables.md).

## 1. Stage 1: the review-cost record

- [x] 1.1 Stage start: `workflow-engine` is archived; re-read `epic_report.py`, the living `session-retrospective` spec and the result-line block of `team-and-briefs.md`; `git grep` the files of T-1 for a sibling's edit (`design.md#d-1-two-stages-the-record-first`, RISK-9). **Accept:** one line in the PR body naming what was re-read and any sibling edit; otherwise the stage does not start.
- [x] 1.2 `session_digest.py`'s `RESULT_RE` and `epic_report.py`, test-first: agent id, units and cost on worker rounds, shared over a grouped run's lens rows; `critical=`; the `risk` flag from the mark's line text; `role=late` rounds keyed on their source; old ids in the new ids; `--evidence` with the twin rule, fences and the archive prefix; `review-cost.tsv`; recall; the `REVIEW COST` block, `RECALL MISS` and `SKIP MISS` lines; the warnings of T-6 (`design.md#d-5-the-review-cost-record-dec-8`). **Accept:** the `test_session_retrospective.py` row of `plan-tables.md#t-2-tests-written-moved-or-rewritten` is green; the `session-retrospective` delta's scenarios each have a test.
- [x] 1.3 Text: `session-retrospective` `SKILL.md` gains *Review cost* (the command with `--evidence`, the copy into `evidence/review-cost.md`, counts only, what a `RECALL MISS` or `SKIP MISS` asks of the lead per `design.md#d-6-what-a-recall-miss-does-dec-8`); the result-line block of `team-and-briefs.md` gains `critical=`, `role=late` and evidence files, keeping today's lens example (`design.md#d-5-the-review-cost-record-dec-8`). **Accept:** `make lint` green; the block equals the delta's code block except the lens example.
- [x] 1.4 CHANGELOG line for the installer; `make bundles`, `make skill-inventory`, `make validate` (`plan-tables.md#t-1-files-per-stage`, `design.md#d-1-two-stages-the-record-first`). **Accept:** all green.

## 2. Stage 2: the review restructured

- [x] 2.1 Stage start: re-read the migrated workflow file, `reviewError`, `io.ts` and the files of T-1; rewrite `tests/features/review-sets.feature` to the new sets, the Markdown count included, before any build (`design.md#d-3-the-review-sets-dec-2-dec-4-to-dec-6`). **Accept:** one line in the PR body; the feature names no old set.
- [x] 2.2 Navigator, test-first: `LENSES` as the three ids with the D-4 map in the error; `epic_end`; `small_stage` with 0 reviewers and `exclude`; `smallAdded` in the plan signal and the state (`io.ts`, `lib/state.ts`, the caller); the ceiling; the INV-1 test (`design.md#d-2-the-small-stage-count-is-data-read-by-the-lead-and-the-navigator-alike-dec-4`, `design.md#d-3-the-review-sets-dec-2-dec-4-to-dec-6`, `design.md#invariants`). **Accept:** `make mods` green with the navigator rows of T-2.
- [x] 2.3 The `reviews` block and the `apply` criteria per `plan-tables.md#t-4-the-review-sets` (`matrix` and `role-inventory.json` unchanged). **Accept:** the file loads with no report; T-4 holds in the test.
- [x] 2.4 `epic-delivery`: review sets by pointer; the lens-to-role rule (`team-and-briefs.md:17`) and one result line per lens from a grouped run, with the lens example renamed; the count by pointer to `small_stage.exclude` with its command, and the PR line; the security-surface line on every stage; the tester's condition and its brief with the security checklist; the scoped epic-end input with its commands; the list of merged PRs in the hand-over note; the floor's issue; the option *fix every finding* with `critical=`; the reviewer brief's skip list (`design.md#d-3-the-review-sets-dec-2-dec-4-to-dec-6`, `design.md#d-9-the-floors-list-and-the-option-dec-7`). **Accept:** no sentence of the skill names an old set, a counted folder or repeats the file's table.
- [x] 2.5 The one edit of `meaningfy-code-review` (three lenses, the four-step procedure, cap, calibration, three-run deep review, five single lenses refused), with `agents/code-reviewer.md` and its feature (`design.md#d-7-one-edit-of-meaningfy-code-review-dec-3-dec-7`). **Accept:** `make lint` green; refusal text and the D-4 answer equal in agent, feature and delta; the skill's body is smaller than before.
- [x] 2.6 `stage-check`: *Read* adds the PR body; the security-surface item and the late-line item, with `agents/checker.feature` (`design.md#d-8-the-checkers-security-item-dec-6`). **Accept:** `make lint` green; the feature has both unmet cases of the `epic-delivery` delta.
- [x] 2.7 Live text that names a lens or an old set: the lens-mention files of T-1, `navigator.md` with the `head-runs` example, `trigger_probes.yaml`, `epic-delivery.feature` (`design.md#d-4-the-id-map-and-old-references-dec-2`). **Accept:** a search for `\bL[1-5]\b` outside `openspec/changes/archive/`, old result lines and the CHANGELOG map finds only levels, each listed in the PR body.
- [x] 2.8 CHANGELOG with **BREAKING** for the ids (with the D-4 map), the sets, the count and the cap; `make bundles`, `make skill-inventory`, `make validate` (`design.md#d-4-the-id-map-and-old-references-dec-2`, `plan-tables.md#t-1-files-per-stage`). **Accept:** all green.
- [x] 2.9 Run `review-sets.feature`, `review-report-cap.feature` and the checker's security case by hand (`plan-tables.md#t-3-proof-of-the-scenarios`). **Accept:** the three reports are in `evidence/acceptance.md`.
- [x] 2.10 Retire the planning step that asks the developer to sign off scenarios, in the text that task 2.4 edits: `epic-delivery` `SKILL.md` (the developer's decisions), `references/stage-loop.md` (the sign-off row) and `references/verification-validation.md` (*Provisional steps*); the other places are listed in `inputs/retire-scenario-sign-off-seed.md`. Rule R-0033 already stops the step; the text catches up. Added after the clarity gate; re-check this scope at the stage start. **Accept:** no sentence of those three files asks the developer to sign off scenarios; `make lint` green.

## 3. Close

- [ ] 3.1 Before the archive: a fresh digest outside the repository over this EPIC's sessions, then `epic_report.py --evidence` with this change's evidence files; copy its rows into `evidence/review-cost.md`, and act on any `RECALL MISS` or `SKIP MISS` (`design.md#d-5-the-review-cost-record-dec-8`, `design.md#d-6-what-a-recall-miss-does-dec-8`). **Accept:** the file holds runs, units, cost, findings, accepted, critical and recall per lens for both stages, counts only.
- [ ] 3.2 Archive through `spec-stewardship`, after 3.1 (`design.md#d-1-two-stages-the-record-first`). **Accept:** `openspec validate` and `make validate-spine` green after the archive.
- [ ] 3.3 The follow-up issue, filed only on the owner's yes: the sign-off text of the other owners (DD-5), report-cap scenario 3's wording (DD-10), the findings under the floor (DD-11, DD-12); link it under `## Delivery decisions` (D-9). **Accept:** the issue linked, or the owner's no recorded.

## Roadmap

- [x] 1.1 · [x] 1.2 · [x] 1.3 · [x] 1.4
- [x] 2.1 · [x] 2.2 · [x] 2.3 · [x] 2.4 · [x] 2.5 · [x] 2.6 · [x] 2.7 · [x] 2.8 · [x] 2.9 · [x] 2.10
- [ ] 3.1 · [ ] 3.2 · [ ] 3.3

## Verification

`make validate` green at each stage; the scenarios of T-3 by their proofs; the clarity gate ≥ 9/10 in `evidence/clarity-gate.md`.
