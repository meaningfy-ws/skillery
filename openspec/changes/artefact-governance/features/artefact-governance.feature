# Traces to: openspec/changes/artefact-governance/proposal.md Demo, DEC-4, DEC-5, DEC-6, DEC-7, DEC-11; design.md D-2 to D-7.
# The owner runs it at acceptance; nothing binds the steps. Each run (scenario, pass or fail, date) is
# recorded in the change's evidence/acceptance.md. "This repository's shared checks": the sample's
# QUALITY_VERSION is this change's merge commit on develop, so the run is after that merge and its CI
# fetches the same checks; the last release, v4.6.0, has no records schema.
@manual
Feature: The owner sees which artefact is a source, who reads it and what keeps the rest in step

  Background:
    Given a sample project scaffolded at the Standard tier with this repository's shared checks
    And the owner's name is on the project's list of readers

  Scenario: The overview answers who acts and what checks
    When the owner opens the overview of the artefacts
    Then he finds for the drivers who writes them, who confirms them and which check guards them
    And he finds for the use cases a person as the one who confirms, not an agent
    And he finds for the model files which command makes them and which check compares them

  Scenario: A missing decision page is named
    Given a present decision
    When the owner deletes its page and runs the records check
    Then one line names the decision and the missing file

  Scenario: The page is read again after a record changes
    Given the owner has recorded his reading of the architecture page
    When he changes the title of a present driver and runs the records check
    Then it tells him to read the page again
    And after he has read it and recorded the reading the check passes

  Scenario: Stale model files are caught
    Given the model files have been generated
    When the owner adds a class to the model and runs the model check
    Then it names the files that no longer match
    And after he generates them again the check passes

  Scenario: A pull request with a broken record is stopped
    When the owner opens a pull request with a driver whose id is malformed
    Then the job for the artefacts fails and its log names the driver
