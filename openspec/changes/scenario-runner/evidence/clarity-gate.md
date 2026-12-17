# Clarity gate: scenario-runner

- run 1, 2026-12-15, 8.4/10, fail (gate-runner, independent reader; item 10 invariants clause; gaps 1 to 7)
- run 2, 2026-12-15, 9.1/10, pass (epic-planner, inline, reading only gaps 1 to 7; R-0005)
- run 3, 2026-12-16, 8.5/10, fail (gate-runner, independent reader, on the re-shaped PLAN, DEC-21; 10 of 13 items; gaps 1 to 12)
- run 4, 2026-12-16, 9.1/10, pass (epic-planner, inline, reading only gaps 1 to 12 of run 3; R-0005)

## Run 2: the gaps

1. Invariant "none" cells: INV-2 update and replace, INV-3 bulk, INV-4 internal each name the reason
   and the test that holds it. Closed.
2. D-12 task numbers: 1.9 to 1.11 and 3.7 to 3.10 match `tasks.md`; the contents live only there. Closed.
3. DEC-14 and DEC-15 point to `design.md#d-2` and `#d-5`; the header says DEC-1 to DEC-15 in the
   EPIC, DEC-16 to DEC-20 in the design. Closed.
4. The `stopped` and login-expiry signals: OQ-6 in the design, OQ-9 in `tasks.md`, task 2.2 names
   them; until then a budget stop counts as `error`. Closed as an open question with an owner task.
5. `INSUFFICIENT`: `compare` only reports; `run --rerun` reruns `infra` runs up to `max_reruns`. Closed.
6. Links: the design header links DEC-n, X-n, SY-6, `evidence-scope` and RISK-n. Closed.
7. Budget: `design.md` is 15,997 bytes, under 16,384. Closed.

Remaining deduction: item 4's signals are deferred to the spike (OQ-6), not designed.

## Re-shape of 2026-12-16 (DEC-21 to DEC-29)

### Plan attack (plan-attacker, LARGE)

| Finding | Closed by |
|---|---|
| F1 the corrections edit `epic-delivery`, which `small-plan-one-task` covers | Corrections moved to stage 4, before any baseline (DEC-26) |
| F2, F3 the *before* build is unpinned; no reserve | One commit X, reverse diff, `git log` check (D-34); `A-3` reserve of 6 (OQ-11). The "merge commit" claim was false: `6c68f77a` has one parent |
| F4 the keep work is over three files | Split into 4.3 and 4.4 |
| F5 a kept `work/` may hold the login via `.git` | Copied without `.git`, copy scanned (D-33, INV-6, RISK-15) |
| F6 spent is undefined for plugin eval | `costUsd` + `judgeCostUsd` (D-34, RISK-14) |
| F7 the deferred changes keep stale tasks | Deferral notes and todos in each folder |
| F8 tasks carry two behaviours | Split into 4.6, 4.7 and 6.6 to 6.9 |
| F9 baselines may count the spike's 0.0 runs | Excluded; one rerun pool; at most two kept runs (Example 1) |
| F10 the hypotheses miss early stops and the agent type | H4, H5 (D-33) |
| F11 a CLI update between sides | CLI pinned in `A-3`'s line; error-matrix row |
| F12 a task waiting on the owner holds the stage open | D-n "skipped, OQ-n open" (error matrix) |

### Run 4: the gaps of run 3

1. Item 12, task anchors: 4.5 to 4.8 and 6.x cite `design.md#d-35` or `#d-34`. Closed.
2. Item 12, ES ids: each is a link to `../evidence-scope/design.md#d-n`, and the header states the form. Closed.
3. Item 12, D-15 to D-31: anchored `#d-n` in `delivery-decisions.md`; D-19, D-22, D-26, D-28 linked. Closed.
4. Item 5, 4.5 to 4.7: the exact text to write is quoted in `tasks.md`; it wins over the frozen ES design. Closed.
5. Item 3, A-2 figures: only in `design.md` Example 1; 5.1 and 5.3 point there; Context shortened. Closed.
6. 5.1 and 5.2: run numbers from Example 1; "confirmed" = `ok` and `score: 1.0`; "cut" defined, with its `affected` effect. Closed.
7. D-34: one call = one side, 15 runs; F = the ten files, listed in 6.2; the mismatch D-n names each other commit and closes 6.3 and 6.4 "skipped". Closed.
8. OQ-11 ratio: RISK-14 says "over twice", OQ-11 states 2.3×; several failures rerun each from the reserve while it lasts. Closed.
9. D-35 undo: the revert of the removal commit; case, file, spec table under 6.5. Closed.
10. 4.8: the checker is `verifier` (`checker.feature` does not exist); scenario titles named; 5.4 names its feature, 5.5 is a probe. Closed.
11. Item 2, numbering: an index line in the design header. Closed.
12. Impact: 4.5 to 4.8 touch no code symbol, stated; the stale index is in the header. Closed.

Remaining deduction: `design.md` sits at 16,250 of 16,384 bytes, so a later D-n must move text out
(the precedent is D-24); the impact lines of 4.2 to 4.4 are a text search until the re-index.

## Scenario sign-off

Skipped under R-0033; recorded in `inputs/qa.md` and `tasks.md` OQ-8.
