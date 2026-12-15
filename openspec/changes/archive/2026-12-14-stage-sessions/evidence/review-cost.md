# Review cost: stage-sessions

Counts only, from the `result:` lines of the stage-3 PR (#527). The `epic_report.py` run over a
transcript digest was not made: stages 1 and 2 are not re-counted here, and stage 2's review was
skipped (small stage, 113 lines, D-31).

| Stage | Role | Lens | Risk | Runs | Findings | Accepted | Critical |
|---|---|---|---|---|---|---|---|
| 3 | reviewer | correctness | recorded | 1 | 4 | 0 | 0 |
| 3 | reviewer | design | recorded | 1 | 11 | 1 | 1 |
| 3 | reviewer | security | recorded | 1 | 6 | 0 | 0 |
| 3 | checker | stage-check | recorded | 1 | 0 | 0 | 0 |

No `RECALL MISS` or `SKIP MISS` is known: the one Critical (stale agent name, D-40) was found by the
`design` run in the stage that had it. Stage 3 was the last stage, so no stage remains to adjust.
