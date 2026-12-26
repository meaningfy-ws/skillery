# Review cost

From `epic_report.py` over the digest of the last 3 days, run on 2026-12-26 before the archive, with
`evidence/acceptance.md` as evidence. Counts only. The digest did not know 10.4% of the transcript
lines, so every figure of the report is a lower bound.

`review-cost.tsv` has no row for this EPIC, `rounds.tsv` has none, and the `REVIEW COST` block of
`signals.txt` does not name it. The reviews of its six stages are therefore unmeasured, not free:
the report found no `result:` line it could file under this EPIC, in the transcripts or in the
evidence file.

| Stage | Role | Lens | Runs | Units | Cost | Findings | Accepted | Critical |
|---|---|---|---|---|---|---|---|---|
| - | - | - | unmeasured | - | - | - | - | - |

What the report does count for this EPIC, in `epics.tsv`: 52 sessions over 8 working folders on
2026-12-25 and 2026-12-26, 1,557 calls, about 170 US dollars in all (an estimate: a session's cost is
shared out over its calls by weighted tokens).

The review runs themselves are recorded by the lead, per stage, in `evidence/decisions-log.md`
(D-13, D-15, D-17, D-18, D-20, D-22, D-23): the `correctness` and `design` lenses on each of the six
stages and one tester run on stage 3, with critical=0 throughout.

No `RECALL MISS`, `SKIP MISS`, `NO COUNT` or `NO COST` line names this EPIC (the one `RECALL MISS`
line the report prints belongs to `architecture-records-adoption`).
