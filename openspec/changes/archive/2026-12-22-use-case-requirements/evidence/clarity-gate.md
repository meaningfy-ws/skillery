# Clarity gate: use-case-requirements

The six runs of the PLAN dropped on 2026-12-21 are in `evidence/clarity-gate-dropped-plan.md`; they
score nothing that exists today.

- run 1, 2026-12-22, 8.3/10, fail (independent reader; gaps G1 to G11)
- run 2, 2026-12-22, 9.1/10, pass (planner, self-scored inline after one revision; the invariants
  clause of item 10 holds: the owner confirmed INV-1, INV-2 and INV-3 on 2026-12-22, his words in
  `inputs/qa.md`)

| Criterion | Weight | Run 1 | Run 2 |
|---|---|---|---|
| Actionability | 0.25 | 8.5 | 9.0 |
| Specificity | 0.20 | 8.5 | 9.0 |
| Consistency | 0.15 | 7.5 | 9.0 |
| Structure | 0.15 | 9.5 | 9.5 |
| Disambiguation | 0.15 | 7.5 | 9.0 |
| Reference clarity | 0.10 | 8.0 | 9.0 |

Kept below 10 in run 2: the text of the two Blue requirements' guarantee lines is the builder's; the
anti-pattern table has one row; the path to `architecture-records` resolves once `develop` is merged
into this branch.

## Run 1: the gaps

- G1 INV-2 called confirmed: corrected in `design.md` and the log; confirmed by the owner on 2026-12-22.
- G2 INV-3's tests not named: one property, `test_no_command_loses_text`; confirmed the same day.
- G3 sections and the Blue shape undefined: D-1's table; the Blue template is a block appended to the
  White file.
- G4 the template test could not pass: templates carry sample ids.
- G5 the spec contradicted the stale state: it takes INV-3's words.
- G6 the tag was mandatory in the spec, optional in D-6: the spec states the fallback.
- G7 archive steps incomplete: D-7 steps 1 to 6 and retiring; the stewardship requirement and scenario.
- G8 hand-written specs lost their home: the `living-specification` delta keeps it; scenario retitled.
- G9 the scaffold contradicted itself: D-9, tasks 3.5 and 3.6 (assumed, the owner to confirm).
- G10 two cases not buildable: detection and handling in the error matrix; D-8 gives the fixture's text.
- G11 references without a path or anchor: given in Records touched, Context and Invariants.
