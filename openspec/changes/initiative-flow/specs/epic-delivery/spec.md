## ADDED Requirements

### Requirement: An EPIC is delivered on its own branch
Each EPIC SHALL be delivered from its first stage to its archive on its own branch, named by
`meaningfy-git-workflow`, in its own worktree, started from `develop` once its PLAN is there and its
`Starts after:` is met; every stage's pull request SHALL come from that branch, and EPICs whose turn
has come MAY run in parallel. Prepare SHALL first confirm the session is on the branch the hand-over
note names. A stage after the first SHALL start by fast-forwarding the branch to `develop`, rebasing
when that refuses, and starting the branch afresh from `develop` in a repository that squashes. The
assessment session SHALL delete only the branches and worktrees of archived EPICs (initiative-flow
DEC-2, DEC-3, DEC-4; X-16).

#### Scenario: An assessment between two stages
- **WHEN** an assessment session runs after stage 1 of an EPIC merged and before stage 2
- **THEN** it leaves that EPIC's branch and worktree in place

#### Scenario: Two EPICs in parallel
- **WHEN** two EPICs that start after none are ready
- **THEN** each lead works on its own branch in its own worktree, and the second to land rebases

#### Scenario: The second stage starts
- **WHEN** stage 1 merged and the stage 2 session opens in the EPIC's worktree
- **THEN** it fast-forwards the branch to `develop` and continues on the same branch

#### Scenario: A repository that squashes
- **WHEN** the repository merges by squash and stage 1 merged
- **THEN** stage 2 starts the branch afresh from `develop`, because every commit of stage 1 is merged

### Requirement: What the next session needs is a file on the branch
What the next session or agent needs SHALL be written in a file on the branch: the change's
`handover.md`, `tasks.md`, `inputs/`, `evidence/` and the roadmap. A commit message or pull request
body SHALL trace and point to them and SHALL NOT hold the only copy of a decision or a next step
(initiative-flow DEC-5; X-17).

#### Scenario: A fresh session after an idle reset
- **WHEN** a session is given only the hand-over Prompt and the branch
- **THEN** it reaches the next brief without reading a pull request body or a commit message

#### Scenario: A next step written only in the pull request
- **WHEN** a lead writes the next step in the PR body and not in `handover.md`
- **THEN** the hand-over is incomplete and the step is added to `handover.md` before the merge

### Requirement: A PLAN planned ahead is re-read at its first stage
When an EPIC's PLAN was gated before an EPIC it starts after was archived, stage 1's Prepare SHALL
re-read the PLAN against that EPIC's archived `design.md` and Delivery decisions; a change inside the
PLAN SHALL be a `D-n`, and one that breaks the bet SHALL be a stop with a logged re-shape
(initiative-flow DEC-11).

#### Scenario: A field renamed by the predecessor
- **WHEN** the archived predecessor named a catalogue field differently from the PLAN's task
- **THEN** the lead records a `D-n` with the new name and briefs the task with it

#### Scenario: A predecessor that removed what the EPIC builds on
- **WHEN** the archived predecessor dropped the capability the EPIC's outline needs
- **THEN** the stage stops before any brief and the re-shape is logged

### Requirement: A pull request names the change folders it touches
A pull request that adds, edits or archives a change folder SHALL name `openspec/changes/<id>` for
each such folder in its body, and a CI check SHALL fail while one is unnamed and run again when the
body is edited; the event filter of the bot that starts stages relies on that text (initiative-flow
DEC-15, DEC-16, DEC-17).

#### Scenario: A shaping PR that names no folder
- **WHEN** a pull request adds `openspec/changes/hook-driven-sessions/proposal.md` and its body does not name `openspec/changes/hook-driven-sessions`
- **THEN** the check fails, naming `hook-driven-sessions`, and passes once the body is edited to name it

#### Scenario: A back-merge
- **WHEN** a pull request touches no file under `openspec/changes/`
- **THEN** the check passes whatever the body says

### Requirement: A hand-over's Open lists blockers only
A hand-over note's *Open* SHALL list only what blocks the next stage, or "none"; checks the owner
makes after the fact SHALL stay in `tasks.md` *Open todos* and not be listed under *Open*, because
an unattended start of the next stage reads *Open* (initiative-flow DEC-18).

#### Scenario: A sign-off that does not block
- **WHEN** a stage ends with the owner's scenario sign-off still to do and nothing else pending
- **THEN** *Open* reads "none" and the sign-off stays an unticked item in `tasks.md` *Open todos*

#### Scenario: A question that blocks
- **WHEN** the next stage needs the owner's choice between two libraries
- **THEN** *Open* names the question with its options and recommendation, and the next stage does not start

## MODIFIED Requirements

### Requirement: A pull request is watched and merged by one command
The Merge step SHALL hand the wait to one background command, awaited by its completion notice only
and stated once, in `epic-delivery`'s stage loop. Under `merge-on: ci` the command SHALL, in this
order: read the head commit of the pull request; wait for every workflow run of that commit; wait
for the pull request's checks; confirm that the commit has at least one run and that every run ended
in success, skipped or neutral; confirm that the pull request lists at least one check and that
every check passed or was skipped; and merge only that commit (`--match-head-commit`). A script of the
skill MAY do the waits and confirmations; the merge SHALL stay visible in the command. The
confirmations SHALL stand between the waits and the merge, because `gh pr checks
--watch` exits 0 when a newer push cancels the run before the new run reports (#283), a pipe
after the watch (`| tail`) hides its non-zero exit when no check is registered yet (#337), and the
pull request's checks can miss a queued workflow run (#407). Under `merge-on: local-gates`, the
default, the command is the one the `merge-policy` spec describes, no CI wait runs and no CI state
refuses the merge. At step 6 only, after the hand-over note is committed and the approval (or the grant) is
given, and where the repository has required checks, `gh pr merge <n> --auto --merge` MAY run in its
place, so that the platform merges when the checks pass. No merge command SHALL delete the EPIC's
branch: the next stage continues on it, and the assessment session deletes the branches and
worktrees of archived EPICs (initiative-flow DEC-3). The
`--auto` form SHALL NOT run when the pull request opens. The lead SHALL NOT re-read a running
task's output. On a non-zero exit the lead SHALL first run `gh pr view <n> --json
state,mergeStateStatus`, `gh pr checks <n>` and `gh run list --commit <sha>` to tell a red check, a check or run not yet registered or
still running, a refused merge and a merge already done. The merge method SHALL follow the
repository's own. Without the developer's grant for the EPIC, the developer SHALL approve the
merge before the command runs (lean-delivery D-23). A fix after a red check SHALL be committed
before the hand-over note, the note re-committed as the last commit, and the command run again
(lean-delivery DEC-6, D-7, D-24; issues #283, #337, #407; delivery-economy DEC-9, D-2; stage-sessions DEC-4).

#### Scenario: Green checks
- **WHEN** at step 6 the hand-over note is committed, the approval or grant is given, and the repository has required checks
- **THEN** the lead runs `gh pr merge <n> --auto --merge` once, in place of the watch-and-merge command, and the platform merges when the checks pass and keeps the branch

#### Scenario: A stage merge keeps the branch
- **WHEN** stage 1 of a three-stage EPIC merges
- **THEN** the EPIC's branch still exists and stage 2's session continues on it

#### Scenario: No auto-merge
- **WHEN** the repository has no auto-merge and the head commit lists its first workflow run
- **THEN** the lead starts the one background watch-and-merge command and its notice is the only wait

#### Scenario: A running watch
- **WHEN** the background command is still running
- **THEN** the lead reads none of its output until the completion notice arrives

#### Scenario: No check registered yet
- **WHEN** under `merge-on: ci` the command starts before the head commit lists any workflow run or the pull request any check
- **THEN** the command looks once more after a minute; when there is still none, nothing is merged, it exits non-zero, and the lead starts it again, at most three times before asking the developer

#### Scenario: A queued workflow beside a passing third-party check
- **WHEN** under `merge-on: ci` the pull request lists one passing secret-scanner check and the head commit's CI workflow is still queued
- **THEN** the command waits for that run and merges only when it succeeded

#### Scenario: A run cancelled by a newer push
- **WHEN** under `merge-on: ci` the hand-over note is pushed while CI runs, the first run is cancelled and the watch exits 0 before the new run reports
- **THEN** the command finds the cancelled run or the changed head commit, nothing is merged, and the command exits non-zero

#### Scenario: No merge authority granted
- **WHEN** the developer has granted no merge authority for the EPIC
- **THEN** the lead asks the developer to approve the merge before either command runs

#### Scenario: A red check
- **WHEN** the repository says `merge-on: ci` and a check fails
- **THEN** nothing is merged and the lead reads the pull request's state and the failing check

#### Scenario: A red check under local-gates
- **WHEN** the repository merges on `local-gates` and a CI run is red
- **THEN** the command prints `ci: red (advisory)` and merges, and the red run is a follow-up

#### Scenario: A fix after a red check
- **WHEN** under `merge-on: ci` a check fails and that failure is fixed
- **THEN** the fix is committed, the hand-over note is re-committed as the last commit, and the command runs again
