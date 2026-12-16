# Hand-over: roadmap-lead, stage 1 done (2026-12-16)

## Done
- Task 1.2: `skills/meaningfy-git-workflow/references/branch-lifecycle.md` written (location, names,
  EPIC branch, task branches, close-out, "One writer per worktree" with claim kinds and `--task`);
  each rule carries its id.
- Task 1.3: the branch prefix table in `meaningfy-git-workflow/SKILL.md` fixed (only `feature/`,
  `release/`, `hotfix/`) and a pointer to the reference added; `description` unchanged.
- Task 1.1: the spike ran (Orca 1.4.310), `evidence/spike.md`. L-2 verified; L-3 verified (the run
  record does not name the precheck's directory); L-5 partly (no `ORCA_HOOK_AGENT_PID`; the `claude`
  ancestor works); L-1 and L-4 refuted. Scratch automation, worktree and branch removed.

## Decided since the PLAN
- L-1 refuted: Orca created the scratch worktree under `~/orca/workspaces/agent-skills/`, not
  `<repo>/.worktrees`. Task 7.4 settles P-0012 on that result.
- L-4 refuted: `pr_merged` has no base filter, so task 7.1's precheck alone guards the base.

- The refuted rows are logged as `design.md` D-9: 7.4 amends P-0012 (undo: set the Worktree
  Location and repeat L-1); the precheck alone guards the base. `develop` merged in 2026-12-16.

## Open
None.

## Next
Stage 2 of `tasks.md` (the census and the claim; 2.1 first). The claim takes its pid from the first
`claude` ancestor.
