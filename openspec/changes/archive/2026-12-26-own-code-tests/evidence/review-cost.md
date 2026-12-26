# Review cost

From `epic_report.py` over the digest of the last 3 days, run on 2026-12-26 before the archive, with
`evidence/acceptance.md` as evidence. Counts only. The digest did not know 10.4% of the transcript
lines, so every figure of the report is a lower bound.

The rows of `review-cost.tsv` for this EPIC:

| Stage | Role | Lens | Runs | Units | Cost | Findings | Accepted | Critical |
|---|---|---|---|---|---|---|---|---|
| 1 | checker | - | 1 | - | - | 2 | 2 | 2 |
| 1 | reviewer | correctness | 1 | - | - | 2 | 0 | 0 |
| 1 | reviewer | design | 1 | - | - | 2 | 0 | 0 |
| 2 | reviewer | correctness | 2 | - | - | 6 | 0 | 0 |
| 2 | reviewer | design | 2 | - | - | 4 | 0 | 0 |
| 3 | reviewer | correctness | 1 | - | - | 4 | 0 | 0 |
| 3 | reviewer | design | 1 | - | - | 7 | 0 | 0 |

Total: 9 runs, 27 findings, 2 accepted, 2 critical. Units and cost are not recorded for any of these
runs, so the cost is unknown, not zero. Recall: the report prints no figure for `correctness` or
`design`.

No `RECALL MISS`, `SKIP MISS`, `NO COUNT` or `NO COST` line names this EPIC (the one `RECALL MISS`
line the report prints belongs to `architecture-records-adoption`).
