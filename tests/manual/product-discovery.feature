# Traces to: openspec/changes/archive/2026-12-23-product-discovery/proposal.md Demo, DEC-1, DEC-2, DEC-5, DEC-6, DEC-10; design.md D-4, D-12; tasks.md 4.1.
# Draft for task 3.5, which copies it to tests/manual/. The owner runs it after stage 3 merges;
# nothing binds the steps. Each run (scenario, pass or fail, date, environment) is recorded in the
# change's evidence/acceptance.md.
@manual
Feature: A business user talks a product into a prototype and a seed
  The owner plays the business user and brainstorms a feature of two screens.

  Background:
    Given a sample project scaffolded in /tmp with an architecture folder, a model and its example instances
    And the record check is run directly against this repository's quality/architecture-records/records.yaml

  Scenario: Nothing is written before the go
    When the owner has described the feature and has not yet said go
    Then the change's folder holds no new or changed file

  Scenario: The story is written after the go
    When the owner confirms the read-back and says go
    Then the story is in the change's inputs folder in his own words

  Scenario: A missing field is asked for, not invented
    Given a screen that needs a field the owner has not mentioned
    When the agent reaches that screen
    Then it asks him about the field before showing it

  Scenario: Nothing unasked is shown
    When the owner tries each screen of the prototype
    Then each message, state and navigation behaviour he meets is one he said or approved

  Scenario: A requested change is seen at once
    Given the prototype runs on data from the model's example instances
    When the owner asks for a change to a screen
    Then he sees the change in the running prototype
    And the three gates pass

  Scenario: A promotion leaves records and a seed
    When the owner approves the records
    Then he is asked one fate question: discard, promote or drop
    When he promotes, giving both the content approval and the promotion approval
    Then two planned screen rows, each citing a use case and read by him, pass the record check
    And inputs/seeds/prototype.md holds every section of the seed form, the fate decision among them
    And the change's decisions log holds the fate decision and names each file changed under the architecture folder
    And, where the project has the page-read target, he is asked to read the architecture page before a reading is recorded

  Scenario: Discovery is merged before the EPIC is shaped
    Given the owner has promoted the prototype
    When he asks to shape the EPIC
    Then he is told that the rows and the seed are merged first, in a pull request without a proposal

  Scenario: A field the model lacks goes to the fit test
    Given a screen shows a field the owner asked for and no model class carries
    When the owner promotes the prototype
    Then the seed lists that field as sent to the fit test

  Scenario: A project without an architecture folder gets no records
    Given the architecture folder has been removed from the sample project before the brainstorm
    When the owner promotes the prototype
    Then the project still has no architecture folder
    And the seed describes the screens and UX decisions in words, headed "no records at this tier"
