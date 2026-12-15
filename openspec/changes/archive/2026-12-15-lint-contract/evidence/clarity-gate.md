# Clarity gate: lint-contract

Appetite MEDIUM: attack and both gate runs inline by the planner (P-0006). `design.md` 12,155 bytes
(budget 12,288).

- EPIC readiness check (lightweight), 2026-12-15, pass: problem stated with F-8's root cause, no-gos
  present, every key decision a `DEC-` (DEC-2 to DEC-11 by recommendation, owner away).
- Plan attack (inline), 2026-12-15, five counterexamples folded in: a contract check read the clock
  (moved to the runner, D-3); CI installs only PyYAML and pytest (D-1); `rglob` order differs by
  filesystem (JSON sort, D-3); a `lint`↔`checks` import cycle (lazy import, D-1); one fail tree proved
  one case while three probe tests move (`expect` list, D-5); a blocking `probe_coverage` would change
  the legacy snapshots (empty-registry snapshot run, D-2; registry source, D-1).
- run 1, 2026-12-15, 8.85/10, fail (item 10: the INV-1 test cell said "one fixture per path", which the
  one-fixture-per-check form cannot hold). Minor: `status` values undefined; advisory text header
  unspecified; INV-3 test did not fix the date; registry error said nothing about JSON.
- run 2, 2026-12-15, 9.3/10 on the five listed gaps (inline, gaps only), pass. Fixes: INV-1 names one
  planted row and `expect` per path in the two fail trees; `status` defined (D-3); advisory text header
  and line form (D-2); INV-3 fixes `REPO_LINT_DATE`; a registry error writes no JSON (D-1).

Scenario sign-off by the owner: skipped (R-0033); the scenarios are the spec delta's `#### Scenario:`
blocks.
Accepted gaps: none.
