---
kind: rule
id: P-0012
type: constraint
strength: hard
status: active
scope:
  - activity:delivery
when: creating or using a git worktree in this repository
do: put it at <repo>/.worktrees/<id> when git creates it, and in Orca's own folder when Orca creates it, named <id> either way; never under any other path
because: "one place per tool: spike L-1 (Orca 1.4.310) found that orca worktree create ignores the Worktree Location, so the owner's .worktrees rule holds for git-made worktrees and Orca keeps its own folder for the ones it makes (roadmap-lead D-9, task 7.4)"
source: 2026-12-15 owner rule; amended by roadmap-lead task 7.4 on the spike result L-1 (D-9)
added: 2026-12-15
approved: 2026-12-15
last_confirmed: 2026-12-15
private: false
---
