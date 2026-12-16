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

## Re-gate after the DEC-13 amendment (2026-12-16)

Plan attack by `plan-attacker`, ten findings, all answered in the PLAN:

| # | Counterexample | Answer |
|---|---|---|
| 1 | A writer that never claims (an editor, plain git) | RISK-10, error row; census `DIRTY` |
| 2 | A refused bot planner is never retried | error row; RISK-10 |
| 3 | A resumed session gets a new pid; an idle session holds forever | "own" by pid or dead pid plus holder (D-11); RISK-9 |
| 4 | Another host or pid namespace | live until released, no takeover (D-11, error row) |
| 5 | The 2-hour fallback frees a long session's claim | dropped: no pid means live until released |
| 6 | Release, push and PR order not pinned | commit, push, release, open PR (D-11, 3.5, spec) |
| 7 | The title filter misses or over-matches | error row; a false match finds no shaped EPIC |
| 8 | The close-out ignores a live claim | D-4 refusal, INV-3, spec scenario, 3.1 |
| 9 | "Dirty" and the main checkout's claim undefined | `git status --porcelain`, ignored files excluded; `.git/claim` (D-11) |
| 10 | `orca-binding`'s claim | RISK-8; RISK-4 covers the rebase |

- run 1, 2026-12-16, 8.6/10, fail (`gate-runner`). Gaps: (1) I-5 not confirmed by the owner;
  (2) "own" let two live sessions with one holder string both write, and INV-5 lacked a test per
  path; (3) INV-3 silent on the claim, and the lead's claim blocked its own close-out; (4) error rows
  for claim I/O, `STALE-CLAIM` and `CLAIMED` in D-2, the reader unnamed; (5) no `@manual` home for the
  filter and the planner's refusal, and `epic-planning`'s description not stated as unchanged.
- run 2, 2026-12-16, 9.1/10, pass on the score, inline over those gaps only: (2) "own" means the
  caller's pid, or a dead pid under the caller's holder; INV-5 names a test per path, with holder
  collisions; (3) INV-3 and D-4 cover another session's claim, and the lead releases before the
  close-out; (4) four error rows, `STALE-CLAIM` in D-2, `CLAIMED` only with `--claims`, `read_claim`;
  (5) 5.3 holds the two scenarios and 3.5 states the description is unchanged. Gap (1) remains:
  I-5 was proposed in `inputs/qa.md`; the owner confirmed it on 2026-12-16, so item 10 passes.
  The owner also accepted D-11, the split with `orca-binding`, the title filter and RISK-8 to RISK-10.
  `design.md` is over budget, recorded in `.design-budget-exempt`.

Accepted gaps: none. Score after the owner's confirmation of I-5: 9.1/10, pass. Scenario sign-off:
`inputs/qa.md` round 3, and the scenarios added by this plan (census line, hook regeneration, same-day
back-merge) signed off by the owner on 2026-12-16 (`design.md#d-12`).
