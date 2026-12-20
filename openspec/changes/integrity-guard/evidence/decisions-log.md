# Decisions log: integrity-guard

## Shaping and planning

- 2026-12-19 · EPIC shaped as "PLAN now: no" · the brief's first round · superseded the same day.
- 2026-12-19 · PLAN now, deltas now · brief decisions 10 to 16 · Q-1 to Q-8 adopted as recommended.
- 2026-12-19 · tests in a new `tests/test_check_test_integrity.py`, not `tests/test_quality.py` (Q-7 named it) · that file is already 1,100+ lines; the proof is unchanged.
- 2026-12-19 · plan attack (inline): an edited guard passes itself; `conftest.py` can deselect tests; `test_*.py` outside `tests/`; a stale local `develop` · fixed in D-7 (base copy), D-2 (K6, K1 paths), error matrix; RISK-7 accepted (early `return`).
