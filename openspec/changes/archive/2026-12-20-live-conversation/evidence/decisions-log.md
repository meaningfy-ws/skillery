# Decisions log: live-conversation

## Shaping and planning

2026-12-19 · change id · renamed `interviewing-skill` → `live-conversation` · the owner named the skill (Q1)
2026-12-19 · DEC-8, DEC-9, DEC-10 · added from two owner seeds received after round 1 · visual elicitation, open questions, efficient confirmations
2026-12-19 · DEC-11 · added · `epic-planning` at its 24 KB budget; rule set by the main session for all three sibling EPICs
2026-12-19 · D-6 · tripwire moved from stage 1 to task 2.1 · it would flag `epic-delivery` before its cut (attack 3)
2026-12-20 · DEC-10, D-3, D-4, RISK-3 · closing round answered by the owner (C1 four runs; C2 mixed confirmation; C3 preload in all three agents, replacing the no-net-growth default for architect and modeller) · `## Kind` general added for `shape-kinds`
closing round · answered

## Delivery decisions

2026-12-20 · D-7 · `use_case_coverage` fixed by adding the skill to UC-W19 (system-architect) `served_by` · the architect is the first preloaded agent and its steps are the ask-and-confirm loop; UC-W20 gets it in task 2.6 · undo: remove the line from `use-cases/UC-W19-system-architect.md`
2026-12-20 · D-8 · task 1.5: S1 passes 4 of 4 after one skill revision; S2 passes 3 of 4 and its item "two decision questions" cannot pass without invented options, so it is a checklist wording issue, left unedited (error matrix row 2) · the owner reads it at merge · undo: reword the item in `evidence/baseline.md` and re-run S2
2026-12-20 · D-9 · stage 1 review set: MEDIUM, one run (correctness and design lenses), then the verifier; no tester (no security surface, no code) · undo: none
2026-12-20 · D-10 · stage 2 review (epic-end set, correctness and design): critical=0; the lower findings are rejected under the floor and listed in the PR #722 comment (interview.md pointer drops "re-echo", double citation in epic-planning, narrow ownership patterns, long epic-delivery line, wording) · no fix pass · undo: none
2026-12-20 · D-11 · accept: owner accepted S2 at 3 of 4 (D-8) on PR #732 and asked to fix the `epic-delivery` spec delta; "Several open questions" restored to the MODIFIED block and the requirement text shortened under 500 characters; no docs owed · undo: revert the accept commit
