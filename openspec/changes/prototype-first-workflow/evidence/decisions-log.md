# Decisions log

## Shaping and planning

- 2026-12-24 · round 1 · four questions decided by the planner, not the owner · the lead stopped without answering and told the planner to decide
- 2026-12-24 · appetite · MEDIUM, not the SMALL proposed in the round · DEC-3 adds a check with tests
- 2026-12-24 · roadmap · the `one-session-discovery` row copied verbatim from its planner's uncommitted edit · the dependency edge needs the id
- 2026-12-24 · round 1 · the owner answered all four questions; DEC-1 and DEC-6 confirmed · owner's answers decide
- 2026-12-24 · DEC-2 · was "plain words and example records, never a diagram or LinkML"; now the person also sees and corrects a diagram of the model · owner's answer B to Q2
- 2026-12-24 · PLAN · the draft now sits in a scratch folder until the go, and quotes come from a words file, not the story file · `one-session-discovery` writes nothing before the go and puts the agent's claims in the story file
- 2026-12-24 · DEC-6 · baseline on the released 5.2.0, not on `develop` · owner's answer A to Q4
- 2026-12-24 · closing round · answered · the owner: "Accept all ten (recommended)"; DEC-3, DEC-4, DEC-5 and the diagram's place confirmed, RISK-1 to RISK-6 accepted

## Delivery decisions

- D-1 · 2026-12-24 · stage 2 review (PR #978): two Minor findings on check_draft_trace.py rejected under the floor, listed in issue #979 · only a Critical finding is fixed; the stage needs no fix pass
- D-2 · 2026-12-24 · stage 2 check: the one unmet item, no record of the red run of task 2.1, cleared by the builder's report · before the script existed `pytest tests/test_draft_trace.py` gave 0 passed, 0 failed, 1 error (collection FileNotFoundError for the missing script); the exit code was not captured and the test file was edited afterwards; a code change is not needed
- D-3 · 2026-12-24 · stage 3 review (PR #981): three Major on SKILL.md and draft.md (promotion keeps prototype/model/, screen correction, imported model) and three Minor rejected under the floor, listed in issue #979 · only a Critical finding is fixed; the stage needs no fix pass
- D-4 · 2026-12-24 · stage 4 trial (evidence/trial.md): four defects found by the proof run (scaffold class `Thing` passes as base, diagram scratch file stale, last reply missing from words.md, weakly supported damage_note and required flags) not fixed, listed in issue #979 · the case's measures all pass and none is Critical; only a Critical finding is fixed
- D-5 · 2026-12-24 · stage 4 epic-end review (PR #984): correctness and design, no Critical; eight Warnings (replies rose from 2 to 3, no needs-heard list in the read-back, Thing.name and the removed schema header comment missing from the defect list, hand-over stale) rejected under the floor, listed in issue #979; the hand-over is rewritten at the merge · only a Critical finding is fixed; the stage needs no fix pass
