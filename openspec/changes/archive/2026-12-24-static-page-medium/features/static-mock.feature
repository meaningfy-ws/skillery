# Traces to: proposal.md Demo, DEC-2..DEC-6; design.md D-3..D-6, INV-3. Nothing binds the steps.
@manual
Feature: A business user sees screens as static pages
  The owner plays the business user.

  Background:
    Given a sample project with an architecture folder, a model and its example instances
    And a feature of two screens

  Scenario: The medium is offered with its options
    Given the owner has named no medium and the project has no prototype
    When the one question round is asked
    Then it names static and React, what each needs, and which it recommends and why
    And it installs nothing before the owner answers

  Scenario: A static screen is tested after it is seen
    Given the owner said go with the medium static and has seen the first screen
    When the agent sets up the browser test
    Then it says what it installs before installing it
    And it reports the test's result before it calls the screen ready

  Scenario: A failed or missing test is reported with the next step
    Given a machine where the test cannot be installed
    When the first static screen is shown
    Then the agent says the screen is untested, what is needed, and that nothing is promoted yet

  Scenario: A static screen opens from disk with the model's data
    When the owner says go on a read-back that holds the medium static
    Then one command prepares the data and the first screen opens as a file
    And every value shown from the model is one of its example instances

  Scenario: Each screen ends with what comes next
    Given a static screen is shown
    When the owner asks for two changes in one message
    Then the reply says what changed, what comes next and the options

  Scenario: A failed model step is reported with the next step
    Given the medium is static and an example instance breaks the model
    When the agent prepares the data
    Then it names the instance file, asks what to do, and types no row in its place

  Scenario: Changing the medium is confirmed
    Given an approved static screen
    When the owner asks to see it against a real backend
    Then the agent says the screens are rebuilt in React and asks before it deletes the static mock

  Scenario: Discard says what remains
    Given an approved static screen
    When the owner's fate decision is discard
    Then the agent says the prototype is deleted and the story stays

  Scenario: The seed names the medium
    Given an approved static screen
    When the owner promotes the static mock
    Then the seed says the medium is static and lists each domain's operations
