# Review cost

From `epic_report.py` over the digest of the last 2 days, run on 2026-12-29 before the archive, with
`evidence/acceptance.md` as evidence. The digest held only the sessions run in folders of this
repository. Counts only. It did not know 6.9% of the transcript lines, so every figure of runs,
units and cost is a lower bound; the cost is the report's estimate.

| Stage | Role | Lens | Risk | Runs | Units | Cost | Findings | Accepted | Critical |
|---|---|---|---|---|---|---|---|---|---|
| - | reviewer | correctness | risk | 1 | 161925 | 0.48 | 1 | 0 | 0 |
| 1 | checker | - | - | 1 | 242366 | 0.00 | 1 | 1 | 1 |
| 1 | reviewer | correctness | - | 1 | 379895 | 0.00 | 5 | 0 | 0 |
| 1 | reviewer | design | - | 1 | 270579 | 0.00 | 5 | 0 | 0 |
| 1 | reviewer | security | - | 1 | 358468 | 0.00 | 4 | 2 | 2 |
| 2 | checker | - | risk | 1 | 262866 | 0.76 | 0 | 0 | 0 |
| 2 | reviewer | correctness | risk | 1 | 417163 | 1.21 | 4 | 2 | 2 |
| 2 | reviewer | design | risk | 1 | 314312 | 0.91 | 5 | 1 | 1 |
| 2 | reviewer | security | risk | 1 | 304550 | 0.88 | 3 | 0 | 0 |
| 3 | checker | - | risk | 2 | 449291 | 0.00 | 1 | 0 | 0 |
| 3 | reviewer | correctness | risk | 1 | 496194 | 0.00 | 6 | 0 | 0 |
| 3 | reviewer | design | risk | 1 | 545879 | 0.00 | 8 | 0 | 0 |
| 3 | reviewer | security | risk | 1 | 341895 | 0.00 | 4 | 0 | 0 |
| 4 | checker | - | risk | 1 | 447502 | 1.33 | 2 | 0 | 0 |
| 4 | reviewer | correctness | risk | 1 | 583779 | 1.73 | 1 | 0 | 0 |
| 4 | reviewer | design | risk | 1 | 503506 | 1.49 | 11 | 0 | 0 |
| 4 | reviewer | security | risk | 1 | 678016 | 2.01 | 4 | 0 | 0 |
| 5 | checker | - | risk | 1 | 454040 | 1.33 | 1 | 0 | 0 |
| 5 | reviewer | correctness | risk | 2 | 1485182 | 4.36 | 5 | 0 | 0 |
| 5 | reviewer | design | risk | 1 | 535734 | 1.57 | 8 | 0 | 0 |
| 5 | reviewer | security | risk | 1 | 520141 | 1.53 | 7 | 0 | 0 |
| 6 | checker | - | risk | 1 | 291716 | 0.83 | 1 | 1 | 1 |
| 6 | reviewer | correctness | risk | 1 | 620933 | 1.77 | 7 | 0 | 0 |
| 6 | reviewer | design | risk | 1 | 612945 | 1.74 | 9 | 0 | 0 |
| 6 | reviewer | security | risk | 1 | 511196 | 1.45 | 5 | 0 | 0 |

A 0 under *Accepted* or *Critical* is unknown, not none, for stage 1 correctness, all of stages 3, 4 and 5,
the row without a stage, and the three reviewer rows of stage 6: the report did not match them, or not
fully, to a lead count (`NO COUNT`). For stage 4 correctness, #1185 records two runs: 9 findings with 6
accepted, and 1 with 0. Where the lead gave no critical count, *Critical* repeats *Accepted*, so the 1
for the checkers of stages 1 and 6 is not a recorded critical finding. The lead's own counts are the
`result:` lines in the texts of #1178, #1181, #1182, #1185, #1186 and #1187. The cost of stages 1 and 3
is unknown too (`NO COST`).
