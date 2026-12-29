# Review cost

From `epic_report.py` over the digest of the last 2 days, run on 2026-12-29 before the archive, with
`evidence/acceptance.md` as evidence. Counts only. The digest did not know 11.5% of the transcript
lines, so every figure is a lower bound; the cost is the report's estimate.

| Stage | Role | Lens | Risk | Runs | Units | Cost | Findings | Accepted | Critical |
|---|---|---|---|---|---|---|---|---|---|
| 1 | reviewer | correctness | - | 1 | 69755 | 0.20 | 1 | 0 | 0 |
| 1 | reviewer | design | - | 1 | 69755 | 0.20 | 0 | 0 | 0 |
| 2 | reviewer | correctness | - | 1 | 78987 | 0.22 | 1 | 1 | 0 |
| 2 | reviewer | design | - | 1 | 78987 | 0.22 | 0 | 0 | 0 |
| 3 | reviewer | correctness | - | 1 | 180025 | 0.48 | 6 | 6 | 0 |
| 3 | reviewer | design | - | 1 | 180025 | 0.48 | 0 | 0 | 0 |
| close | checker | - | - | 4 | 1160603 | 3.22 | 18 | 0 | 0 |
| close | reviewer | correctness | - | 1 | 83546 | 0.23 | 3 | 0 | 0 |
| close | reviewer | design | - | 1 | 83546 | 0.23 | 1 | 0 | 0 |

The six runs of the close have a `NO COUNT` line: the report matched them to no lead count, so read
their 0 under *Accepted* as unknown. D-27 and D-28 record what was accepted there.

`signals.txt` has no `RECALL MISS` or `SKIP MISS` line for this EPIC.
