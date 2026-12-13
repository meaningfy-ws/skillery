# merge-policy Specification

## Purpose
How a repository says a merge is earned, on green CI or on the lead's pasted local gates, whether
CI runs every lane, and what an unattended session does with a question that is the developer's.
Created by `delivery-economy` (stage 1, PR #459); `epic-delivery` holds the commands.
## Requirements
### Requirement: A repository states how a merge is earned
A repository SHALL state its merge policy, if it has one, in its `AGENTS.md` or its rules with two
keys: `merge-on: ci | local-gates` and `ci-lanes: all | partial`. The lead SHALL read both in
Prepare and write them in the stage's pull request body. A missing key SHALL mean its default, `ci`
and `partial`. A value outside the list, or two places that disagree, SHALL be treated as the
default and reported to the developer. A grant MAY set `merge-on` for one EPIC; it is recorded as a
`D-n` and named in the pull request body (DEC-9, D-1).

#### Scenario: A repository that says nothing
- **WHEN** neither `AGENTS.md` nor the rules name `merge-on` or `ci-lanes`
- **THEN** the lead works with `ci` and `partial`, which is the behaviour before this change

#### Scenario: An unknown value
- **WHEN** `AGENTS.md` says `merge-on: none`
- **THEN** the lead uses `ci` and tells the developer the value is not one of the two

#### Scenario: Two places disagree
- **WHEN** `AGENTS.md` says `merge-on: ci` and a rule says `merge-on: local-gates`
- **THEN** the lead uses `ci` and reports the disagreement with both places named

### Requirement: Under local-gates the pasted gate result earns the merge
Under `merge-on: local-gates` the lead SHALL merge on the full-gates result pasted in the pull
request body, without waiting for CI. The result SHALL name the commit it ran on, and the merge
command SHALL refuse when any file other than the change's `handover.md` differs between that commit
and the head. The merge report SHALL say that CI did not run or was not waited for. The same
command SHALL refuse on a check that ran and failed, on a missing required review and when it cannot
read either; a GitHub Actions job that failed before its first step did not run and SHALL NOT stop
the merge (DEC-9, D-2).

#### Scenario: CI cannot run
- **WHEN** the repository says `merge-on: local-gates`, the pasted result is green on the commit before the hand-over note, and the Actions jobs failed with no step because of billing
- **THEN** the lead merges, and its report says that CI did not run

#### Scenario: The code moved after the gates
- **WHEN** a source file changed after the commit the pasted result names
- **THEN** the merge command refuses, and the lead runs the full gates again

#### Scenario: A check ran and failed
- **WHEN** the repository says `merge-on: local-gates` and a secret scanner's check is red
- **THEN** nothing is merged and the lead reads the failing check

#### Scenario: A required review is missing
- **WHEN** the repository says `merge-on: local-gates`, the gates are green and a required review has not been given
- **THEN** nothing is merged and the lead asks the developer for the review

### Requirement: Under ci-lanes all the full run after the fix pass is CI
Under `merge-on: ci` with `ci-lanes: all` the lead SHALL NOT run the local full gates after the fix
pass; it SHALL run the failing tests, the selected tests and the non-test checks, and the workflow
runs on the head commit SHALL be the full run. The full gates before the pull request SHALL stay.
Under `merge-on: local-gates` the full gates after the fix pass SHALL run whatever `ci-lanes` says,
and a repository that states `local-gates` with `all` SHALL be told that `all` has no effect (DEC-9, D-3).

#### Scenario: CI runs every lane
- **WHEN** a stage of a repository with `ci-lanes: all` ends its fix pass
- **THEN** the lead runs the selected tests and the non-test checks, pushes, and merges only after every run on the head commit succeeded

#### Scenario: CI skips a lane
- **WHEN** a repository says nothing, or `ci-lanes: partial`
- **THEN** the local full gates run once after the fix pass, as before

#### Scenario: Both exceptions at once
- **WHEN** a repository states `merge-on: local-gates` and `ci-lanes: all`
- **THEN** the local full gates run after the fix pass and the lead reports that `all` has no effect

### Requirement: An unattended escalation stops the stage
When a question that is the developer's arises and the session is unattended, the lead SHALL stop the
stage before the merge, write the question with its options and recommendation under *Open* in
`handover.md`, commit and end the session. A session SHALL count as unattended when the developer
said so or when it runs with no person to answer (a scheduled or non-interactive run). The lead MAY proceed only when
the PLAN or the grant marks that item `reversible` and names the undo; it SHALL then take the
recommendation and record it as a `D-n` with the undo. It SHALL NOT proceed, whatever the mark, on
anything that leaves the company. A merge grant alone SHALL NOT be such a mark (DEC-10, D-4).

#### Scenario: The default is to stop
- **WHEN** a PLAN check that goes to the owner fails twice in an unattended session that holds a merge grant
- **THEN** nothing is merged, `handover.md` holds the question with options and a recommendation under *Open*, and the session ends

#### Scenario: A reversible item
- **WHEN** the PLAN marks the item `reversible: undo by reverting the mapping file`
- **THEN** the lead takes the recommendation, records a `D-n` with that undo, and the stage goes on

#### Scenario: Something that leaves the company
- **WHEN** the item is a message to a client and the grant marks it reversible
- **THEN** the lead stops all the same

