# Review cost

From `epic_report.py` over the digest of the last 6 days, run on 2026-12-27 before the archive, with
`evidence/acceptance.md` as evidence. Counts only. The digest did not know 10.5% of the transcript
lines, so every figure of the report is a lower bound.

The rows of `review-cost.tsv` for this EPIC (`-` in Units and Cost: not recorded; the cost is the
report's estimate):

| Stage | Role | Lens | Risk | Runs | Units | Cost | Findings | Accepted | Critical |
|---|---|---|---|---|---|---|---|---|---|
| 1 | reviewer | correctness | - | 1 | - | - | 6 | 0 | 0 |
| 1 | reviewer | design | - | 1 | - | - | 0 | 0 | 0 |
| 4 | checker | - | - | 1 | 167828 | 0.73 | 1 | 1 | 1 |
| 4 | reviewer | correctness | - | 1 | 120110 | 0.52 | 1 | 0 | 0 |
| 4 | reviewer | design | - | 1 | 120110 | 0.52 | 2 | 0 | 0 |
| 4 | tester | - | - | 1 | 1240062 | 5.40 | 1 | 0 | 0 |
| 5 | checker | - | - | 1 | 166945 | 0.83 | 0 | 0 | 0 |
| 5 | reviewer | correctness | - | 1 | 90438 | 0.45 | 0 | 0 | 0 |
| 5 | reviewer | design | - | 1 | 90438 | 0.45 | 4 | 0 | 0 |
| 6 | checker | - | - | 1 | 162955 | 0.78 | 0 | 0 | 0 |
| 6 | reviewer | correctness | - | 1 | 101590 | 0.49 | 1 | 0 | 0 |
| 6 | reviewer | design | - | 1 | 101590 | 0.49 | 1 | 0 | 0 |
| 7 | checker | - | yes | 1 | - | - | 0 | 0 | 0 |
| 7 | reviewer | correctness | yes | 1 | - | - | 2 | 0 | 0 |
| 7 | reviewer | design | yes | 1 | - | - | 1 | 0 | 0 |
| 7 | tester | - | yes | 1 | - | - | 4 | 0 | 0 |
| 8 | checker | - | - | 1 | - | - | 0 | 0 | 0 |
| 8 | reviewer | correctness | - | 1 | - | - | 3 | 0 | 0 |
| 8 | reviewer | design | - | 1 | - | - | 3 | 0 | 0 |
| 8 | tester | - | - | 1 | - | - | 5 | 0 | 0 |
| 9 | checker | - | - | 1 | - | - | 2 | 0 | 0 |
| 9 | reviewer | correctness | - | 1 | - | - | 4 | 0 | 0 |
| 9 | reviewer | design | - | 1 | - | - | 2 | 0 | 0 |
| 9 | tester | - | - | 1 | - | - | 5 | 0 | 0 |
| 10 | checker | - | - | 1 | - | - | 1 | 1 | 1 |
| 10 | reviewer | correctness | - | 1 | - | - | 7 | 0 | 0 |
| 10 | reviewer | design | - | 1 | - | - | 0 | 0 | 0 |
| 10 | tester | - | - | 1 | - | - | 4 | 0 | 0 |
| 12 | checker | - | yes | 1 | 142504 | 0.73 | 0 | 0 | 0 |
| 12 | reviewer | correctness | yes | 1 | 106583 | 0.54 | 2 | 0 | 0 |
| 12 | reviewer | design | yes | 1 | 106583 | 0.54 | 2 | 0 | 0 |
| 12 | tester | - | yes | 1 | 750589 | 3.83 | 6 | 0 | 0 |
| 13 | checker | - | - | 1 | - | - | 0 | 0 | 0 |
| 13 | reviewer | correctness | - | 1 | - | - | 4 | 0 | 0 |
| 13 | reviewer | design | - | 1 | - | - | 5 | 0 | 0 |
| 13 | tester | - | - | 1 | - | - | 5 | 0 | 0 |

Total: 36 runs, 84 findings, 2 accepted, 2 critical, both from the checker (stages 4 and 10). Units
and cost are recorded for 14 of the 36 runs, about 3.47 million units and 16.31; for the other 22
they are unknown, not zero. Recall: the report prints no figure for `correctness` or `design`.

- Stages 2, 3 and 11 have no row: they are unmeasured, not free. Their pull requests say: stage 2
  (#1121), 8 findings under the floor and one unmet item of the checker (D-16); stage 3 (#1124), no
  review, as a small stage; stage 11 (#1137), 3 findings under the floor (D-49).
- `NO COUNT` names the four runs of stage 12: the report matched them to no lead count.
- No `RECALL MISS`, `SKIP MISS` or `NO COST` line names this EPIC.
