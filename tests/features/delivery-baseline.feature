# Traces to: openspec/changes/delivery-economy/design.md D-13 (DEC-8, DEC-13).
# Run by hand at task 3.8, only after the owner approved its cost (O-2).
# TODO: not run yet. role-rules left it (its DEC-6) and review-restructure closed without it; run it
# on the next stage that uses the new review sets, and record it in that change's acceptance evidence.
Feature: The saving is measured on comparable stages
  The change is kept because it costs less and finds the same, not because it looks lighter.

  @manual
  Scenario: One stage with the changes is compared with one without
    Given the owner approved the cost of the baseline
    And two delivered stages of the same appetite whose added lines differ by at most a factor of two
    And one was delivered with the old review sets and the other with the new ones
    When the session review reads both
    Then the reviewer runs, the findings raised and accepted, and the wall time of both are recorded
    And every difference in the stages' content is stated beside the numbers

  @manual
  Scenario: Without approval no number is given
    Given the owner did not approve the cost of the baseline
    When the EPIC is closed
    Then the acceptance evidence says that the baseline was not run
