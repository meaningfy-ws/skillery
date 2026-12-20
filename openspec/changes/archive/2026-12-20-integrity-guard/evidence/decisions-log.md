# Decisions log: integrity-guard

## Shaping and planning

- 2026-12-19 · EPIC shaped as "PLAN now: no" · the brief's first round · superseded the same day.
- 2026-12-19 · PLAN now, deltas now · brief decisions 10 to 16 · Q-1 to Q-8 adopted as recommended.
- 2026-12-19 · tests in a new `tests/test_check_test_integrity.py`, not `tests/test_quality.py` (Q-7 named it) · that file is already 1,100+ lines; the proof is unchanged.
- 2026-12-19 · plan attack (inline): an edited guard passes itself; `conftest.py` can deselect tests; `test_*.py` outside `tests/`; a stale local `develop` · fixed in D-7 (base copy), D-2 (K6, K1 paths), error matrix; RISK-7 accepted (early `return`).

## Delivery decisions

2026-12-20 · D-1 · stage 1 tasks bundled as 1.1 and 1.2, 1.3 alone, 1.4 to 1.6, one worker after another · S and T are shared files, so no parallel builders; 1.3 is the riskiest task; undo: none needed
2026-12-20 · D-2 · tester runs in stage 1 · security surface: the script runs `git` and parses repository files; undo: none needed
2026-12-20 · D-3 · stage 1 review: reviewer critical=0 major=1 minor=11; tester critical=2 major=5 minor=5; two Critical accepted and fixed in one pass: non-UTF-8 files hid removed assertions (INV-1; design.md error-matrix row changed to "read by its PEP 263 coding, else latin-1; never skipped") and substring lift (INV-4, reviewer Major, tester Critical, the higher label rules); the rest rejected under the floor, listed in issue #757; undo: revert the fix commit 9d491a8
2026-12-20 · D-4 · checker pass, unmet=0 · the verifier read the fix diff, C1, C2 and tasks 1.1 to 1.6
2026-12-20 · D-5 · stage 2 tasks 2.1 to 2.4 bundled to one builder, no tester, review skipped · small stage, not the last build stage, no security surface; undo: none needed
2026-12-20 · D-6 · stage 2 checker pass, unmet=0 · the verifier read the stage diff (review skipped); the `integrity-guard` registry row changed from method to make, as design D-6 requires
2026-12-20 · D-7 · stage 3: the routing test that bans rule ids in skills exempts R-0033 · D-8 mandates 'R-0033' in epic-planning and bdd-gherkin and U keys on it; the narrowest change is one exemption in tests/test_rules_first_routing.py, not rewording the PLAN text; undo: remove the exemption
2026-12-20 · D-8 · stage 3 review (epic-end set): correctness critical=0 major=3 minor=3; design critical=0 major=1 minor=2; no Critical, so no fix pass; all findings rejected under the floor and listed in issue #757 · the live docs that still ask for sign-off are the stage's main gap; undo: none needed
2026-12-20 · D-9 · stage 3 checker pass, unmet=0 · the verifier read tasks 3.1 to 3.3, D-7, D-8 and the epic-shape scenarios
2026-12-20 · D-10 · close rejected by the owner: one sign-off rule measure fails · fix stage: spec delta errors and the five live pages from issue #757; undo: none needed
2026-12-20 · D-11 · docs stage: no docs owed · the EPIC changes no use case, architecture or installation, and no page lists the contents of `make check-all`; undo: write the pages and run the docs stage
