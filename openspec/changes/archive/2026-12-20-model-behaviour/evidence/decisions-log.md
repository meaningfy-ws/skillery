# Decisions log: model-behaviour

## Shaping and planning

- 2026-12-19 · proposal · shaped from the handover and the session brief; round 1 of questions returned to the main session · the planner runs as a subagent
- 2026-12-19 · DEC-1..DEC-8 · answers recorded in `inputs/qa.md` (Q-2 the owner's; the rest main session defaults shown to the owner) · round 1 answered
- 2026-12-19 · DEC-3 · spike verdict: Pydantic no, SHACL partial (two rule patterns), annotations no check, on LinkML 1.12.1 (`evidence/spike.md`) · the spike ran before the PLAN
- 2026-12-19 · proposal, design, tasks · rewritten from about 28 KB to 14,331 bytes · the SMALL change budget (`clarity-gate/assets/change-budgets.json`, 14,336) is enforced by `make lint`
- 2026-12-19 · attack (inline) · six findings folded in: the `--meta None` form drops annotations (D-2); SHACL skips other rules silently, worded as observed (D-2); a baseline run reading the installed 4.4.0 skills would hide the change (D-7); a citation using the owner's phrase would trip the INV greps (anti-patterns); `linkml-engineering`'s cuts first sized below its additions, so a fourth cut row was added (D-6); the lead grading its own baseline, so the stage check re-judges (D-7)
- 2026-12-19 · gate · run 1 8.78 fail, run 2 8.95 pass (`evidence/clarity-gate.md`)
- 2026-12-19 · proposal `## Kind` · added `general`, wording trimmed in proposal and design to keep the SMALL budget · cross-check: `shape-kinds` task 2.2 requires the section; this EPIC changes skills (method), not a domain model, which is the general kind's case
- 2026-12-20 · closing round · answered · owner approved four Sonnet baseline runs; a "without" run with no failure leaves that scenario's skills unchanged (tasks 1.1, 1.9; error matrix)

## Delivery decisions

- 2026-12-20 · D-1 · stage 1 review (correctness, design): 0 Critical, 1 Major and 5 Minor findings rejected under the floor, listed in https://github.com/meaningfy-ws/skillery/issues/719 · only Critical is fixed; the Major is a wording fix for a later pass
