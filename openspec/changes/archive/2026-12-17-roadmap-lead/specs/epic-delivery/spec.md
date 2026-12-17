## ADDED Requirements

### Requirement: The close holds the acceptance report
The Close of the stage loop SHALL write the acceptance report to `evidence/acceptance-report.md`
(eight sections, plain British English, two pages, with the demo rule of
`verification-validation.md`) and open it as the PR `docs: <id> acceptance report`, which the lead
SHALL NOT merge (DEC-10, D-8).

#### Scenario: The last stage merges
- **WHEN** the last stage of EPIC `x` has merged and the precheck prints `x close - close`
- **THEN** the lead opens the PR `docs: x acceptance report` and ends without merging it

#### Scenario: The report is unanswered
- **WHEN** the close PR is open and the owner has not replied
- **THEN** the EPIC reads as live and no session is started for it

### Requirement: Accept and reject close the EPIC
On `accept <id>` the lead SHALL add `evidence/acceptance.md`, merge the close PR, run the docs stage,
then the archive, then the close-out. On `reject <id>: ...` it SHALL log the rejection in
`evidence/decisions-log.md` and plan a fix stage (DEC-10, D-8).

#### Scenario: The owner accepts
- **WHEN** the owner replies `accept x`
- **THEN** the lead merges the close PR, runs the docs stage, the archive and the close-out, in that order

#### Scenario: The owner rejects
- **WHEN** the owner replies `reject x: demo fails`
- **THEN** the lead logs the rejection and plans a fix stage, and archives nothing

### Requirement: The close-out follows the archive
After the archive PR of an EPIC merges, the lead SHALL run the close-out of `meaningfy-git-workflow`,
and the Assessment session SHALL run the census and no cleanup (`branch-discipline` DEC-3, DEC-4).

#### Scenario: The EPIC is archived
- **WHEN** the archive PR of `x` has merged
- **THEN** the lead runs the close-out for `x`, and a later census reports nothing for `x`

### Requirement: Branch mechanics in the delivery method are cited
`epic-delivery` SHALL point to `meaningfy-git-workflow` for the location, the names, the resync after
a stage merge and the task branches of parallel builders, and SHALL state none of them itself.

#### Scenario: A stage with parallel builders
- **WHEN** a stage runs two builders at once
- **THEN** the brief of each names its task branch and child worktree as `meaningfy-git-workflow` defines them

### Requirement: Prepare takes the claim before updating
At Prepare the lead SHALL create `.worktrees/<id>` if missing, take the worktree claim (kind `stage`,
with the task), and only then update the worktree. It SHALL release the claim after the hand-over
push and before `gh pr merge` (D-6).

#### Scenario: The claim is refused
- **WHEN** another session holds a live claim on `.worktrees/x`
- **THEN** the lead ends with one line naming the holder and writes nothing
