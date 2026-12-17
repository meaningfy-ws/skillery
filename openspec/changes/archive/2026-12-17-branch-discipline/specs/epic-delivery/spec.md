## ADDED Requirements

### Requirement: The close removes the EPIC's branches and worktrees

After the archive PR of an EPIC merges, the lead SHALL run the close-out of `meaningfy-git-workflow`
and the Assessment session SHALL no longer clean up branches or worktrees; it SHALL run the census
(DEC-3, DEC-4, DEC-9).

#### Scenario: The EPIC is archived

- **WHEN** the archive PR of EPIC `x` has merged
- **THEN** the lead runs the close-out for `x`, and a later census reports nothing for `x`

### Requirement: Branch and worktree mechanics are cited, not restated

`epic-delivery` SHALL point to `meaningfy-git-workflow` for the location, the names, the resync after
a stage merge and the task branches of parallel builders, and SHALL state none of them itself
(DEC-5, DEC-9, DEC-10).

#### Scenario: A stage with parallel builders

- **WHEN** a stage runs two builders at once
- **THEN** the brief of each names its task branch and child worktree as `meaningfy-git-workflow` defines them
