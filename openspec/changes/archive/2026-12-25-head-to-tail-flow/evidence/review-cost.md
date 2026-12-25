# Review cost

From `epic_report.py` over the digest of the last 4 days, run on 2026-12-25 before the archive.
Counts only. The digest did not know 10.6% of the transcript lines, so units and cost are lower
bounds; `-` and a cost of 0.00 mean not measured.

| Stage | Role | Lens | Runs | Units | Cost | Findings | Accepted | Critical |
|---|---|---|---|---|---|---|---|---|
| 1 | checker | - | 1 | - | - | 0 | 0 | 0 |
| 2 | reviewer | correctness | 1 | 487762 | 1.07 | 3 | 0 | 0 |
| 2 | reviewer | design | 1 | 487762 | 1.07 | 4 | 3 | 3 |
| 2 | checker | - | 1 | 228690 | 0.50 | 0 | 0 | 0 |
| 3 | reviewer | correctness | 1 | 192453 | 0.45 | 3 | 0 | 0 |
| 3 | reviewer | design | 1 | 192453 | 0.45 | 2 | 0 | 0 |
| 3 | checker | - | 1 | 172586 | 0.41 | 0 | 0 | 0 |
| 4 | reviewer | correctness | 2 | 382446 | 0.96 | 9 | 6 | 1 |
| 4 | reviewer | design | 2 | 396641 | 0.99 | 6 | 2 | 0 |
| 4 | checker | - | 2 | 463103 | 1.16 | 8 | 4 | 4 |
| docs | reviewer | correctness | 1 | 95019 | 0.00 | 3 | 3 | 0 |
| docs | reviewer | design | 1 | 95019 | 0.00 | 2 | 2 | 0 |
| docs | checker | - | 1 | 92827 | 0.00 | 0 | 0 | 0 |

The epic: 16 runs, 3286763 units, cost 7.06, 40 findings, 20 accepted, 8 critical.
Recall: correctness 1.00 (1/1), design 1.00 (3/3). No `RECALL MISS` and no `SKIP MISS`.
