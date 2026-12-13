# Seed: session-boundary-navigator (from flow-delivery, 2026-12-13)

Written by `flow-delivery` (design D-10, DEC-9). Not yet shaped: the shaping session writes
`proposal.md` from this seed with `epic-planning`.

**Starts after:** `workflow-engine` archived. `workflow-engine` owns the navigator and the workflow
files; `flow-delivery` changed skill text only.

## The gap

`flow-delivery` made a stage merge inside an EPIC a compaction, not a fresh session (`guardrails`
§6; `epic-delivery`, *Sessions*). The navigator still offers **Fresh session** at every merged PR,
and its doc still says the next stage starts fresh. The skill text governs; the navigator only
offers, so the offer is noise, not a wrong rule.

## What to change

1. **The key.** `skills/guardrails/assets/session-thresholds.json`, `task_boundary`
   (`{"any": ["commit", "pr-merged", "archived"]}`): drop `pr-merged`, or keep it and skip the
   Fresh-session offer at a stage merge inside an EPIC (an open change whose `tasks.md` still has an
   unticked build box). The shaping session chooses; recommendation: skip the offer inside an EPIC,
   since a merged PR outside an EPIC is still a task boundary.
2. **The doc.** `docs/environment/navigator.md`, the lines on the Fresh-session offer at a merged PR
   and the paragraph "Between delivery stages you do not compact ... the next stage starts in a fresh
   session from it" (lines 245 to 251 on 2026-12-13): rewrite to the compaction offered after a stage
   merge.
3. **The test owed.** A navigator test (`mods/navigator/lib/hygiene.test.ts`) that a merged PR of a
   stage inside an open EPIC offers no Fresh session, and that a merged PR after the archive does;
   then lift `docs/environment/navigator.md` out of the exemption in
   `tests/test_flow_delivery_text.py` (`EXEMPT`).
