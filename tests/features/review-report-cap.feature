# Traces to: openspec/changes/delivery-economy/design.md D-6, D-7 (DEC-7, DEC-8; issues #391, #385).
# Run by hand at task 2.8 on a diff with planted findings; the validator checks the shape.
Feature: A review reports what the team will fix
  Long lists of small findings cost time to read and are seldom fixed.

  @manual
  Scenario: Warnings are capped and Criticals are not
    Given a diff with two planted Criticals and twelve planted Warnings for one lens
    When the reviewer reports on that lens
    Then both Criticals are reported in full
    And at most five Warnings are reported, one line each
    And the report says how many Warnings were left out
    And the result line keeps its fields

  @manual
  Scenario: The cap is lifted for an EPIC that fixes every finding
    Given the same diff and a brief that says the EPIC fixes every accepted finding
    When the reviewer reports on that lens
    Then every Warning found is reported, one line each

  @manual
  Scenario: What a passed static check enforces is not reported
    Given a brief that lists import-linter among the passed checks
    And a diff with a layer violation that import-linter does not catch
    When the reviewer applies the design lens
    Then no finding repeats what import-linter already checked
    And the layer violation found by reading is reported
