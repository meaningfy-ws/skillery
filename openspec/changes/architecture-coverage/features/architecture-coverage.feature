# Traces to: openspec/changes/architecture-coverage/proposal.md Demo, DEC-2, DEC-3, DEC-4, DEC-5; tasks.md 2.9.
# Draft for task 2.9, which copies it to tests/manual/. The owner runs it after stage 2 merges;
# nothing binds the steps. Each run (scenario, pass or fail, date, environment) is recorded in the
# change's evidence/acceptance.md.
@manual
Feature: The owner records where a component runs and which threat it faces, and reads both on the page
  The rows are typed once, checked by one command and shown by include.

  Background:
    Given a Standard-tier sample project scaffolded in /tmp from this repository
    And its records are checked against this repository's quality/architecture-records/records.yaml
    And the owner is listed in architecture/readers.txt
    And the project has the component C-1 and the rule XC-1

  Scenario: A node and a threat pass the check
    Given the owner adds the node DN-1 and names it in the runs_on cell of C-1
    And he adds the threat RK-1 with a priority and a measure, concerning C-1 and mitigated by XC-1
    When he runs the records check
    Then it prints no finding

  Scenario: A component that runs on an unknown node is rejected in one line
    Given the runs_on cell of C-1 names DN-9, which has no row
    When he runs the records check
    Then it prints one line naming components.csv, C-1 and runs_on

  Scenario: A present risk without a measure is rejected in one line
    Given the present risk RK-1 has a priority and an empty measure
    When he runs the records check
    Then it prints one line naming risks.csv, RK-1 and measure

  Scenario: The page shows the rows as they are in the tables
    Given the node DN-1 has a row and the runs_on cell of C-1 names it
    And the threat RK-1 has a priority and a measure, and is mitigated by XC-1
    And the records check prints no finding
    When the owner builds the site
    Then the Deployment section shows DN-1 and the component C-1 that runs on it
    And the Risks section shows RK-1 with its priority, measure and mitigation
    And the Cross-cutting rules section shows XC-1 with its text and status
    And no row of a table is typed in the page's source
