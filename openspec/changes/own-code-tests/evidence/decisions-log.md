# Decisions log: own-code-tests

## Shaping and planning

2026-12-25 · EPIC · created by the owner's decision: `own-code-repository-tools` held three outcomes that share no file and is split with all three kept; this EPIC takes "the 135 existing test files leave the Ruff list" (stages 7 and 8 of its old PLAN at 076e2187); `own-code-repository-tools` keeps the cleaning of `tools/` and builds the type check for `tools/` only; `own-code-scenario-count` takes the scenario count and the BDD decision · the owner, after the blind review of the four own-code EPICs (`inputs/seeds/`)
2026-12-25 · DEC-1, DEC-4 · taken from `own-code-repository-tools` DEC-2 and its D-8, D-9, INV-3; not asked again · the owner answered them in its round 1 (Q2 A) and closing round (Q2 A, Q3 A)
2026-12-25 · baseline · re-measured at 1ec6038d: 131 files, 1,146 findings; the old PLAN had 135 and 1,174 · the gate now excludes the 25 data files, which removes old D-9's data-file rule and its scenario
2026-12-25 · Starts after · `own-code-gate` archived, and no other EPIC · the files require the gate's `ruff.toml` and guard and nothing of `own-code-repository-tools` (review, section 6); EPICs depend on EPICs, so not "after the gate's stage 2"
2026-12-25 · DEC-3 · the tests read the environment through `tests/config_resolver.py`, not `tools/config_resolver.py` · that file belongs to `own-code-repository-tools` after the split, and old tasks 7.2 and 8.2 reused it, a dependency the review did not list; decided on the planner's recommendation, for the owner in closing round Q1
2026-12-25 · DEC-2 · stages by rule family, 9 tasks, in place of the old two halves by file group, 12 tasks and the baseline · the reason for "the tests of `tools/` first" left with the split; for the owner in closing round Q2
2026-12-25 · question rounds · none sent before the shape: no open point blocks it; the open points are closing round Q1 to Q3 · the old rounds answer the rest
2026-12-25 · appetite · MEDIUM · one concern, 9 tasks, one helper module; the edits are mechanical over 131 files
2026-12-25 · readiness check · pass, inline: kind named; problem measured; four decisions, two of them on a recommendation the owner confirms; no-gos present; the measure names inputs, baseline and forbidden means; the demo is three things the owner does
2026-12-25 · PLAN · derived before `own-code-gate` is archived; this departs from the method's step 5 · the coordinator's instruction for this session, on the owner's decision; six assumptions A-1 to A-6 stand in for the undelivered gate and task 1.1 checks them
2026-12-25 · spec deltas · none; `.openspec.yaml` sets `skip_specs: true` · no requirement of a living spec changes; OpenSpec asks for this line on a change with no delta; here it does not mean "the PLAN waits"
2026-12-25 · types · nothing about types is in the EPIC; old A-4 (test modules on a mypy list) is dropped · `own-code-gate` makes no type list, and the coordinator's rule for this shape
2026-12-25 · impact analysis · not run · the code index is stale and only test code changes (RISK-7)
2026-12-25 · plan attack · inline, 9 counterexamples, all folded in: a fix or the formatter can bring a finding of another rule (error matrix); a file put back in 1.2 needs `PT018` restored in its key; A-3 is tried in the working tree, with no commit to drop; a `noqa` on a fixture import stays; a helper whose callers are in another file is not regrouped; no test changes lane (D-4); the residue of the split is 64, not 65; RISK-4 named its row by position; D-6 gained the skipped-test case · the trial was repeated on a second copy
2026-12-25 · gate · run 1 inline: 8.7/10, fail, five gaps; the PLAN was revised and the inline gap check found five of five closed: pass · `evidence/clarity-gate.md` holds each gap and its fix
2026-12-25 · plan budget · proposal, design and tasks hold about 26 KB against the 22,528 bytes recommended at MEDIUM · the table of assumptions and the edit per rule (11 rows) are what a builder acts on; cutting them would move the choices to delivery
2026-12-25 · roadmap · the block of the initiative is added with this EPIC's row and a copy of the row of `own-code-gate`, as it reads on `origin/feature/own-code-gate` at this date · `develop` has no block yet, and `make roadmap` refuses `starts_after` on an id with no row; the copy drops out at the rebase once pull request 1062 is merged
2026-12-25 · closing round · written to `inputs/closing-round.md` with five questions; not answered · the owner decides; the planner does not
2026-12-25 · closing round · answered: the owner takes the recommended option of every question (Q1 A to Q5 A) · relayed by the coordinator; DEC-2 and DEC-3 stand as written, RISK-3 and RISK-5 are accepted
2026-12-25 · roadmap · `develop` merged in after pull requests 1062 and 1067; the copied row of `own-code-gate` is dropped and develop's block kept, with this EPIC's row added last · the block of the initiative is on `develop` now
2026-12-25 · gate · change check of the four parts reworded after the answers and the merge: sound, inline · `evidence/clarity-gate.md`

## Delivery decisions

2026-12-26 · D-1 · stage 1 · `AGENTS.md` names no task gate and no merge policy · the task gate is the commands each task of `tasks.md` names (`python -m pytest <its files> -q -rs`, `make check-own-code`), and `make validate` only where task 1.3 names it; the full gates are `make validate`, run once by the lead on the head; the merge policy is `merge-on: local-gates; ci-lanes: partial` · undo: none needed
2026-12-26 · D-2 · stage 1 · tasks 1.2 and 1.3 edit the same files and 1.1 writes the baseline both read · one builder worker takes the three tasks one after another in the worktree `own-code-tests`, one brief and one commit per task; no task branch · undo: none needed
2026-12-26 · D-3 · stage 1 · tester condition: the stage changes only test code, `ruff.toml` and the changelog, touches no security surface, and both `## Invariants` rows name the builder · no adversarial tester; the review is one run with the correctness and design lenses, then the verifier · undo: run the tester at Challenge
