# Clarity gate: hook-driven-sessions

Plan attack, inline (SMALL), before the gate: three counterexamples, each fixed in the PLAN.
- The last stage's real note (`archive/2026-12-14-stage-sessions/handover.md`) names no task in Next: the
  moved rule would block every last stage. Fixed: D-12 (a), the `Accept` rule.
- A plan or archive PR merged through `merge-ready.sh` has no note: the gate would block it. Fixed: D-12
  (b), the stage-PR definition in D-1.
- `stop_hook_active` resets each turn, so "block once" did not hold across turns. Fixed: D-3's
  per-session marker, INV-4.
Also found while deriving: `SessionStart` runs before the automation's prompt, so it cannot know the
event (D-2, Q1); `design.md` was cut to the SMALL budget (8192 bytes), exact behaviour lives in the
spec deltas.

- run 1, 2026-12-15, 8.9/10, fail (item 10: the INV-4 test cell mixed a property and an example; minor:
  the error matrix did not name a malformed merge-command argument).
- run 2, 2026-12-15, 9.1/10 on the two listed gaps (inline, gaps only), pass. Fixes: INV-4 restated as
  "blocks per session ≤ 1 + marker deletions" with one property over event sequences; the first error
  row names a non-digit PR.

Scenario sign-off by the owner: skipped (R-0033); the scenarios are the spec deltas' `#### Scenario:`
blocks, `tests/features/stage-automation.feature` and `tests/manual/merge-starts-next-stage.feature`.
Accepted gaps: none.
