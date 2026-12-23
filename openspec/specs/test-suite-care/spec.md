# test-suite-care Specification

## Purpose
An existing test suite is kept small and quick without losing a specified feature: the
`test-suite-care` skill measures each test's cost, maps each test to the scenario it serves, and
proposes reductions in three classes that the owner decides. This capability covers the audit, its
scenario map, the classes of proposal and the developer's lanes a scaffolded project gets. UI suites
(deferred) and the assessment of checks that are not code (skipped) are outside it.
## Requirements
### Requirement: A test suite is reduced only against the features it serves, by the owner's decision
An audit of a test suite SHALL measure the cost of each test, SHALL map each test to the spec
scenario it serves or to "serves none", and SHALL report each proposed reduction with its evidence,
its saving and the scenario it touches. A test SHALL be merged or dropped only when its scenario
stays covered and the owner has approved the proposal. The audit SHALL NOT set a time target
(test-suite-care DEC-2, DEC-4, DEC-5).

#### Scenario: A redundant test
- **WHEN** the audit finds two tests that serve the same scenario and cover the same code
- **THEN** it proposes merging or dropping one, names the scenario and the saving, and changes nothing until the owner approves

#### Scenario: The only test of a scenario
- **WHEN** a slow test is the only one that serves a spec scenario
- **THEN** the audit may propose a slower lane or a cheaper set-up for it, and does not propose dropping it

#### Scenario: Nothing worth reducing
- **WHEN** the owner discusses the report and approves no proposal
- **THEN** the audit is complete, and the report records the decision

### Requirement: Proposals are classed by what they can lose
The audit SHALL class each proposal: class 1 splits or shares a fixture, or changes a marker or a
lane, and removes no test; class 2 merges parametrised cases; class 3 drops a test. The report
SHALL list class 1 first. A fixture SHALL be shared only in the part no test changes, and a mock
SHALL NOT be shared. A class 2 or class 3 proposal SHALL name its survivor, and a survivor SHALL
take part in no other such proposal of the same audit.

#### Scenario: Set-up dominates
- **WHEN** the measurements show a function-scoped fixture among the ten costliest, which builds an application no test changes and a store every test writes to
- **THEN** the report's first proposal is to share the application and keep the store per test, classed 1, with "scenarios touched: none"

#### Scenario: A shared mock
- **WHEN** a costly fixture returns a mock whose calls the tests assert
- **THEN** the audit does not propose sharing it

#### Scenario: Two tests that contain each other
- **WHEN** two tests cover exactly the same lines and serve the same scenario with high confidence
- **THEN** at most one proposal is made, it names the other test as its survivor, and the survivor is in no other proposal

### Requirement: Dropping and duplicate proposals need more than line overlap
A class 3 proposal SHALL require that the
test and its survivor are mapped to the same scenario with high confidence, except for a test
that runs no measured line, which needs neither. A test that runs
something real which the lower-tier test replaces with a fake SHALL NOT be proposed as a duplicate.
Overlap of covered lines SHALL NOT be the only evidence of a class 2 or class 3 proposal (design
D-4, D-6).

#### Scenario: The only test against the real adapter
- **WHEN** an integration test and a unit test serve the same scenario, and the unit test uses a fake of the adapter
- **THEN** the audit does not propose dropping the integration test

#### Scenario: Covered lines only
- **WHEN** a test's covered lines are contained in another test's and the map gives the test confidence "medium"
- **THEN** the audit makes no class 3 proposal for it

### Requirement: The scenario map records a level and a confidence
The map SHALL hold one row per test function with the level it reaches (scenario, requirement,
capability or none), a confidence (high, medium or none) and the evidence. A test that cannot be
assigned SHALL be recorded as "none" and listed for the owner. The owner SHALL check a random
sample of the map before any proposal is discussed, and a wrong high-confidence row SHALL send
that test file's rows back to be mapped again (design D-5).

#### Scenario: A test that fits no scenario
- **WHEN** a unit test's name, docstring and covered code match no scenario or requirement
- **THEN** its row is "none", it appears under "Tests that serve no scenario", and no proposal drops it

#### Scenario: A repository without specs
- **WHEN** the audited repository has no spec spine and no feature files
- **THEN** every row is "none" and the report says the proposals are limited to those that need no map: class 1, class 2 and a test that runs no measured line

### Requirement: The audit is read-only and the skill is neutral to the repository
The audit's runs SHALL NOT edit a file of the audited repository; the map and the report SHALL
reach it only through a pull request. The skill's text SHALL name no repository, path or threshold
of a particular project (test-suite-care DEC-12; design D-2, D-15).

#### Scenario: A project without per-test coverage
- **WHEN** the audited project has no pytest-cov
- **THEN** the audit runs the timing run only and the report names the kinds of waste it could not look for

### Requirement: A scaffolded project has developer lanes
A project scaffolded by `project-setup` SHALL have a `slow` marker whose description states the
project's threshold, a lane that leaves slow tests out, a lane that runs the tests of the changed
files, and a profiling target. The lanes SHALL NOT remove a test from a CI run and SHALL add no
scheduled run (design D-10).

#### Scenario: A change in one layer
- **WHEN** a developer changes a file under the package's services layer and runs the changed-files lane
- **THEN** the unit tests of the services layer run, and a change to a shared file falls back to the fast lane

### Requirement: A Critical project has a changed-code mutation run outside every gate
A project scaffolded by `project-setup` SHALL have a target, `make mutate-changed BASE=<ref>
HEAD=<ref>`, that mutates only the modules changed between `BASE` and `HEAD`, runs only each
changed layer's own unit tests, first without a mutant, and prints on standard output one line `file:line: survivor: <mutant>` for
each surviving mutant on a line the diff adds or changes, and nothing else; a mutant that spans lines
is still one output line. A mutant that a test kills SHALL NOT be printed.

#### Scenario: A test that asserts too little
- **WHEN** a stage changed one domain function and its only test asserts just the type of the result, and `make mutate-changed` runs
- **THEN** the output names a survivor on the changed line of that function

#### Scenario: A test that asserts the value
- **WHEN** a stage changed a domain function whose test fails on every mutant of the changed line
- **THEN** standard output holds no line for that function, and standard error counts those mutants as killed

#### Scenario: A mutant that spans lines
- **WHEN** a mutant of a condition written over three changed lines survives
- **THEN** the output holds exactly one line for that mutant

#### Scenario: A survivor on an unchanged line
- **WHEN** a changed module holds a function the stage did not touch, and a mutant of it survives
- **THEN** the output holds no line for that mutant

### Requirement: A mutation run is repeatable and counts what it did
The run SHALL use the
`gate` profile for property tests, so that two runs on the same code print the same lines.

Every completed run SHALL print one line on standard error with the number of changed files, of
killed, surviving and undecided (timed out or errored) mutants, and the changed files that no unit
test folder covers.

#### Scenario: Nothing changed
- **WHEN** no module differs between `BASE` and `HEAD`
- **THEN** standard output is empty, standard error counts no changed file, and the target exits 0

#### Scenario: A changed file without unit tests
- **WHEN** a changed module sits in a layer that has no unit test folder
- **THEN** standard error names the file as untested

#### Scenario: Every mutant times out
- **WHEN** no mutant of the changed lines can be decided within its time limit
- **THEN** standard error counts them as undecided, so the empty output does not read as clean

#### Scenario: A change with nothing to mutate
- **WHEN** only a comment changed in a module
- **THEN** standard error counts the file and no killed, surviving or undecided mutant, and the target exits 0

### Requirement: A mutation run that cannot be done fails and stays outside every gate
A run that cannot be done, because the layer's tests fail before mutating, the source in the working tree differs from `HEAD`, or a tool fails, SHALL print one line with the reason
on standard error, nothing on standard output, and exit non-zero. The run SHALL leave the working
tree as it found it. The target, and the optional beartype target, SHALL NOT be in `CHECKS`, in a CI
template or in any gate target, in any tier (mutation-on-changed-code DEC-6, DEC-11).

#### Scenario: A red baseline
- **WHEN** a changed layer's own tests fail before any mutant is applied
- **THEN** standard error holds one line naming the layer, standard output is empty, and the target exits non-zero

#### Scenario: Source that moved past the range
- **WHEN** a source file in the working tree differs from `HEAD` of the range
- **THEN** no mutant is run, standard error names the file, and the target exits non-zero

#### Scenario: The working tree after a run
- **WHEN** a run ends, or is interrupted
- **THEN** `git status --porcelain` shows no change to a source file

#### Scenario: The full gates
- **WHEN** `make check-all` runs in a Script, Standard or Critical project
- **THEN** no mutation or beartype step runs

