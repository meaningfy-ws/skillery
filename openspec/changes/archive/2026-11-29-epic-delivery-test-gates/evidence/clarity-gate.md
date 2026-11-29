# Clarity gate — epic-delivery-test-gates

The PLAN pair `design.md` + `tasks.md`. Both runs inline, per P-0006 at SMALL. The EPIC readiness
check (lightweight) passed before the PLAN was derived: the problem is stated, the no-gos are
present, and every key decision has a `DEC-` id.

- run 1, 2026-11-29, 8.35/10, fail
- run 2, 2026-11-29, 9.2/10, pass

## Run 1

Weighted scores: actionability 8.5, specificity 8.5, consistency 9, structure 8, disambiguation
8.5, reference clarity 7.

The gaps:
- G1: tasks 1.3 to 1.8 cite D-ids and DEC-ids without a `design.md#d-n` link.
- G2: the anti-pattern rows don't say what to do instead, or why.
- G3: the error matrix has no fallback column.
- G4: tasks 1.3 to 1.5 have no acceptance criterion.
- G5: task 1.6's T1 row ("returns nothing to run, commits") is unclear.

## Run 2 (reads only G1 to G5)

- G1: closed. Every task cites `design.md#d-n` or `design.md#algorithm--approach`.
- G2: closed. Anti-patterns are a Don't / Do instead / Why table, with 4 rows (SMALL minimum 3).
- G3: closed. The error matrix has a Fallback column, with 9 rows (SMALL minimum 3).
- G4: closed. Every task has an acceptance criterion.
- G5: closed. The row reads "re-runs no test and commits".

Weighted scores: actionability 9.5, specificity 9, consistency 9, structure 9.5, disambiguation 9,
reference clarity 9, which gives 9.2.

After run 2, `design.md` was cut from 10,715 bytes to the SMALL budget of 8,192 (`make lint`,
`design_budget`). The rule text that repeated the spec deltas became pointers to them, which
improves single source. The decisions, the error rows and the tasks are unchanged, so there was no
re-gate (the gate runs at most twice).

No gap was accepted, so no `DEC-` was added.

Scenario sign-off: the developer signed off all 9 scenarios on 2026-11-29 ("Sign off").
These are `specs/epic-delivery/spec.md` (7) and `specs/test-strategy/spec.md` (2).
