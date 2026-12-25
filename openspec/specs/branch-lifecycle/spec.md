# branch-lifecycle Specification

## Purpose

How a branch lives and dies: one EPIC has one branch and one worktree; a census lists stray
branches; a claim stops two sessions writing one worktree; a close-out removes finished work and
nothing else; and roadmap pages merge without conflict.
## Requirements
### Requirement: One EPIC, one branch, one worktree, in one place
A live EPIC `<id>` (a change folder under `openspec/changes/` that is not archived) SHALL have at
most one EPIC branch, `feature/<id>`, and one EPIC worktree, named `<id>`. The worktree SHALL be at
`<repo>/.worktrees/<id>` for every tool, Orca included, unless the spike check L-1 fails, in which
case it SHALL be in the one place P-0012 names for that tool (`branch-discipline` DEC-1). Branch names
SHALL use only the prefixes `feature/`, `release/` and `hotfix/` (`branch-discipline` DEC-11).

#### Scenario: Orca creates an EPIC worktree
- **WHEN** Orca creates a worktree named `branch-discipline` for skillery
- **THEN** it is at `<repo>/.worktrees/branch-discipline`, on the branch `feature/branch-discipline`

#### Scenario: A second branch for a live EPIC
- **WHEN** `feat/x` is created while `feature/x` exists for the live EPIC `x`
- **THEN** the census reports `feat/x` as a duplicate of `feature/x` and as a forbidden prefix

### Requirement: Task branches for parallel builders only
A stage with one builder SHALL work on `feature/<id>` in the EPIC worktree. A stage that runs
builders in parallel SHALL give each a task branch `feature/<id>-t<n>-<m>` off `feature/<id>`, in a
child worktree `<id>--t<n>-<m>`. The lead SHALL merge each task back through a PR into `feature/<id>`
whose body names `openspec/changes/<id>`, with a merge commit and `--delete-branch`, and SHALL remove
the child worktree.

#### Scenario: A parallel stage
- **WHEN** stage 2 of EPIC `x` runs tasks 2.1 and 2.2 in parallel
- **THEN** each has its own branch `feature/x-t2-1` and `feature/x-t2-2`, each returns by a PR into
  `feature/x`, and after the stage merges neither branch nor child worktree remains

#### Scenario: A task branch left behind
- **WHEN** the stage PR of stage 2 has merged and `feature/x-t2-1` still exists
- **THEN** the census reports it as a task branch whose stage merged

### Requirement: The census reports strays and never deletes
`make branches` SHALL list every worktree, local branch and remote branch not accounted for by a
live change, an open PR, a release or hotfix in flight, or `develop`, `main` and `releases`, and
every worktree with an unpushed commit or a dirty tree. It SHALL read `git worktree list`, never a
fixed path, and SHALL change no branch, worktree or remote (it may refresh remote-tracking refs). It
SHALL run at the bot's session start and in the Assessment session.

#### Scenario: A clean repository
- **WHEN** every branch and worktree belongs to a live change or a base branch, and none has an
  unpushed commit or a dirty tree
- **THEN** the census prints one line saying so and exits 0

#### Scenario: The branch of an archived EPIC
- **WHEN** `feature/x` exists on the remote and `x` is archived
- **THEN** the census reports `feature/x` as the branch of an archived EPIC

#### Scenario: Work that exists only locally
- **WHEN** a worktree's branch has a commit that is on neither its remote nor `develop`
- **THEN** the census reports the worktree, its branch and the number of unpushed commits

### Requirement: The close-out at archive leaves nothing behind
After an EPIC's archive PR merges, the lead SHALL remove its EPIC worktree and any task worktree,
delete its local and remote branches, and prune. It SHALL refuse, and name why, when any of them
holds a commit missing from both its remote and `develop`, or has a dirty tree.

#### Scenario: A clean close
- **WHEN** EPIC `x` is archived and `feature/x` is pushed and merged
- **THEN** the close-out removes the worktree `x` and deletes `feature/x` locally and on the remote

#### Scenario: Unpushed work at close
- **WHEN** EPIC `x` is archived and its worktree holds one unpushed commit
- **THEN** the close-out deletes nothing and names the worktree and the commit

### Requirement: Generated roadmap pages merge without conflict
A merge that touches `docs/development/roadmap.html` on both sides SHALL take the generator's output on
the merged inputs.

#### Scenario: Two EPICs change the roadmap
- **WHEN** two branches each change a change folder and regenerate the roadmap, and one is merged
  into the other
- **THEN** the merge completes without a conflict and the page equals the generator's output

### Requirement: A merge driver and hooks regenerate the roadmap page
A merge driver that `make worktree-setup` installs SHALL keep the current side so the
merge raises no conflict, and the hooks it installs SHALL put the regenerated page into the merge commit
once every input is merged: `post-merge` for a merge `git merge` completes, `pre-commit` for a merge
concluded by `git commit`, and `pre-merge-commit` to stop a merge whose generator fails.

#### Scenario: A merge concluded by git commit
- **WHEN** a merge that changes the roadmap page on both sides is concluded by `git commit` with the
  driver and hooks installed
- **THEN** the merge raises no conflict on the page and the merge commit holds the regenerated page

### Requirement: A roadmap merge that cannot regenerate does not commit silently
When the driver or the hooks are not installed, or the generator fails, the merge SHALL leave a normal
conflict or stop before the commit.

#### Scenario: The generator fails
- **WHEN** the generator exits non-zero while the merge commit is being prepared
- **THEN** the merge commit is not made and the output names the generator's error

#### Scenario: The driver is not installed
- **WHEN** two branches change the roadmap page and `make worktree-setup` was never run
- **THEN** the merge leaves a normal conflict on the page

### Requirement: A fresh worktree can run the gates
`make worktree-setup` SHALL make a fresh worktree able to run `make roadmap` and `make validate`,
by linking `.venv` and `node_modules` from the main checkout, and SHALL install the merge driver. It
SHALL be skillery's Orca repo setup hook.

#### Scenario: A new worktree
- **WHEN** a worktree is created and `make worktree-setup` runs in it
- **THEN** `make roadmap` succeeds there and the roadmap merge driver is configured

### Requirement: One writer per worktree
A session SHALL take the worktree claim before its first write and release it at its end. The claim
SHALL record its kind and an optional task (`take stage --task 2.1`), and `show --json` SHALL print
it as JSON. A live claim held by another session SHALL stop the taker with one line naming the
holder (`branch-discipline` DEC-13, DEC-7, D-2).

#### Scenario: A claim records its task
- **WHEN** a session runs `take stage --task 2.1` on a free worktree and then `show --json`
- **THEN** the JSON names kind `stage` and task `2.1`

#### Scenario: A live claim stops a second taker
- **WHEN** a shaping session holds the claim on worktree `x` and a stage session tries to take it
- **THEN** the stage session stops with one line naming the shaping session and writes nothing

#### Scenario: A dead claim over a clean tree
- **WHEN** the holder's process has ended, no agent is at work there and the worktree has no uncommitted changes
- **THEN** a new session takes the claim

#### Scenario: A dead claim over a dirty tree
- **WHEN** the holder's process has ended, no agent is at work there and the worktree has uncommitted changes
- **THEN** the take is refused and the census reports `STALE-CLAIM` for the worktree

#### Scenario: Two sessions take at once
- **WHEN** two sessions take the claim on a free worktree at the same moment
- **THEN** exactly one holds it and the other stops naming it

#### Scenario: A resumed session
- **WHEN** a session holding the claim is resumed with a new process over a dirty tree
- **THEN** it re-takes its own claim

#### Scenario: Close-out over a live claim
- **WHEN** the close-out of `x` runs while another session holds the claim on worktree `x`
- **THEN** it deletes nothing and names the holder

### Requirement: A claim outlives the process that took it
The claim SHALL record the session id the runtime gives, and that session SHALL be able to release it
in a later turn, under another process. On Linux a claim whose process has ended SHALL stay live while
another agent process of its session, or one working in its worktree or a task worktree of it, runs on
the host.

#### Scenario: A release in a later turn
- **WHEN** a session takes the claim, its process ends, and it runs `release` under a new process
- **THEN** the claim is released, and another session's `release` with the same holder string is refused

#### Scenario: A lead hands off to a worker
- **WHEN** the holder's process has ended and a worker's process runs in the worktree
- **THEN** another session's take is refused, and after the worker ends the claim is dead

### Requirement: A dead plan or stage claim is taken over only over a clean tree
For kinds `plan` and `stage`, a dead holder's claim SHALL be taken over only over a clean tree,
whatever the holder string, because every bot session shares one; over a dirty tree the take SHALL be
refused, except by its own holder resuming (D-2, DEC-7).

#### Scenario: Bot sessions share a holder string
- **WHEN** a dead `stage` claim has the same holder string as the new bot session and the tree is dirty
- **THEN** the take is refused, and over a clean tree it is taken over

### Requirement: The shaping session releases its claim before its PR
A shaping session SHALL end by commit, push, release, then open the PR as a draft (D-2).

#### Scenario: A shaping session ends
- **WHEN** a shaping session has committed and pushed its work
- **THEN** it releases the claim and then opens the PR as a draft

