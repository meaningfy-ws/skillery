# Review cost: development-styles

Counts only. `session-retrospective`'s digest of 2026-12-24 (3 days). The digest warned of unknown
transcript records (10.8% of lines), so units and cost are lower bounds. `-` is not recorded.

| Stage | Role | Lens | Risk | Runs | Units | Cost | Findings | Accepted | Critical |
|---|---|---|---|---|---|---|---|---|---|
| 1 | reviewer | correctness | - | 1 | 88401 | 0.12 | 4 | 0 | 0 |
| 1 | reviewer | design | - | 1 | 88401 | 0.12 | 3 | 1 | 1 |
| 1 | checker | - | - | 1 | 118818 | 0.16 | 0 | 0 | 0 |
| 2 | reviewer | correctness | risk | 1 | 92091 | 0.12 | 3 | 0 | 0 |
| 2 | reviewer | design | risk | 1 | 92091 | 0.12 | 1 | 0 | 0 |
| 2 | tester | - | risk | 2 | 337981 | 0.46 | 18 | 0 | 0 |
| 2 | checker | - | risk | 1 | 181335 | 0.25 | 1 | 1 | 1 |
| 3 | reviewer | correctness | - | 1 | - | - | 5 | 0 | 0 |
| 3 | reviewer | design | - | 1 | - | - | 3 | 0 | 0 |
| 3 | checker | - | - | 1 | - | - | 2 | 2 | 2 |

In all: 11 runs, 40 findings, 4 accepted. Recall: design 1.00 (1/1), correctness not measured. No
`RECALL MISS` or `SKIP MISS` for this EPIC. No after-merge find.
