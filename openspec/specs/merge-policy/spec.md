# merge-policy Specification

## Purpose
How a repository says a merge is earned, on green CI or on the lead's pasted local gates, whether
CI runs every lane, and what an unattended session does with a question that is the developer's.
Created by `delivery-economy` (stage 1, PR #459); `epic-delivery` holds the commands.

## Requirements

### Requirement: A repository states how a merge is earned
A repository SHALL state its merge policy, if it has one, in its `AGENTS.md` or its rules with two
keys: `merge-on: ci | local-gates` and `ci-lanes: all | partial`. The lead SHALL read both in
Prepare and write them in the stage's pull request body. A missing key SHALL mean its default, `local-gates`
and `partial`; `ci-lanes` SHALL matter only under `merge-on: ci`.

#### Scenario: A repository that says nothing
- **WHEN** neither `AGENTS.md` nor the rules name `merge-on` or `ci-lanes`
- **THEN** the lead works with `local-gates` and `partial`, and a repository that wants the merge to wait for CI says `merge-on: ci`

#### Scenario: ci-lanes under local-gates
- **WHEN** a repository says `merge-on: local-gates` and `ci-lanes: all`
- **THEN** `ci-lanes` has no effect and the lead reports that

### Requirement: Bad or conflicting merge policy values
A value of `merge-on` other than `ci` or `local-gates`, a value of `ci-lanes` other than `all` or
`partial`, or two places that disagree, SHALL be treated as the default and reported to the developer, except that
two places that disagree SHALL be resolved to `ci` and both reported. A grant MAY set `merge-on`
for one EPIC; it is recorded as a `D-n` and named in the pull request body (DEC-9, D-1; stage-sessions
DEC-4, D-2).

#### Scenario: An unknown value
- **WHEN** `AGENTS.md` says `merge-on: none`
- **THEN** the lead uses `local-gates` and tells the developer the value is not one of the two

#### Scenario: Two places disagree
- **WHEN** `AGENTS.md` says `merge-on: ci` and a rule says `merge-on: local-gates`
- **THEN** the lead uses `ci` and reports the disagreement with both places named

### Requirement: Under local-gates the pasted gate result earns the merge
Under `merge-on: local-gates` the lead SHALL merge on the full-gates result pasted in the pull
request body, without waiting for CI. The result SHALL name the commit it ran on, and the merge
command SHALL refuse when any file other than the change's `handover.md` differs between that commit
and the head (INV-1, INV-2). The same command SHALL still refuse on a missing required review and when it cannot read
the pull request or the head commit (DEC-4, D-2; DEC-9, D-2).

#### Scenario: The code moved after the gates
- **WHEN** a source file changed after the commit the pasted result names
- **THEN** the merge command refuses, and the lead runs the full gates again

#### Scenario: Only the note moved after the gates
- **WHEN** only `handover.md` differs between the commit the result names and the head
- **THEN** the merge command prints the `ci:` line and merges

#### Scenario: A required review is missing
- **WHEN** the repository says `merge-on: local-gates`, the gates are green and a required review has not been given
- **THEN** nothing is merged and the lead asks the developer for the review

### Requirement: A bad gate verdict is a named refusal
Under `merge-on: local-gates` the gate sha given to the merge command SHALL be 7 to 40 hexadecimal
characters with no `+dirty`, and the change id SHALL match `^[a-z0-9-]+$`; a missing, malformed or `+dirty` gate sha, a gate
commit absent from the local history (a rebase) and an id outside that pattern SHALL each be a named
refusal, never a usage error.

#### Scenario: No verdict
- **WHEN** the repository says `merge-on: local-gates` and the merge command receives no gate sha, or one that is not 7 to 40 hexadecimal characters
- **THEN** it refuses with a named refusal that says no verdict was given, and not with a usage error

#### Scenario: A rebased gate
- **WHEN** the gate commit the verdict names is not in the local history because the branch was rebased
- **THEN** the command refuses with a named refusal, and the lead runs the full gates again

#### Scenario: A dirty verdict
- **WHEN** the verdict names `@a1b2c3d+dirty`
- **THEN** the command refuses with a named refusal, since a dirty tree gates nothing

#### Scenario: An unsafe change id
- **WHEN** the change id is `../x` or has an upper-case letter
- **THEN** the command refuses with a named refusal

### Requirement: CI state never blocks a local-gates merge
Under `merge-on: local-gates` no CI state SHALL block the merge: a failed, missing or pending check
SHALL be printed as one line `ci: green|red|pending|none (advisory)` and reported in the pull request body,
and a red run SHALL become a follow-up. A check that must protect the merge SHALL live in the local
gates.

#### Scenario: CI cannot run
- **WHEN** the repository says `merge-on: local-gates`, the pasted result is green on the commit before the hand-over note, and the Actions jobs failed with no step because of billing
- **THEN** the lead merges, and its report says that CI did not run

#### Scenario: A check ran and failed
- **WHEN** the repository says `merge-on: local-gates`, the gates are green on the head and a secret scanner's CI check is red
- **THEN** the command prints `ci: red (advisory)`, the merge goes ahead, the pull request body reports the red check and the lead opens a follow-up

#### Scenario: A check is pending or missing
- **WHEN** the repository says `merge-on: local-gates` and the head commit has a pending run, or none
- **THEN** the command prints `ci: pending (advisory)` or `ci: none (advisory)` and merges

### Requirement: Under ci-lanes all the full run after the fix pass is CI
Under `merge-on: ci` with `ci-lanes: all` the lead SHALL NOT run the local full gates after the fix
pass; it SHALL run the failing tests, the selected tests and the non-test checks, and the workflow
runs on the head commit SHALL be the full run. The full gates before the pull request SHALL stay.
`ci-lanes: all` SHALL be for a public repository only: a private one runs no tests on CI.

#### Scenario: CI runs every lane
- **WHEN** a stage of a repository with `merge-on: ci` and `ci-lanes: all` ends its fix pass
- **THEN** the lead runs the selected tests and the non-test checks, pushes, and merges only after every run on the head commit succeeded

#### Scenario: CI skips a lane
- **WHEN** a repository says `merge-on: ci` with `ci-lanes: partial`
- **THEN** the local full gates run once after the fix pass, as before

### Requirement: Under local-gates the full gates run once per stage
Under `merge-on: local-gates` the full gates SHALL run once per stage before the pull request and
again after the fix pass only if the fix pass changed code, whatever `ci-lanes` says, and a
repository that states `local-gates` with `all` SHALL be told that `all` has no effect (DEC-9, D-3;
stage-sessions DEC-4).

#### Scenario: A local-gates fix pass that changed code
- **WHEN** a repository on `local-gates` ends a fix pass that changed a source file
- **THEN** the full gates run once more and the new verdict names the new head

#### Scenario: A local-gates fix pass that changed no code
- **WHEN** a repository on `local-gates` ends a fix pass that changed only the hand-over note
- **THEN** the full gates do not run again

#### Scenario: Both exceptions at once
- **WHEN** a repository states `merge-on: local-gates` and `ci-lanes: all`
- **THEN** the lead reports that `all` has no effect

### Requirement: An unattended escalation stops the stage
When a question that is the developer's arises and the session is unattended, the lead SHALL stop the
stage before the merge, write the question with its options and recommendation under *Open* in
`handover.md`, commit and end the session. A session SHALL count as unattended when the developer
said so or when it runs with no person to answer (a scheduled or non-interactive run).

#### Scenario: The default is to stop
- **WHEN** a PLAN check that goes to the owner fails twice in an unattended session that holds a merge grant
- **THEN** nothing is merged, `handover.md` holds the question with options and a recommendation under *Open*, and the session ends

### Requirement: When an unattended lead may proceed
In an unattended session, on a question that is the developer's, the lead MAY proceed only when the
PLAN or the grant marks the item the question is about `reversible` and names the undo; the lead SHALL then take the recommendation and record it as a `D-n` with the undo. It SHALL NOT proceed, whatever the mark, on
anything that leaves the company. A merge grant alone SHALL NOT be such a mark (DEC-10, D-4).

#### Scenario: A reversible item
- **WHEN** the PLAN marks the item `reversible: undo by reverting the mapping file`
- **THEN** the lead takes the recommendation, records a `D-n` with that undo, and the stage goes on

#### Scenario: Something that leaves the company
- **WHEN** the item is a message to a client and the grant marks it reversible
- **THEN** the lead stops all the same

### Requirement: A nightly clean run reports environment drift
A scheduled workflow SHALL run the full gates on the default branch, `main`, in a clean environment every night; "clean"
SHALL cover what the `validate` job covers, and the reasoning-engine and LinkML tests, which run only
locally, stay outside it. Its issue job SHALL need `validate` and `validate-spine`, run only on a
failure of a scheduled event, and hold `issues: write` at job level. The run
SHALL be advisory: it SHALL NOT block any merge (DEC-12, D-5).

#### Scenario: A red push build
- **WHEN** a push or pull request run of `validate` is red, not a scheduled one
- **THEN** the issue job does not run

### Requirement: The nightly issue job keeps one open issue
On a red run the issue job of the nightly workflow SHALL find the open issue by the title `nightly validate red` and the label `nightly` and comment on it, or create
it with that label when none is open, and SHALL NOT open a second issue while one is open.

#### Scenario: The first red night
- **WHEN** the nightly `validate` or `validate-spine` job is red and no open issue titled `nightly validate red` with the label `nightly` exists
- **THEN** the workflow creates that issue with the label and the failing verdict line

#### Scenario: A red night again
- **WHEN** the nightly run is red and an issue titled `nightly validate red` is already open
- **THEN** the workflow adds a comment to it and opens no second issue

#### Scenario: A green night
- **WHEN** the nightly run is green
- **THEN** no issue is created and no comment is added
