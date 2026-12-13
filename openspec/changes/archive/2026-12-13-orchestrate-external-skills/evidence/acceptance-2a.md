# Acceptance demo, stage 2a (2026-12-13, on `2142d96e`)

Run by the lead (tasks.md, "Acceptance demo 2a"); the owner's verdict is recorded below.

1. Real tree, `python -m tools.repo_lint | grep -c orchestration_coverage`: `0` (no
   `skills/skill-orchestration`, the check is silent).
2. Scratch worktree with a bare `skills/skill-orchestration/SKILL.md`, a one-row
   `references/meaningfy-core.md` (`technical-writing`; `technical-documentation`), and a new
   `skills/demo-new-skill/` with no row: 81 `orchestration_coverage` lines, among them
   `skill-orchestration: skills/demo-new-skill is in no row`. `technical-writing` and
   `technical-documentation`, both in the row, are not reported. The scratch worktree was removed.

Owner verdict: accepted (2026-12-13).
