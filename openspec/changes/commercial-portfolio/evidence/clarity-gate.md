run 1, 2026-12-05, 8.5/10, fail
run 2, 2026-12-05, 9.2/10, pass

## The PLAN as revised for the remaining stages (2026-12-22)

run 1, 2026-12-22, 8.2/10, fail

- Independent reader, 11 gaps; no fail-regardless clause tripped. The plan attack of the same day
  added nine findings, most of them on the same places.
- Revised once: the price source corrected in every file found that still gave another one (3.7,
  3.9, 3.10); the ladder delta narrowed (D-6); 4.1 with required passes, a stop and a record rule
  (D-9); the placeholders moved by a task (4.5); a failure case and a CHANGELOG line (3.11); a delta
  for `sales-pipeline-custodianship`. Finding by finding: `evidence/decisions-log.md`, 2026-12-22.
- A second independent read of the revised text found 7 remaining gaps and gave no score; all were
  fixed before run 2 (decisions log, "PLAN after the second independent read").

run 2, 2026-12-22, 9.1/10, pass

- Scored inline by the planner who wrote the revision, against `clarity-gate-checklist.md`, so it is
  not an independent score.

| Criterion | Weight | Score | What keeps it from 10 |
|---|---|---|---|
| Actionability | 0.25 | 9.5 | 4.3 depends on what 4.1 and 4.2 show |
| Specificity | 0.20 | 9.5 | 3.6 gives words, not a full replacement sentence |
| Consistency | 0.15 | 9.0 | closed risks and delivered decisions still take space in the design |
| Structure | 0.15 | 9.0 | the replacement texts are in an input file, one step away from the tasks |
| Disambiguation | 0.15 | 9.0 | the scope of 3.7 to 3.12, and the narrowed ladder delta, rest on assumed owner answers |
| Reference clarity | 0.10 | 8.0 | references name a path and a heading or an id, not a `file.md#anchor` |

- Weighted sum 9.13. Item 10: every invariant has a kind, a home, all six write paths and a test,
  and none is proposed, so its fail-regardless clause does not trip. *Kind* and *Home* were missing
  until this revision; neither independent read had raised it.
- Found and fixed while scoring: the coach's "gates everything downstream" contradicts the no-gate
  requirement (3.8, passage 27); D-9 said a missing term stops the draft, where the protocol asks.
- Re-checked by the planner the same day, after the owner cut 4.5 and D-13: the score holds, no
  criterion moves. One assumed answer less; Disambiguation stays at 9.0, as the others remain. Run
  1's gap G6 (the placeholders) stays closed: OT-1 to OT-11 list each one, and RISK-10 keeps the
  change out of the archive until they are done.
