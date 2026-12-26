# Review cost

From `epic_report.py` over the digest of the last 3 days, run on 2026-12-26 before the archive, with
`evidence/acceptance.md` as evidence. Counts only. The digest did not know 10.3% of the transcript
lines, so every figure of the report is a lower bound.

The rows of `review-cost.tsv` for this EPIC:

| Stage | Role | Lens | Runs | Units | Cost | Findings | Accepted | Critical |
|---|---|---|---|---|---|---|---|---|
| 2 | checker | - | 1 | - | - | 2 | 2 | 2 |
| 2 | reviewer | correctness | 1 | - | - | 5 | 0 | 0 |
| 2 | reviewer | design | 1 | - | - | 2 | 0 | 0 |
| 2 | tester | - | 1 | - | - | 5 | 0 | 0 |
| 3 | checker | - | 1 | - | - | 0 | 0 | 0 |
| 3 | reviewer | correctness | 2 | - | - | 14 | 1 | 1 |
| 3 | reviewer | design | 2 | - | - | 12 | 1 | 1 |

Total: 9 runs, 40 findings, 4 accepted, 4 critical. Units and cost are not recorded for any of these
runs, so the cost is unknown, not zero. Recall: `correctness` 1.00 (1 of 1), `design` 1.00 (1 of 1).

Stage 1 has no row: the report matched no result line of its review to this EPIC, so that stage is
unmeasured, not free. Its one review is known from the log only (`decisions-log.md`, D-1: 0 Critical,
2 Important, 1 Minor).

No `RECALL MISS`, `SKIP MISS`, `NO COUNT` or `NO COST` line names this EPIC (the three `RECALL MISS`
lines the report prints belong to `architecture-records-adoption` and `oversized-modules`).
