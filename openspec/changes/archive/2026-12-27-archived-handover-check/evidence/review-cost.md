# Review cost

From `epic_report.py` over the digest of the last 2 days, run on 2026-12-27 before the archive, with
`evidence/acceptance.md` as evidence. Counts only. `review-cost.tsv` has no row for this EPIC: the
report matched no `result:` line to its one stage, so its review cost is unmeasured, not zero. The
digest did not know 10.7% of the transcript lines, so the report is a lower bound.

What the body of #1144 records by hand: one independent review (correctness and design), three
findings (one important, two minor), three fixed.

`signals.txt` has no `RECALL MISS` or `SKIP MISS` line for this EPIC.
