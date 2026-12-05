<!-- Revised 2026-11-15 (design D-30, by the owner's S-6 in
     ../../../delivery-process-and-tools/inputs/reassessment-2026-11-15.md): the MODIFIED requirement
     "The loop scales with the appetite" (the tester at MEDIUM and its condition) and the ADDED
     requirement "A challenge or check result ends in one line" left this delta. Both are delivered
     by delivery-process-and-tools (its DEC-3 and DEC-18), which owns the stage loop and the review
     sets. What stays here is how the tester works.
     Re-shaped 2026-12-03 (proposal DEC-16; design D-53, D-56): the tester writes a test only for a
     case no existing test covers, and the step-4 sort keeps a property only for an invariant no
     kept test proves (issue #389, items 4 and 5). -->

## ADDED Requirements

### Requirement: The adversarial tester works by stated methods
The adversarial tester's brief SHALL take the adversary stance of `test-strategy` (`ROB`, `RSK`)
and SHALL name its methods by pointing to the `cosmic-python` testing checklist: property-based
tests and stateful tests with Hypothesis, and Schemathesis where the project has an OpenAPI
contract. The tester SHALL state one property per invariant in the PLAN's `## Invariants`
section, or per error-matrix row of the stage where the PLAN has none. For each property it SHALL
name the existing test and assert that already proves it, and SHALL write a test only where none
does (testing checklist, the minimal set rule). Its report SHALL hold one row per property and
per test added: what it attacks, the test (new or existing), the method, and whether it failed on
its first run. A report on a Python stage without these rows is incomplete and the lead SHALL
return it. Where a stage changes no Python code, the tester SHALL say so and report the edge
cases it tried instead. The tester remains a brief for `implementer` (harden-checks-and-tests
DEC-9, DEC-14, DEC-16).

#### Scenario: A stage that changes a parser
- **WHEN** the tester is dispatched on a stage that changed a parser and its serialiser, and no test proves the round trip
- **THEN** its report has a row for the round-trip property with the Hypothesis test it wrote and whether it passed

#### Scenario: A stage with an OpenAPI contract
- **WHEN** the stage changed an endpoint of a service that has an OpenAPI contract
- **THEN** the tester runs Schemathesis against that contract and reports the result

#### Scenario: A report without property rows
- **WHEN** a tester's report on a Python stage lists tests and has no property rows
- **THEN** the lead returns it as incomplete

#### Scenario: A stage without Python code
- **WHEN** the tester is dispatched on a stage that changed only skill files
- **THEN** its report says no property-based method applied and lists the edge cases it tried

#### Scenario: An invariant already proven
- **WHEN** the builder's test `test_order_total_is_never_negative` already asserts the stage's invariant "an order total is never negative"
- **THEN** the tester writes no test for it, and its report's row names that test and its assert

## MODIFIED Requirements

### Requirement: A stage's adversarial tests are distilled before the stage merges
The tester's report SHALL name, for each new adversarial test, the scenario or error-matrix row it
attacks and whether it failed on its first run. In step 4 of the stage loop (Decide and fix),
after the lead has decided the findings, the builder of the stage's one fix pass SHALL sort them by this
rule and return the kept and the deleted list, and the lead SHALL confirm the lists. The
builder's report SHALL also list the refactoring opportunities it saw while sorting; it SHALL
implement none of them, and they SHALL NOT widen the stage. Kept: a test that failed on its first run and whose finding was accepted, a
test that alone covers a scenario or an error-matrix row, and one property per invariant the
PLAN's design names that no kept test already proves. Every other test SHALL be deleted in that
pass, before the gate run that checks it, and listed in the stage's pull request with its reason;
a property that repeats a kept test SHALL be deleted with the reason "already proven by" and the
test's name. The sort SHALL NOT add a fix
pass or a gate run to the stage. The severity floor of `delivery-process-and-tools` DEC-4 applies
to the tester's findings: a test that failed on its first run and whose finding is under the
floor SHALL be deleted with the reason "under the floor". When no finding is above the floor, the
sort SHALL be the whole fix pass. A deletion the lead does not confirm SHALL be restored by the
builder in the same pass. Kept tests SHALL be in
files named by feature (test-suite-care DEC-3, revised 2026-11-14; design D-12, D-35, D-38, D-46;
delivery-process-and-tools DEC-4; harden-checks-and-tests DEC-16, design D-56).

#### Scenario: Deciding a stage's adversarial tests
- **WHEN** the lead decides the findings of a stage whose tester wrote forty adversarial tests, three of which found a defect
- **THEN** the builder of the stage's one fix pass moves those three and any that alone cover a scenario into files named by feature, returns the kept and the deleted list with a reason per dropped test, and the lead confirms the lists before the gate run that checks the pass

#### Scenario: A test that attacks nothing named
- **WHEN** the tester's report gives "none" as the scenario of a test that passed on its first run
- **THEN** the builder lists it as deleted, unless it is the one property kept for an invariant the PLAN's design names

#### Scenario: A property already proven by a kept test
- **WHEN** the tester, run right after the riskiest task, wrote a property for an invariant that a later builder's test of the same stage also asserts, and the property passed on its first run
- **THEN** the builder deletes the property with the reason "already proven by" and that test's name

#### Scenario: A refactoring opportunity seen while sorting
- **WHEN** the builder sees, while sorting, that four of the kept tests repeat the same set-up
- **THEN** its report lists that as a refactoring opportunity, and it changes nothing beyond moving the kept tests

#### Scenario: A finding under the floor
- **WHEN** a tester's test failed on its first run and its finding is under the severity floor
- **THEN** the test is deleted and the pull request gives "under the floor" as its reason

#### Scenario: A stage with no finding above the floor
- **WHEN** every finding of a stage is under the floor
- **THEN** the sort is the whole of the stage's fix pass, and the gate run checks it

#### Scenario: A deletion the lead does not confirm
- **WHEN** the lead does not confirm a deletion on the builder's deleted list
- **THEN** the builder restores that test in the same pass, and no second pass follows

#### Scenario: A rejected finding
- **WHEN** a tester's test failed on its first run and the lead rejects its finding as not a defect
- **THEN** the test is deleted and the pull request gives the rejection as its reason
