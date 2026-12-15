# Review cost: agent-contract

`session_digest.py` over 3 days, then `epic_report.py`, on 2026-12-15. Counts only, from `review-cost.tsv`.
The digest saw only stage 4's runs; stages 1 to 3 were checked by the verifier and, by D-14 and D-17,
had no review lens run. No `RECALL MISS` and no `SKIP MISS` line for this epic.

| stage | role | lens | runs | findings | accepted | critical |
|---|---|---|---|---|---|---|
| 4 | reviewer | correctness | 1 | 2 | 0 | 0 |
| 4 | reviewer | design | 1 | 4 | 0 | 0 |
| 4 | checker | - | 1 | 2 | 1 | 1 |
