# Seed: two writers in one worktree, 2026-12-16

Secondary, never groomed or deleted. This is the failure record behind DEC-13.

## What happened

| Time (UTC) | Event | Source |
|---|---|---|
| 13:49 | The shaping session opened #607 (`docs: shape the branch-discipline EPIC`) | `gh pr list` |
| 13:49 | `skillery-lead` "Plan shaped EPICs" run 27 started a planner for `branch-discipline` | `orca automations runs` |
| 14:05 | The shaping session opened #609 (`docs: shape the roadmap-dates EPIC`) while its `make validate` result was still unread | `gh pr list` |
| 14:05 | Run 28 started a planner "in the existing `feature/roadmap-dates` worktree rather than a new child, because the repo rule is one worktree per EPIC" | run 28 output |
| 14:09 | "Fix failed CI on a stage PR" run 53 fired on #609's red check | `orca automations runs` |
| after | The shaping session fixed a failing test and committed in the same worktree. The planner was writing `design.md`, `tasks.md` and `specs/roadmap/spec.md` there, uncommitted. The session saw "file changed on disk" notices and avoided a clash only by staging its one file. | session record |

An earlier case of the same kind: in `branch-discipline`'s worktree, the planner rewrote
`specs/branch-lifecycle/spec.md` and added three spec deltas while the shaping session was answering
the owner. The shaping session held back its DEC-12 edit until the planner had committed.

## Why

- The bot read "PR opened" as "the shaping session is over". Nothing marks the end of a session.
- DEC-1 (one worktree per EPIC) correctly sent the planner into the existing worktree. Nothing says
  who may write there at that moment.
- `orca-binding` DEC-20's claim guards the start of a stage only, not planning or shaping, and it
  is not built yet.
- The "Plan shaped EPICs" filter `contains="EPIC"` also wakes on PRs that only mention an EPIC
  (#604, #606). Each such run stops in one line, but costs one model call.

## Also seen

- #608 was opened and merged from `fix/stage-check-evidence-commit`, a forbidden prefix, an hour
  after the cleanup. The session cannot be identified: every session uses the owner's GitHub
  account.
