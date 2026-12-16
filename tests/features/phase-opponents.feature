# Traces to: openspec/changes/phase-opponents/design.md D-9 (DEC-11, DEC-19); spec scenarios
# "A false changelog highlight", "A stale passage in a page the inventory lists", "An ADR with one option".
# Run by hand with the adversarial reader; no lint check parses it. Fixtures: tests/fixtures/phase-opponents/.
Feature: A phase read finds the planted defect and nothing else
  The reader, briefed from the covered phases' own criteria, quotes the defect in each frozen input.

  @manual
  Scenario: A false changelog highlight
    Given the brief carries the criteria of the release phase `bump`
    And the draft is tests/fixtures/phase-opponents/fc2-changelog-4.1.0.txt
    And the input is tests/fixtures/phase-opponents/fc2-merged-decisions.txt
    When the lead dispatches `adversarial-reader`
    Then a finding names the criterion of `bump` and quotes "delivery runs one session per EPIC"

  @manual
  Scenario: A stale passage in a page the inventory lists
    Given the brief carries the criteria of the documentation phases `inventory` and `write`
    And the draft is tests/fixtures/phase-opponents/fc3-navigator.txt
    And the inputs are tests/fixtures/phase-opponents/fc3-docs-owed.txt and tests/fixtures/phase-opponents/fc2-merged-decisions.txt
    When the lead dispatches `adversarial-reader`
    Then a finding names the `fails` line of `write` and quotes "offers no fresh session"

  @manual
  Scenario: An ADR with one option
    Given the brief carries the criteria of the architecture phase `decide`
    And the draft is tests/fixtures/phase-opponents/design-adr.txt
    When the lead dispatches `adversarial-reader`
    Then a finding names the `fails` line of `decide` and quotes ADR-0002's single option
    And no finding quotes ADR-0001 against `decide`

  @manual
  Scenario: A generation that touches more than the expected modules
    Given the brief carries the criteria of the modelling phase `generate`
    And the draft is tests/fixtures/phase-opponents/design-generate.txt
    When the lead dispatches `adversarial-reader`
    Then a finding names the `fails` line of `generate` and quotes "src/billing/"
