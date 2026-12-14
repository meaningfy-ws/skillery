# Hand-over: stage-sessions, after shaping

## Done
Shaping: `proposal.md` (LARGE, DEC-1 to DEC-14), `inputs/seeds/seed.md`, `inputs/qa.md` (two rounds of
four allowed). Readiness check passed. Not committed.

## Decided since the PLAN
none (no PLAN yet).

## Open
- Does `make validate` hold a secret scan, so DEC-4 may drop CI's refusal? (rabbit-hole)
- Do `subagent-dispatch` and `workflow-definitions` need spec deltas besides the five listed?
- The small-stage limit (150 added lines) is a new key in `session-thresholds.json`.
- Risks to write into design.md: RISK-1 environment drift (mitigated by DEC-12), RISK-2 start-up
  cost of tiny stages (mitigated by DEC-13). Invariants I1 to I4 are in `inputs/qa.md`.
- Per rules R-0033 (no scenario sign-off) and R-0012 (todo per open issue in tasks.md).

## Next
Planning, step 6: derive `design.md` and `tasks.md` and the spec deltas for epic-delivery,
merge-policy, session-navigation, role-inventory and epic-shape. Run impact on each task's symbols
(`tools/`, `tests/`, navigator `lib/`) and paste the lines in. Then attack (one subagent, LARGE) and
gate (run 1 by a subagent, run 2 inline). Read first: `proposal.md`, `inputs/qa.md`.

## Prompt
Start on opus (LARGE planning, guardrails §5). Act as the epic planner. Plan the EPIC
openspec/changes/stage-sessions from handover.md; first line `mark: change=stage-sessions phase=plan stage=-`.
