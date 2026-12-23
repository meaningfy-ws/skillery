# Review cost: commercial-portfolio

Counts only. `session-retrospective`'s digest of 2026-12-23 (21 days). The script warned of 8.9%
unknown transcript records, so the figures are lower bounds; `-` is not recorded.

| Stage | Role | Lens | Runs | Units | Cost | Findings | Accepted | Critical |
|---|---|---|---|---|---|---|---|---|
| 1 | checker | - | 1 | 75118 | 0.19 | 3 | 0 | 0 |
| 1 | reviewer | correctness | 2 | 105465 | 0.22 | 0 | 0 | 0 |
| 1 | reviewer | design | 2 | 196978 | 0.41 | 15 | 0 | 0 |
| 1 | reviewer | security | 2 | 105465 | 0.22 | 14 | 0 | 0 |
| 5 | checker | - | 1 | - | - | 2 | 1 | 1 |

Stages 2 to 4 left no result line the script could read: they are unmeasured, not free. The script
emitted no `RECALL MISS` or `SKIP MISS` for this EPIC. No stage remains for a miss to change.
