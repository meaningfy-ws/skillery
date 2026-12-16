# Clarity gate: branch-discipline

## EPIC readiness check (lightweight), 2026-12-16: pass

Problem stated (the 2026-12-16 cleanup); appetite LARGE; DEC-1 to DEC-12 decided; no-gos present;
golden-thread parents cited; scenarios signed off (`inputs/qa.md` round 3); invariants I-1 to I-4.

## Plan attack (inline, D-10), 2026-12-16

| # | Counterexample | Fix |
|---|---|---|
| 1 | A merge driver runs per file, before the other inputs are merged: the generator reads stale inputs | D-5: driver keeps the current side, a `pre-merge-commit` hook regenerates; limits named (RISK-5) |
| 2 | Rebase, cherry-pick and a GitHub merge run no hook: pages stale or conflicting | INV-4 example, freshness tests, DEC-10 regenerate step, local merge of `develop` |
| 3 | The close-out deletes a commit made after its check | INV-3 per-item recheck before each delete |
| 4 | `foo` and `foo-bar`: one id read as a task of the other | exact-match rule, error row, property in 2.2 |
| 5 | A hook that fetches stalls a bot session | 20-second timeout (D-7) |
| 6 | `git branch -d` refuses on a lagging local `develop` | own predicate, then `-D` (D-4) |
| 7 | Squash-merged branch reads as unique work | safe false alarm, RISK-6, error row |
| 8 | A branch pushed before its PR reads `ORPHAN` | accepted false alarm, noted in D-2 |
| 9 | Task 1.1 needs the owner's Orca setting and blocks stage 1 | 1.2 and 1.3 run first; RISK-7 |
| 10 | The hook needs the project's Python | `.venv/bin/python`, fallback `python3` (D-5) |

## Gate runs

Inline by the planner (D-10); the coordinator may re-run run 1 with `gate-runner`.

- run 1, 2026-12-16, 8.0/10, fail. Gaps: item 12, five tasks (2.4, 5.1, 5.2, 5.3, 5.5) without a
  `design.md#d-n` anchor; LARGE minimum of three worked examples, one found.
- run 2, 2026-12-16, 9.2/10, pass. Read only those gaps: anchors added to the five tasks; three worked
  examples in `design.md` (Algorithm). Item 10: INV-1 to INV-4 address all six kinds and name a test per
  path; the owner confirmed I-1 to I-4 (`inputs/qa.md`). `design.md` 15.5 KB of the 16 KB LARGE budget.

Accepted gaps: none. Scenario sign-off: `inputs/qa.md` round 3; the scenarios added by this plan
(census line, hook regeneration, same-day back-merge) await the owner (open question 2).
