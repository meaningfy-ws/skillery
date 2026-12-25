# Decisions log: delivery-telemetry

## Shaping and planning

2026-12-24 · DEC-1 · labels and outcomes move from "written back to Langfuse as scores" to the report only · the owner asked for the minimum necessary and sufficient
2026-12-24 · round 1 · answered: "Confirm all four" · relayed by the lead
2026-12-24 · appetite, DEC-1 to DEC-3 · re-shaped from MEDIUM (a report from the Langfuse server and git, with outcomes) to TINY (one table from the local digest) · the owner asked "tiny?"; the digest already holds every duration
2026-12-24 · design, tasks · plan attack inline, 8 counterexamples: 6 already covered (dispatch counted twice, subagent tool events without a role, missing or negative durations, dated ids, zero rows, rerun), 2 fixed (row order typed as text, permission wait named in RISK-1)
2026-12-24 · D-4 · GitNexus rates `aggregate` CRITICAL on a stale index; kept as one task with no signature change · its only callers are `main` and `cli`
2026-12-24 · closing round · answered: the owner said "accept, mark it ready and build"; RISK-1 to RISK-4 accepted; the lead decided as recommended that the PLAN has no invariant and that D-4 stands · relayed by the lead

## Delivery decisions
