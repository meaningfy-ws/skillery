run 1, 2026-12-12, 8.6/10, fail (inline, by the author of the PLAN, as P-0006 sets for MEDIUM)
run 2, 2026-12-12, 9.1/10, pass (inline, gaps only, scored by the author of the fixes)
run 3, 2026-12-15, 9.0/10, pass (inline, on the DEC-9 amendment only: D-9, tasks 1.3 to 1.5 and the
Langfuse lines; scored by its author; the scores of runs 1 and 2 stand for the rest)

Run 3 gaps, left for the builder of task 1.3: the exact fields of an item and of a score follow
`tools/trigger_upload.py` and are fixed by the test; the Langfuse keys are open (task 1.4 waits for
them); the calibration approval ($1, 2 runs) exists, the 30-run amount does not.

INV-1 and INV-2 confirmed, and the scenarios in `specs/` signed off, by the owner, 2026-12-12. One
number changed after that sign-off: the one-line fix's report limit, 12 to 16 lines (G1).

run 3, 2026-12-12, 9.1/10, pass (inline, the change only: D-8, one requirement, one scenario; scored by
its author). Each D-8 row names its file and text, task 2.2 carries it, D-7 lists it as not measured,
and no case or run count moves. The owner has not signed off the new requirement and scenario.

## Found by the attack, before run 1

| Finding | Closed by |
|---|---|
| "Not the head commit" fails every stage with two tasks | D-3; EPIC proof point 3 |
| A MODIFIED delta would overwrite a sibling's at archive | D-2 |
| The Contract row calls a gap what the adversarial reader now covers | D-3 |
| Cases in a bundle's suite would change `evaluate-catalogue`'s run counts | D-5 |
| Text merged between its "before" and "after" spoils its comparison | D-6 |
| A removed line would leave its requirement in `specs/` | task 2.4 |

## Run 2: the gaps of run 1

| Gap | Closed by |
|---|---|
| G1 C-5 allowed 12 lines; the base and implementing fields alone take 14 | D-4, 16 lines; `specs/test-strategy` |
| G2 no statement of which lines each case can remove | D-7 |
| G3 the verdict rows overlapped for C-5, and "higher" had no size | D-7 |
| G4 "outside the evidence" in C-1 could be read two ways | D-4 |
| G5 sibling decisions cited without a link | D-1, anti-patterns |

| Criterion | Weight | Run 1 | Run 2 |
|---|---|---|---|
| Actionability | 0.25 | 8.5 | 9.0 |
| Specificity | 0.20 | 8.5 | 9.0 |
| Consistency | 0.15 | 9.0 | 9.5 |
| Structure | 0.15 | 9.0 | 9.0 |
| Disambiguation | 0.15 | 8.0 | 9.0 |
| Reference clarity | 0.10 | 8.5 | 9.0 |

Known limits: the author scored their own PLAN; both amounts are open, so tasks 1.3 and 2.1 cannot
start; nothing about agent behaviour has been measured yet.
