## ADDED Requirements

### Requirement: In a Critical project the tester reports surviving mutants
In a project whose tier is Critical, from LARGE up, the adversarial tester SHALL run
`make mutate-changed` in its run right after the riskiest task, on that task's diff; a MEDIUM
EPIC SHALL get the run only by a recorded `D-n`. Its report SHALL hold one row per survivor the
target prints, each ending as killed (the name of the new test the tester wrote), equivalent (a
non-empty reason) or open. A report without these rows, or with an equivalent row without a
reason, SHALL be returned by the lead as incomplete. The lead SHALL decide open rows under the
existing floor. Below the Critical tier no mutation run SHALL take place
(mutation-on-changed-code DEC-1, DEC-4, DEC-5).

#### Scenario: A survivor the tester kills
- **WHEN** the target prints a survivor and the tester writes a test that fails on that mutant
- **THEN** the report's row for it says killed and names the test

#### Scenario: An equivalent mutant
- **WHEN** a survivor only changes the text of a problem response's message
- **THEN** the report's row says equivalent with that reason, and the lead returns no report for it

#### Scenario: An equivalent row without a reason
- **WHEN** the tester's report holds a row "equivalent" with nothing after it
- **THEN** the lead returns the report as incomplete

#### Scenario: An open survivor
- **WHEN** the tester neither kills a survivor nor judges it equivalent
- **THEN** the row says open and the lead decides it under the floor

#### Scenario: A Standard project
- **WHEN** the tester runs on a stage of a Standard-tier project
- **THEN** it runs no mutation and its report holds no survivor rows

### Requirement: The tester may run two advisory steps in a Critical project
In a Critical-tier project the tester's brief SHALL offer two optional steps: CrossHair on the
contracted pure functions of the domain layer that the diff touches, and the tests under
beartype's import hook. A counterexample
or a type violation SHALL become a test the tester writes; a timeout or a tool error SHALL be one
report line. Neither step SHALL block the stage or run in production code
(mutation-on-changed-code DEC-7, DEC-8).

#### Scenario: A counterexample
- **WHEN** CrossHair finds a counterexample to a postcondition of a contracted domain function
- **THEN** the tester writes a test from it and reports the test

#### Scenario: A tool that fails to run
- **WHEN** CrossHair times out on a function
- **THEN** the report holds one line saying so, and the stage goes on
