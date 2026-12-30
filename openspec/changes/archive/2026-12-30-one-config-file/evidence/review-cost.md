# Review cost

From `epic_report.py` over the digest of the last 2 days, run on 2026-12-30 before the archive, with
`evidence/acceptance.md` as evidence. Counts only. It did not know 11.0% of the transcript lines, so
every figure of runs, units and cost is a lower bound; the cost is the report's estimate, and `-` in
those columns is unknown, not none.

| Stage | Role | Lens | Risk | Runs | Units | Cost | Findings | Accepted | Critical |
|---|---|---|---|---|---|---|---|---|---|
| - | reviewer | correctness | - | 1 | 133434 | 0.42 | 3 | 0 | 0 |
| - | reviewer | design | - | 1 | 133434 | 0.42 | 2 | 0 | 0 |
| 1 | checker | - | - | 1 | 599762 | 1.65 | 1 | 1 | 1 |
| 1 | reviewer | correctness | - | 1 | 269490 | 0.74 | 12 | 0 | 0 |
| 1 | reviewer | design | - | 1 | 269490 | 0.74 | 1 | 0 | 0 |
| 1 | tester | - | - | 1 | 302116 | 0.83 | 4 | 0 | 0 |
| 2 | checker | - | - | 1 | - | - | 2 | 2 | 2 |
| docs | checker | - | - | 1 | - | - | 0 | 0 | 0 |
| docs | reviewer | correctness | - | 1 | - | - | 4 | 4 | 0 |
| docs | reviewer | design | - | 1 | - | - | 1 | 0 | 0 |

The report matched the rows without a stage, and the reviewers and the tester of stage 1, to no lead
count (`NO COUNT`): their 0 under *Accepted* and *Critical* is unknown. The lead's own counts are the
`result:` lines in the texts of #1192, #1193 and #1196: in stage 1, 7 of 12 correctness findings, 0 of 1
design finding and 3 of 4 tester findings were accepted; in stage 2, 4 of 8 and 2 of 5. The report holds
no reviewer row for stage 2. Where the lead gave no critical count, *Critical* repeats *Accepted*, so
the 1 and the 2 of the checkers are not recorded critical findings. No `RECALL MISS` and no `SKIP MISS`.
