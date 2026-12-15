---
kind: rule
id: P-0012
type: constraint
strength: hard
status: active
scope:
  - activity:delivery
when: creating or using a git worktree in this repository
do: put it at <repo>/.worktrees/<change-name>, never under an Orca folder or any other path
because: "the owner's hard rule: all worktrees live under .worktrees; existing ones are named by change"
source: 2026-12-15 'all the worktree are under the <repo_name>/.worktree/<branchname> this is a hard rule'; name confirmed as change-name
added: 2026-12-15
approved: 2026-12-15
last_confirmed: 2026-12-15
private: false
---
