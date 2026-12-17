# Spend approvals (design D-5)

One dated row per approval the owner gives, before the stage it covers runs any model. Nothing carries
over from the archived change (DEC-3); every amount is OPEN until the owner gives it. Evidence goes in
`inputs/evidence/<batch>.md` with parent D-1's header.

| Date | Stage | Approved | Runs | Unit cost |
|---|---|---|---|---|
| 2026-12-14 | 1 calibration (task 1.1) | $5.00 ceiling, owner's answer in session | 2 planned; 3 run (one repeat to read the trace) | trigger query $0.0034 and $0.0019 (about $0.0026); `quotation-bind` case $0.0033 + judge $0.0013 = $0.0045 (the 60 route-proof runs averaged $0.0029) |
| 2026-12-14 | 1 route proof (task 1.3) | $1.00 ceiling, owner's answer in session | 60 before, 60 after if sharpened | $0.0026 per trigger query (calibration) |

**Route proof spend (task 1.4), 2026-12-14:** $0.168 "before" + $0.180 "after" = $0.348 of $1.00 (the
runs' `costUsd`; no judge cost, since the trigger graders are not model graders). Detail in
[`evidence/test-strategy.md`](evidence/test-strategy.md).

**Calibration (task 1.2), 2026-12-14.** Claude Code 2.1.346, `claude-haiku-5-5` as model and judge, runs 1,
`--ablation none`, `--concurrency 1`. Spent about $0.010 of $5.00 (the run's `costUsd` leaves out
`judgeCostUsd`; it is added here, the cautious reading). The trigger case `test-strategy/07-should`
scored 0 twice (`Skill` called 0×) and `quotation-bind` scored 0 (judge FAIL×3, `Skill` 0×). The trace
of the repeat shows the plugin's skill listed as `trigger-test-strategy:test-strategy`, so the route
is valid and the zeros are Haiku answering without a `Skill` call. A grader's `max: 0` is still
unconfirmed (no near-miss fired); task 1.4's 60 runs show it.
