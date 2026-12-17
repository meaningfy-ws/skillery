# Hand-over: epic-portfolio-review, after planning

## Done
Shaping, then planning, 2026-12-16 (nothing committed by either session): `proposal.md` (DEC-1 to
DEC-16, RISK-1 to RISK-5), `inputs/`, spec deltas `epic-portfolio-review` and `epic-shape`;
`design.md` (D-1 to D-11, INV-1 to INV-5, RISK-6 to RISK-9), `tasks.md` (3 stages, 21 tasks),
`inputs/approvals.md` (empty table). Gate: run 1 8.9, run 2 9.2, pass (`evidence/clarity-gate.md`).

## Resumed 2026-12-17
Owner resumed the EPIC (it had been dropped the same day) on `feature/epic-portfolio-review`, the
roadmap entry added. Owner decisions: keep the facts script; every script built here follows
Meaningfy coding practice and clean architecture (rule P-0013), so the script is layered (D-11) and
stage 2 was rewritten and renumbered (2.1 to 2.12). Issue #691 (test and refactor the existing
scripts) is the separate, later work. **Gate run 3 on the revised PLAN: 8.4/10, fail**
(`evidence/clarity-gate.md`): the PLAN is not ready to build.

## Decided since the PLAN
The owner decisions of "Resumed". The PLAN's corrections to the EPIC are folded into DEC-8, DEC-10, DEC-16 and D-10 (the
review advises the commit; spec deltas carry DEC-16; DEC-8's skips gain PF-3; the *without* arm is
the traced session scored by hand; per cluster a shaping, then a planning subagent); the log is
`evidence/decisions-log.md`.

## Open
- Owner: OQ-1 validate DEC-1 to DEC-16, INV-1 to INV-5 and the logged corrections, sign off the scenarios; OQ-2 an
  approval row for the *with* arm, or "not run".
- Lead: OQ-3 the roadmap entry; OQ-4 the `scenario-runner` and `commercial-portfolio` headers.

## Next
Fix the eight gaps of run 3 in the PLAN, then gate run 4 (inline, on those gaps), then stage 1, task
1.1: `history.json`, `replay.py` and their tests. Read first: `evidence/clarity-gate.md` run 3,
`tasks.md` stage 2, `design.md` D-11.

## Prompt
Start on opus (guardrails §5). Act as the epic-planner of openspec/changes/epic-portfolio-review:
fix the gaps listed under run 3 in evidence/clarity-gate.md, rerun the gate on them, and ask for
/compact at the boundary. Only when the gate passes, the team-lead starts stage 1 from task 1.1
(load epic-delivery, follow its stage loop). No model runs.
