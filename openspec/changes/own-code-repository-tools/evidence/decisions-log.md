# Decisions log: own-code-repository-tools

## Shaping and planning

2026-12-25 · round 1 · sent with eight questions; no answer came and the run told the planner to decide; the planner did not, and wrote no proposal · the answers are the owner's
2026-12-25 · DEC-1 to DEC-7 · decided as recommended in round 1 · the owner answered "Accept all as recommended (Recommended)"
2026-12-25 · DEC-1 · no Pydantic, no logging conversion, no four layers · the owner chose the lighter line over the fuller option the combined round showed
2026-12-25 · success measure · baselines are figures of 2026-12-25 and are re-measured when the PLAN is derived · `own-code-gate` is not delivered, so its lists do not exist yet
2026-12-25 · question rounds · closed after one of four; nothing the owner must decide was left open · three points are written assumptions in `inputs/qa.md`
2026-12-25 · PLAN · none derived · rule P-0017: `own-code-architecture` is not archived
2026-12-25 · PLAN · derived beside the PLAN of `own-code-gate`, before `own-code-architecture` is archived; this departs from rule P-0017; the delivery order does not change · owner decision, in the owner's words: "Start shaping them in parallel"
2026-12-25 · PLAN · every point that waits on an earlier EPIC is an assumption A-1 to A-8 in `design.md`, each with what would falsify it; task 1.1 checks them before any code task · the earlier EPICs are not delivered, so no figure of theirs exists
2026-12-25 · baselines · re-measured at 4580361c with the scaffold's Ruff template and strict mypy: 284 Ruff findings and 408 type errors in `tools/`, 1,174 Ruff findings in `tests/` · the proposal's figures were of an earlier commit
2026-12-25 · proposal · Modified Capabilities now names `lint-contract`; it read "None" · the split of DEC-4 moves legacy checks out of `lint.py`; one requirement is added that their names stay importable from it; no DEC changes
2026-12-25 · spec delta · written inline by the planner, not by a subagent as the method asks at LARGE · the run allows two subagents only, the attacker and the gate runner; the delta is one requirement
2026-12-25 · plan budget · proposal, design and tasks hold more than the 32,768 bytes recommended at LARGE · 56 tasks: the three-file limit over 50 product files and 135 test files with findings; cutting tasks would hide which files a builder may touch
2026-12-25 · impact analysis · not run at planning · the code index is 593 commits behind and does not resolve the symbols of `lint.py`; task 1.1 re-indexes and runs it (RISK-9)
2026-12-25 · plan attack · by `plan-attacker`: 13 counterexamples, 6 blocking; 12 folded into D-2, D-4, D-6, D-7, D-8, D-9, A-1, the error matrix and tasks 3.8, 4.1, 5.1, 5.2, 5.7, 5.8, 7.x, 8.x; one (a file with no cleaning task) was checked against the measurement and found wrong but for a rule added to the tasks' head · the comparison did not see a lost message; the retargeted patches patched nothing; the retired-name check would flag its own new files; data files under `tests/` would have been rewritten; a tenth exception class was missed
2026-12-25 · gate · run 1 by `gate-runner`: 7.8/10, fail, ten gaps; the PLAN was revised and the inline gap check found ten of ten closed: pass · `evidence/clarity-gate.md` holds each gap and its fix
2026-12-25 · list entries · each cleaning task deletes its files' entries and commits that with the fix; the stage's last task only confirms · gate gap 1: the lists hide a finding, so a task could be "clean" with nothing fixed
2026-12-25 · closing round · written to `inputs/closing-round.md` with six questions; not answered · the owner decides; the planner does not
2026-12-25 · cross-check · the lead's cross-check of the four PLANs found two clashes here (check 4, rows 2 and 3); both fixed · the report of 2026-12-25
2026-12-25 · A-4 · test modules stay on the gate's mypy list; the test stages delete Ruff entries only · `own-code-gate` D-6 runs mypy on `tests`; DEC-2 and the success measure name the Ruff list only, so the measure does not change
2026-12-25 · proposal · the demo reads "no entry for `tools/` in either and none for `tests/` in the Ruff list"; it read "no entry for `tools/` or `tests/`" · the demo said more than the success measure; no DEC changes
2026-12-25 · D-10 · a new file directly under `tools/` gets a draft component row beside C-26 or C-19, the owner reads it back, the flip runs at the archive; task 3.8 is cut in two, 57 tasks · `own-code-architecture` D-2 and D-5: single-file rows, a present cell changes only by a planned row
2026-12-25 · gate · change check of the parts the cross-check changed (A-4, A-5, D-5, D-10, the error matrix, tasks 1.3, 3.8, 3.9, 9.2): sound · `evidence/clarity-gate.md`
2026-12-25 · closing round · answered: the owner accepts all six questions as recommended (A), the size included, nothing cut · relayed by the roadmap lead; D-10's two draft rows and their read-back came after the round was written and are reported to the owner, not covered by the answer
2026-12-25 · readiness check · pass: kind named; problem measured; seven decisions decided, none open; no-gos present; success measure names inputs, baseline and what must not be used; the demo is three things the owner opens and reads · one weakness noted: the baselines are provisional until `own-code-gate` is delivered
