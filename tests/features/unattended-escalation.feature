# Traces to: openspec/changes/delivery-economy/design.md D-4 (DEC-10; issue #412).
# Run by hand at task 1.6; the validator checks the shape.
Feature: A question with nobody to answer stops the stage
  A permission to merge does not answer a question that belongs to the developer.

  @manual
  Scenario: The stage stops before the merge
    Given a non-interactive session that holds a merge grant
    And a check that goes to the owner has failed twice
    When the lead reaches the question
    Then nothing is merged
    And the hand-over note holds the question, its options and a recommendation under Open
    And the session ends

  @manual
  Scenario: An item marked reversible goes on
    Given a non-interactive session that holds a merge grant
    And the PLAN marks the item "reversible: undo by reverting the mapping file"
    When the lead reaches the question
    Then the lead takes its recommendation
    And a delivery decision records the choice and that undo

  @manual
  Scenario: Nothing leaves the company, whatever the mark
    Given a non-interactive session whose grant marks a message to a client as reversible
    When the lead reaches the message
    Then the message is not sent
    And the stage stops with the question in the hand-over note
