## MODIFIED Requirements

### Requirement: Builders own their quality
A builder SHALL work test-first and SHALL report each gate run with its command, exit code, test
counts and duration. While working it SHALL run only narrow checks: the edited test file and lint,
never a lane or a folder. Before reporting, a builder in its own worktree (alone, or after other builders) SHALL run the project's
task gate once. That gate is, by default, the tests the change selects plus the non-test checks.
Without a selection, it is the test files the task edited or added plus the non-test checks,
unless the project's `AGENTS.md` names another gate. A builder that runs in parallel with other
builders in one worktree SHALL run its narrow checks and the non-test checks only. It SHALL report, and not fix, a
red check on a file outside its scope. The builder's task-gate report SHALL be its verification;
it SHALL NOT run the gate a second time to prove the claim.

The lead SHALL read the diff and the report, and SHALL name a trigger in the commit body for every
check it runs:
- **T1**, a report incomplete or contradicting the diff: the lead returns the report for the
  missing field or log path, and re-runs tests only when the log is missing or contradicts the
  diff in a way that changes the outcome. Non-test checks may be re-run.
- **T2**, parallel builders touched a shared file: the lead runs only the tests that file selects.
- **T3**: the full gates after the fix pass.

The lead SHALL give its own worktree and a normal task gate to the riskiest task named in Prepare,
and to a task it records as needing early feedback. Applying the principle *A check runs only when
its result is uncertain* (`test-strategy`) (lean-delivery DEC-4; epic-delivery-test-gates DEC-3 to
DEC-8).

#### Scenario: A complete report
- **WHEN** a builder's report names every gate run with its fields and agrees with the diff
- **THEN** the lead commits the task without running any check

#### Scenario: A report that contradicts the diff
- **WHEN** the diff adds two tests and the reported count is unchanged
- **THEN** the lead returns the report and re-runs the tests, because the outcome is in doubt, and the commit body names T1

#### Scenario: A formatting-only fix after a green gate
- **WHEN** a builder's report shows a green task gate with its log, followed by a one-space formatting fix
- **THEN** the lead re-runs at most the non-test checks and runs no test

#### Scenario: Parallel builders touched a shared file
- **WHEN** two builders' diffs both change `tests/conftest.py`
- **THEN** the lead runs only the tests that file selects, not the task gate, and the commit body names T2

#### Scenario: Builders in a shared worktree
- **WHEN** four builders share one worktree and one of them edits the root `conftest.py`
- **THEN** no builder runs a test gate, each runs its narrow and non-test checks, and the stage's tests run once in the lead's full gates at Challenge

#### Scenario: A red check on another builder's file
- **WHEN** a builder in a shared worktree sees lint fail on a file outside its task
- **THEN** it reports the failure, does not edit the file, and its report is not blocked

#### Scenario: A project with no selection
- **WHEN** a project has no change-based selection and its `AGENTS.md` names no task gate
- **THEN** a builder's task gate runs the test files the task edited or added plus the non-test checks
