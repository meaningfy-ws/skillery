# Hand-over: flow-delivery, before shaping

## Done
Seed recorded in [`inputs/seed.md`](inputs/seed.md), with the owner's words and the accepted
recommendations. Evidence: `../archive/2026-12-13-delivery-economy/evidence/retro-2026-12-13.md`. Rule P-0010 (no
questions while building) is in `docs/rules/` and applies now; this EPIC writes it into the skills.

## Open
- Shaping questions, asked in the shaping session, one round at a time.

## Next
Shape the EPIC and derive its PLAN (`epic-planning`, clarity gate ≥ 9/10). Depends on no other EPIC;
starts now.

## Prompt
Act as the epic planner. Shape openspec/changes/flow-delivery from inputs/seed.md and the evidence
file it names, then derive the clarity-gated PLAN. Read epic-planning, epic-delivery
(SKILL.md and references/stage-loop.md), guardrails (subagent dispatch, session hygiene) and the
proposals of delivery-economy, workflow-engine and evidence-scope for the boundaries. The EPIC
changes how EPICs are planned and run: dependencies between EPICs only, never between stages of
different EPICs; one session runs an EPIC from first stage to archive; stage PRs merge on green
local gates with nobody asked (P-0009, P-0010); decisions batched at the end of planning; task-size
caps per implementer brief and how a planner detects an oversized task; the coordinator as an
occasional assessment session. Skill text only: no navigator or workflow-file change while
workflow-engine is open. Ask me your shaping questions in at most two rounds, each with your
recommendation. Once the PLAN is gated, commit, open the PR and merge it on green make validate and
make validate-spine without asking.
