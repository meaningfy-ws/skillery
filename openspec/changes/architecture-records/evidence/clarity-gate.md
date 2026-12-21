# Clarity gate: architecture-records

## The PLAN before the 2026-12-21 revision (history)

These runs, the plan attack and the run 1 gaps below describe the PLAN as it stood before the
owner's ruling of 2026-12-21 (`evidence/decisions-log.md`); names such as `code-reviewer.feature`,
the design-lens task 4.2 and R-0033 belong to it.

- run 1, 2026-12-20, 8.9/10, fail (`gate-runner`, independent reader; gaps 1 to 7)
- run 2, 2026-12-20, 9.1/10, pass (epic-planner, reading only gaps 1 to 7)
- After run 2, 2026-12-20: `design.md` D-3 (F11b), `tasks.md` task 4.3 and Roadmap, and `proposal.md` What Changes (F10) changed for the cross-check (`evidence/decisions-log.md`); no new gate run was made.
- After run 2, 2026-12-20: the PLAN was revised on the round 2 decisions R-A to R-E (`evidence/decisions-log.md`); an independent gate run follows, no score is claimed here.
- run 3, 2026-12-20, 8.7/10, fail (`gate-runner`, independent reader, 10 gaps, `/tmp/claude-1000/single-source-gate-3.md`).
  Fixed all ten: D-3 types, value sets and header order (1, 2); two error-matrix rows (3); round tags
  dropped from the proposal (4); D-11 and D-12 cut to what they add (5); 4.1 and 4.3 name the phrases
  and the offset (6); D-4 `row <n>` for a cell-count line (7); D-1 field `?` (8); RISK-8 reworded (9);
  `small <n>` unit in the tasks header (10). Left: rule id R-0033 below is not found under
  `docs/rules/` (only `P-` ids there); kept as written, the main session to resolve.
- run 4, 2026-12-20, 9.0/10, pass (epic-planner, inline after revision): actionability 9,
  specificity 9, consistency 9, structure 9, disambiguation 9, reference clarity 8.5.
- run 5, 2026-12-20, 8.9/10, fail (independent reader, 4 gaps). Fixed: 1.1 names DR-2 `shapes`
  ADR-0001 and each row's `confirmation_strength`, 2.3 removes ADR-0001's row (1); 3.1 states the
  descriptor's two lines from `docs/antora.yml.tmpl` (2); 2.2 tests the header and non-UTF-8 rows
  (3); the design-lens scenario names `make check-records` or a test row (4).
- run 6, 2026-12-20, 9.1/10, pass (epic-planner, inline, reading only run 5's gaps).

Scenario sign-off: skipped by the owner's standing rule R-0033 (scenarios are not signed off by the
owner).

### Plan attack (`plan-attacker`, before run 1)

1. The moved index page kept ROOT-relative `xref:requirements/`. Fixed: D-8, task 3.3 Done when.
2. The `tiers.tsv` row lacked its concept field. Fixed: task 3.7 names all seven fields.
3. The present-needs-a-reader rule had no schema task. Fixed: D-3's two class rules, task 1.1.
4. The shipped tables' reader and date were unstated. Fixed: D-7, rendered `<<YEAR>>` date, 3.2
   checks a rendered scaffold.
5. ADR-0001 kept a status table against "prose only". Fixed: D-3, task 3.3 removes it.
6. Three scenarios had no proof (wrong-kind relation, start paths, design lens). Fixed: task 2.1
   case, task 3.6 Done when, task 4.2 scenario in `code-reviewer.feature`.
7. Message text tied tests to one LinkML version; module-level skip hid the exit-2 test. Fixed: D-9
   asserts table, record, field and exit code; per-test skips.
8. `test_one_schema_file` would see worktree copies. Fixed: INV-5 uses `git ls-files`.
9. Relation columns and a byte-order mark were unspecified. Fixed: D-2 constants, D-1 `utf-8-sig`,
   algorithm step 4 skips cells that failed their pattern.
10. Stale `QUALITY_VERSION` pin. Answered: a release pins its own version; trade-off line in design.
11. Task 4.2 measured no budget. Fixed: named offset and Done when.
12. The `choose-tier` scenario skip was unexplained. Fixed: task 5.1 names its source.
Surplus dropped: none (the 3.7 test stays at run 1's request, since it also asserts the target).

### Run 1: the gaps

1. `tests/ownership.yaml` in What Changes with no task. Fixed: dropped from the proposal (YAGNI).
2. The Script-versus-Standard scenario had no test-first step. Fixed: task 3.7.
3. DR-9 and the `C-1` case named no fixture row. Fixed: DR-9 appended, DR-2 for `C-1`.
4. `test_planned_without_change_fails` was in no task. Fixed: task 2.1.
5. Task 4.2's "a few bytes" against DEC-11. Fixed: the cut is named, total not above its start.
6. References without anchors. Fixed: `proposal.md#key-decisions`, `#risks`, `#success-measure`,
   the spike's form R section.
7. A future-state "may move" in DEC-1 and an unlinked `make check-architecture`. Fixed: clause
   deleted; the scenario says "a check the project already runs".

Remaining deduction (run 2): INV-1 covers its write paths with one property over the file state.

## The revised PLAN (2026-12-21)

Runs by independent readers on the PLAN as revised on the owner's ruling of 2026-12-21; each fail
was followed by a revision, logged in `evidence/decisions-log.md` under its run.

- run 1, 2026-12-21, 8.7/10, fail (independent reader, 10 gaps); revised (decisions log, "Revision after gate run 1 of the revised PLAN, 8.7").
- run 2, 2026-12-21, 8.9/10, fail (independent reader, 11 gaps; one invariants cell tripped item 10's fail-regardless clause); revised ("Revision after gate run 2 of the revised PLAN, 8.9").
- run 3, 2026-12-21, 8.9/10, fail (independent reader, 5 gaps; no fail-regardless clause tripped); revised ("Revision after gate run 3 of the revised PLAN, 8.9").

Owner's word (clarity-gate checklist, reading the score: 8.8 to under 9): 2026-12-21: the owner
accepted the PLAN at 8.9/10 (run 3); the five gaps of run 3 were fixed afterwards and not
re-scored. No run 4 was made.
