# Review cost: generated-views

Counts only. `session-retrospective`'s digest of 2026-12-23 (4 days) found no review round for this
EPIC, so the rows come from the result lines of the sessions and of PRs #892 and #894. Cost and units
are not measured; `-` is not recorded.

| Stage | Role | Lens | Runs | Findings | Accepted | Critical |
|---|---|---|---|---|---|---|
| 1 | checker | - | 1 | 0 | - | 0 |
| 1 | reviewer | correctness | 1 | 3 | - | 1 |
| 1 | reviewer | design | 1 | 2 | - | 0 |
| 3 | checker | - | 1 | 3 | 0 | - |
| 4 | checker | - | 1 | 2 | 0 | - |
| 4 | reviewer | correctness | 1 | 3 | 1 | 1 |
| 4 | reviewer | design | 1 | 2 | 0 | - |

Stages 2 and 3 skipped the review as small stages. Stage 2's checker and tester runs left no result
line (D-16, D-17). The script emitted no `RECALL MISS` or `SKIP MISS` for this EPIC; having no
rounds, it could not: the Critical of D-20 is in stage 3's query, whose review was skipped. No stage
remains for a miss to change.
