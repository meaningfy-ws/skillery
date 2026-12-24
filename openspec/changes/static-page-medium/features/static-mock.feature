# Traces to: proposal.md Demo, DEC-2..DEC-6; design.md D-3..D-5, INV-3. Nothing binds the steps.
@manual
Feature: A business user sees screens as static pages
  The owner plays the business user.

  Background:
    Given a sample project with a model and its example instances
    And the owner has said go on a story of two screens

  Scenario: The medium is offered with its options
    When the agent is about to build the first screen
    Then it names static and React, what each needs, and which it recommends and why
    And it installs nothing before the owner answers

  Scenario: A static screen opens from disk with the model's data
    When the owner chooses static
    Then one command prepares the data and the page opens as a file
    And every value shown from the model is one of its example instances

  Scenario: Each screen ends with what comes next
    When the owner asks for two changes in one message
    Then the reply says what changed, what comes next and the choices

  Scenario: A failed model step is reported with the next step
    Given an example instance that breaks the model
    When the agent prepares the data
    Then it names the instance file, asks what to do, and types no row in its place

  Scenario: Changing the medium is confirmed
    Given an approved static screen
    When the owner asks to see it against a real backend
    Then the agent says the screens are rebuilt in React and asks before it deletes the static mock

  Scenario: Discard says what remains
    When the owner's fate decision is discard
    Then the agent says the prototype is deleted and the story stays

  Scenario: The seed names the medium
    When the owner promotes the static mock
    Then the seed says the medium is static and lists each domain's operations
