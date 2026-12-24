# Traces to: specs/product-discovery/spec.md, design.md D-1 to D-5 and INV-1.
# Draft for task 1.2, which adds these to tests/manual/product-discovery.feature. A person in a
# business or engineering role runs them; nothing binds the steps. Each run is recorded in
# evidence/acceptance.md.
@manual
Feature: Discovery is one session with one question round
  The person plays the business user on the trial case.

  Background:
    Given a sample project with an architecture folder

  Scenario: A go with a correction is not yet a go
    When the person answers the read-back with a correction
    Then only the corrected claim is confirmed again and no file is written

  Scenario: One round before the first screen
    Given the project has no model
    When the person answers the round and says go on the read-back
    Then the next message that waits for them shows the first screen

  Scenario: An unanswered question stays open
    Given the person left one asked item unanswered
    When the read-back is given
    Then the item is listed as open and asked at the screen that needs it

  Scenario: What is already recorded is not asked again
    Given the project holds a model with examples and a use case for the feature
    When the round is asked
    Then it asks only what they do not answer and the read-back names them

  Scenario: Two confirmed values cannot both be recorded
    Given the person said go on example values that contradict each other
    When the model check fails
    Then they are asked about that claim only

  Scenario: Nothing can be built yet
    Given answers from which no screen can be listed
    When the read-back is given
    Then it asks only what the first screen needs

  Scenario: A finished session leaves every record
    When the session reaches the approval
    Then every record of EPIC DEC-2 exists and the record check reports no finding

  Scenario: One screen per turn
    Given a confirmed list of three screens
    When the first is ready
    Then only that screen is shown, as screen 1 of 3

  Scenario: A screen correction reaches its record
    When the person says on a screen that a step of the use case is wrong
    Then the use case is updated in that turn and the message says so

  Scenario: A resumed session
    Given the session stopped after the first screen was accepted
    When it is resumed
    Then the message says what is recorded and what comes next, and asks no answered question

  Scenario Outline: Every pause says where we are
    When the session waits for the person at <pause>
    Then the message says where it stands, what comes next and the options

    Examples:
      | pause             |
      | the round         |
      | the read-back     |
      | a blocking question |
      | a screen          |
      | the approval      |
      | the fate question |
      | a resumed session |
