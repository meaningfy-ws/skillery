# Decisions log: roadmap-lead

## Shaping and planning

2026-12-16 · DEC-1 to DEC-15 · Shaped from the merge of `orca-binding`, `branch-discipline` and the `acceptance-report` row, one round with the owner (`inputs/qa.md`, `inputs/merge-2026-12-16.md`) · the owner asked for one roadmap-driven lead. DEC-5 to DEC-8 and DEC-15 are by recommendation, to validate.
2026-12-16 · D-1 to D-8 · PLAN derived; the plan attack (15 findings, 2 critical) folded in: `ready` needs archived dependencies, a `close` item for delivered EPICs, claim before update, release before merge, attempts counted toward the cap, plan PRs opened as drafts and set back to draft on any refused merge, the owner's `answer` Prompt, spike checks L-4 and L-5 · the attack found double starts, stalls and hourly loops.
2026-12-16 · D-7 · The caps are flags set at install rather than DEC-12's approvals row · nothing runs outside skillery; to validate in the closing round.
2026-12-16 · closing round · answered · The owner validated DEC-8 (ready is consent), DEC-15 (`roadmap-dates` starts after none; DEC-15 rewritten in place, its proposal and yaml row aligned), D-7's caps as install flags (DEC-12 rewritten in place), RISK-1 to RISK-9, and DEC-5 to DEC-7. Scenario sign-off was skipped under R-0033; task 7.5's acceptance demo is the owner's check · the closing decision round.

## Delivery decisions

2026-12-16 · D-9 · Spike rows L-1 and L-4 refuted (`evidence/spike.md`, Orca 1.4.310) · L-1: `orca worktree create` put its worktree under `~/orca/workspaces/agent-skills/`, not `<repo>/.worktrees`, so task 7.4 amends P-0012 to one place per tool (Orca's folder for Orca, `.worktrees/` for the rest, the worktree named `<id>` either way); undo: set the Worktree Location and repeat L-1, and if it verifies, 7.4 confirms P-0012 unchanged. L-4: `pr_merged` takes no base filter, so the precheck alone guards the base (the fallback of design.md D-1); task 7.1 sets no base filter on the rule.
2026-12-16 · D-10 · The census names a branch once: a branch already reported as `DUPLICATE`, `PREFIX`, `ARCHIVED` or `TASK-MERGED` is not also `ORPHAN`, following the worked example of `branch-discipline` D-2; `DUPLICATE` is one line per extra branch or worktree · stage 2 · undo: drop the exclusion in `census.classify`.
2026-12-16 · D-11 · Stage 2 takes no claim at Prepare, since `worktree_claim.py` is built in its task 2.6 · undo: none; stage 3 onward takes it.
2026-12-16 · D-12 · The census prints the stale-remote line on stdout before the findings, also under `--summary` · stage 2 · undo: move it to stderr in `census.main`.
