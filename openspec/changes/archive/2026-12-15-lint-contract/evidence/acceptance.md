# Acceptance: lint-contract

- **Date:** 2026-12-15
- **Verdict:** accepted by the owner (reply "accept lint-contract" on the item).

## What was shown

- The acceptance report, `evidence/acceptance-report.md`: what was done in stages 1 and 2, the decisions to vet (DEC-2 to DEC-11, D-12 to D-14) and what stays open (issue 564).
- A smoke check against the EPIC's stated outcomes, not the mandated demo: `make lint` exits 0; the JSON has 55 checks; the three contract checks and `probe_coverage` pass, with 6 exempt skills listed; two runs with a fixed date gave byte-identical JSON; `make lint` took 2.9 s against the 5 s limit.
- No formal demo: the EPIC changes how maintainers write checks, not a user-facing use case.

## Left open

Issue 564 (leftovers D-12, helper reuse, malformed probes file, CHANGELOG wording).
