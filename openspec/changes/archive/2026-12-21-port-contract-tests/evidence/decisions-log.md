# Decisions log: port-contract-tests

## Shaping and planning

2026-12-19 · DEC-1 to DEC-5, DEC-7, DEC-9 · recommendations adopted · brief decision 15
2026-12-19 · DEC-7 · `CC-LSP` cell moved to the EPIC that lands its check · brief decision 16
2026-12-19 · DEC-10, DEC-11 · added; `testing-setup.md` edit dropped for the script's `--help` · brief decisions 10, 11, 14
2026-12-19 · PLAN · derived, spec delta written, gated 9.1 · "PLAN now: no" overridden by brief decision 14

## Delivery decisions

2026-12-21 · D-1 · stage 1 review (PR #799): 0 Critical, 3 Major and 4 Minor found; all rejected under the floor and listed in follow-up issue #801 · lead recommendation
2026-12-21 · D-2 · rule 5 as built differs from D-5's block: "Checked by" names make `check-port-contracts` (the target the catalogue parser accepts) and "one shared suite" reads "shared suite"; the file is still 1 byte smaller (DEC-10) · lead recommendation
2026-12-21 · D-3 · stage 2 merges under merge-on: local-gates, CI not waited for · rule P-0009
2026-12-21 · D-4 · stage 2 review (PR #803): 0 Critical, 4 Minor; all rejected under the floor and added to follow-up issue #801 · lead recommendation
2026-12-21 · D-5 · close PR #805 accepted · owner standing instruction 2026-12-20 ("accept all"); every criterion pass
2026-12-21 · D-6 · docs stage: no docs owed (evidence/docs-owed.md); the builder already updated the pages its tasks changed · lead recommendation
