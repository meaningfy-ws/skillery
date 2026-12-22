# Review cost: mutation-on-changed-code

Run 2026-12-22 with `session-retrospective` `epic_report.py` over a 30-day digest (counts only).

| epic | stage | role | lens | risk | runs | units | cost | findings | accepted | critical |
|---|---|---|---|---|---|---|---|---|---|---|
| mutation-on-changed-code | 3 | reviewer | correctness | - | 1 | 130368 | 0.18 | 3 | 0 | 0 |
| mutation-on-changed-code | 3 | reviewer | design | - | 1 | 107818 | 0.15 | 2 | 0 | 0 |

No `RECALL MISS` or `SKIP MISS` line names this epic, so no `D-n` is logged. Stages 1 and 2 have no
review-cost row, so they are unmeasured, not free. `accepted` 0 means no accepted count was recorded
in the rounds, not that findings were rejected. The report warned of unknown transcript records
(8.2%), so the numbers are lower bounds.
