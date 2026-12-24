# Review cost

Counts only, from the stage result lines in the PR bodies and `decisions-log.md`; the transcript
digest of `epic_report.py` was not run for this EPIC, so the per-lens cost and recall figures are
unmeasured.

| Stage | PR | Review | Critical accepted | Notes |
|---|---|---|---|---|
| 1 | 975 | tester | 1 (D-10) | review of 1.2 to 1.6: 0 Critical (D-5) |
| 2 and 3 | 982 | review and tester | 5 fixes (D-15), 2 of them Major re-labelled | D-11: 4 Critical on the 2.1 port |
| 5 | 985 | correctness, design, one cold read | 3 (D-16), 2 re-labelled | checker unmet=0 |

Late Criticals (`RECALL MISS`, `SKIP MISS`): none recorded.
