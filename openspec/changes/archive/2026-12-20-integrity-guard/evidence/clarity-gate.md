# Clarity gate: integrity-guard

## EPIC readiness check (lightweight), 2026-12-19: pass

Problem stated (G2); appetite MEDIUM; DEC-1 to DEC-7 decided (Q-1 to Q-8 adopted by the lead for
the owner, 2026-12-19); no-gos present; parents on one line; success measures with input, baseline
and what must not reach them.

## Plan attack (inline, MEDIUM), 2026-12-19

| # | Counterexample | Fix |
|---|---|---|
| 1 | The builder edits `check_test_integrity.py` to exit 0; the tree's copy passes itself | The checker runs the base's copy (D-7) |
| 2 | A `conftest.py` hook deselects tests | `conftest.py` is a K6 file (D-2) |
| 3 | `src/pkg/test_utils.py` read as a test file | K1 to K3 only under `tests/` (D-2) |
| 4 | Local `develop` stale: findings on untouched files | Error-matrix row; `BASE=origin/develop` |
| 5 | A test keeps its asserts behind an early `return` | RISK-7, accepted: meaning is a no-go |

## Runs

- run 1, 2026-12-19, 9.0/10, pass (inline; MEDIUM). Actionability 9.3, specificity 8.8,
  consistency 9.0, structure 9.5, disambiguation 8.8, reference clarity 8.5. Invariants clause
  met (four rows, six kinds each, a test per path). Small gaps fixed after the run, no run 2:
  exit precedence on a read failure (D-1), the lift's source order (D-3), an anchorless pointer in
  the proposal.

Scenario sign-off: not asked (R-0033).
