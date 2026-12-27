## MODIFIED Requirements

### Requirement: The hand-over check reads a pull request
Given `--pr <n> --repo <owner/name>`, the check SHALL read a stage pull request's head on GitHub (a merged
one: next requirement) and add the rule that the last commit that is not a merge changes only the note and
the roadmap page. A stage touches one change folder outside `archive/`, whose `tasks.md` exists at the
head, and adds neither `tasks.md` nor `design.md`. Of the others, only an archived note is checked. Exit
codes: 0 clean or not checked, 1 problems, 2 usage or read error (D-1, D-12).

#### Scenario: A note that is not the last commit
- **WHEN** `--pr` names a stage pull request whose head commit changes `skills/x/SKILL.md` after the note
- **THEN** the script names the last-commit problem and exits 1

#### Scenario: The base branch merged in after the note
- **WHEN** the head of an open or merged stage pull request is a merge of the base branch and the commit before it is a valid hand-over
- **THEN** the script prints nothing and exits 0

#### Scenario: A plan pull request is not a stage
- **WHEN** `--pr` names a pull request that adds `tasks.md` and `design.md` of a change
- **THEN** the script prints `not a stage PR: #<n>` and exits 0

#### Scenario: Two changes in one pull request
- **WHEN** `--pr` names a pull request touching two change folders outside `archive/`
- **THEN** the script prints `cannot read PR #<n>: ...` and exits 2

## ADDED Requirements

### Requirement: The hand-over check reads an archived note
Given `--pr` and a pull request that moves one change to `openspec/changes/archive/<date>-<id>/`, or adds it
there with its `tasks.md`, the check SHALL apply the rules of a valid hand-over to the archived note, except
that Prompt need not name the change folder. It SHALL NOT apply the last-commit rule. It SHALL read a merged
pull request on its base branch (#1134, `archived-handover-check` DEC-3 to DEC-6). A pull request that is
also a stage of another change SHALL be checked as that stage only.

#### Scenario: A closing note passes
- **WHEN** `--pr` names a pull request that archives a change whose build boxes are all ticked and whose note is valid but for a Prompt that reads "none"
- **THEN** the script prints nothing and exits 0

#### Scenario: A wrong archived note is named
- **WHEN** the archived note cites `D-7`, absent from the archived `design.md` and decisions log
- **THEN** the script names `D-7` and exits 1

#### Scenario: Another open change is touched too
- **WHEN** the archive pull request with a wrong note also adds the proposal of another change
- **THEN** the script names the problem of the archived note and exits 1

#### Scenario: An archived note corrected after the merge
- **WHEN** the archive pull request is merged, its note is wrong at the head and valid on the base branch
- **THEN** the script prints nothing and exits 0

#### Scenario: A change delivered and archived in one pull request
- **WHEN** every file of the change is new under `openspec/changes/archive/<date>-<id>/` and its note is valid
- **THEN** the script prints nothing and exits 0

### Requirement: An archive pull request is not a stage
A pull request that archives a change SHALL NOT count as a stage for the stop gate and the feed. When the
archived folder has no note or no `tasks.md`, the check SHALL print `not a stage PR: #<n>` and exit 0
(`archived-handover-check` DEC-1, DEC-2).

#### Scenario: An archived change without a note
- **WHEN** `--pr` names a pull request whose archived folder has no `handover.md`
- **THEN** the script prints `not a stage PR: #<n>` and exits 0

#### Scenario: The hooks see no stage
- **WHEN** the stop gate or the feed looks up a pull request that archives a change with a wrong note
- **THEN** it says nothing about that note
