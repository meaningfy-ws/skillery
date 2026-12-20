# Review cost: integrity-guard

Counts from the decisions log (D-3, D-4, D-6, D-8, D-9); no transcript digest was run, so units and cost are not recorded.

| Stage | Role | Lens | Critical | Note |
|---|---|---|---|---|
| 1 | reviewer | correctness, design | 0 | 1 major, 11 minor; the major (substring lift) fixed in one pass (D-3) |
| 1 | tester | security | 2 | both Critical fixed in one pass: non-UTF-8 files, substring lift; 5 major, 5 minor rejected under the floor (D-3) |
| 1 | checker | n/a | 0 | pass, unmet=0 (D-4) |
| 2 | checker | n/a | 0 | review skipped, small stage; pass, unmet=0 (D-6) |
| 3 | reviewer | correctness | 0 | 3 major, 3 minor rejected under the floor (D-8) |
| 3 | reviewer | design | 0 | 1 major, 2 minor rejected under the floor (D-8) |
| 3 | checker | n/a | 0 | pass, unmet=0 (D-9) |

No `RECALL MISS` or `SKIP MISS`: no Critical was found after a stage's review.
