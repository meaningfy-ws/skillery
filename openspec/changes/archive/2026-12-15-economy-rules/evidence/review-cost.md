# Review cost: economy-rules

Counts only, from the delivery record (PRs #540, #543, #548 and the hand-over notes). The
`epic_report.py` run over a transcript digest was not made, as for `stage-sessions`.

| Stage | Role | Lens | Risk | Runs | Findings | Accepted | Critical |
|---|---|---|---|---|---|---|---|
| 1 | checker | stage-check | none | 1 | 1 | 1 | 0 |
| 2 | checker | stage-check | none | 1 | 2 | 2 | 0 |
| 3 (epic end) | reviewer | correctness+design | none | 1 | 7 | 0 | 0 |
| 3 | checker | stage-check | none | 1 | 0 | 0 | 0 |

The seven stage-3 findings are all under the floor, in issue 549. No `RECALL MISS` or `SKIP MISS` is
known: no Critical was found late. Stage 3 was the last stage, so no stage remains to adjust.
