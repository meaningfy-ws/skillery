# Decisions log

## Shaping and planning

- 2026-12-24 · split: the owner chose four EPICs; this one holds the low-code path, the whole was HUGE.
- 2026-12-24 · deltas: written inline by the planner, not by a subagent (`epic-planning` step 6), because they restate DEC lines the planner holds.
- 2026-12-24 · roadmap: row `low-code-style` replaced by this EPIC, the lead's decision.
- 2026-12-24 · attack: ten counterexamples fixed; the Appsmith hand export is no longer a candidate, it cannot keep INV-2.
- 2026-12-24 · closing round · answered: nine recommendations accepted, all three instances are self-hosted community editions (`inputs/qa.md`).

## Delivery decisions

- 2026-12-24 · D-1 (task 1.1, lead): the baseline setup written in `measure.md`, reused by 5.4; the engineered run stops at 3 hours of wall-clock and is then recorded as capped (D-11 counts what exists at the stop). Undo: rerun both baselines under another setup before any `PS` file.
- 2026-12-24 · D-2 (tasks 1.5 and 1.6, lead): continue. All three platforms round-trip with candidate 1: the Result table of `roundtrip.md` and the wired check on B passed. Undo: stop the delivery before stage 2.
- 2026-12-24 · D-3 (task 1.1, lead): the plan's order "two baseline rows before any `skills/platform-realisation` file" is relaxed; stage 1 merges with the `low-code` row measured and the engineered row open (task 2.0). Both runs load only released v5.2.0 copies outside the branch (`/tmp/lcr-baseline/plugins/bundles` for `low-code`, `/tmp/claude-lcr-baseline/plugins/bundles` for engineered), so later files on the branch cannot change what they measure; the case file stays frozen. Undo: hold the later stages until the engineered row is in.
- 2026-12-24 · D-4 (delivery split, lead): parallel delivery with task branches into `feature/low-code-realisation`: 4.4 then 4.5 (one builder); 2.1 alone, then 4.2 beside it; then 2.2, 2.3, 2.4 in order (one builder, `services.py`) with 3.1, 3.2, 3.3 in parallel, at most three builders besides the baseline; then 2.5, 3.4, 4.1, 4.3, 5.1 to 5.3; 5.4 last. Task PRs of a later stage merge into the feature branch only after the earlier stage has merged into `develop`; each builder starting instances uses its own compose project name and ports. Undo: one builder, stages in order.
- 2026-12-24 · D-5 (review, lead): review of 1.2 to 1.6: 0 Critical, 7 warnings rejected under the floor, follow-up issue [973](https://github.com/meaningfy-ws/skillery/issues/973); W5 goes into task 2.3's brief, W6 into task 3.4's.
- 2026-12-24 · D-6 (task 4.5, lead): the four owner rows of `phases.tsv` name `platform-realisation` now, with one allow line in the owner test that task 4.1 deletes; 4.1 lands in the same stage 4 PR. Undo: restore the rows to `planned` and mark the test xfail.
- 2026-12-24 · D-7 (task 4.2, lead): the `platform.toml` template goes beyond D-2 on evidence from the trial: `internal_url` (the address platforms use for each other), and for Appsmith `user_env`, `key_env` and `workspace`. The briefs of tasks 2.x and 3.x carry it. Undo: remove those keys.
- 2026-12-24 · D-8 (stage 1 merge, lead): stage 1 merges with the engineered baseline row open as task 2.0 (D-3); `security surface: no` (test fixtures for disposable local instances, throwaway secrets from the environment); no tester (no production code).
