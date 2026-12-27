# Review cost

From `epic_report.py` over the digest of the last 3 days, run on 2026-12-26 before the archive, with
`evidence/acceptance.md` as evidence. Counts only. The digest did not know 10.4% of the transcript
lines, so every figure of the report is a lower bound.

`review-cost.tsv` has no row for this EPIC: the report matched no result line of a review run to it,
so the review cost is unmeasured, not free. The one review of the EPIC is known from the log only
(`decisions-log.md`, 2026-12-26: one pass, correctness and design, critical 0).

No `RECALL MISS` and no `SKIP MISS` names this EPIC (the three the report prints belong to
`architecture-records-adoption` and `oversized-modules`).
