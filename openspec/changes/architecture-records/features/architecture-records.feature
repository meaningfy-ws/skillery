# Traces to: openspec/changes/architecture-records/proposal.md Demo, DEC-1, DEC-6, DEC-16; tasks.md 5.1.
# Draft for task 5.1, which copies it to tests/manual/. The owner runs it after stage 4 merges;
# nothing binds the steps. Each run (scenario, pass or fail, date, environment) is recorded in the
# change's evidence/acceptance.md.
@manual
Feature: The owner reads the records in the site, sees a dangling reference rejected and queries the records
  The records are proven on a fresh Standard-tier scaffold, with no paid scenario run.

  Background:
    Given a Standard-tier sample project scaffolded in /tmp from this repository
    And scripts/quality/check_records.py and render_records.py are run directly against this repository's quality/architecture-records/records.yaml, as task 5.1 gives them
    And QUALITY_DIR is never pointed at the repository

  Scenario: The site shows the drivers table from the source folder
    When the owner builds its site with Antora 3.1 and --log-failure-level=warn
    Then the build prints no warning
    And the architecture page shows the drivers table read from architecture/modules/architecture/examples/drivers.csv

  Scenario: A dangling reference is rejected in one line
    Given the owner adds a driver whose shapes cell cites ADR-0099
    When he runs the check script
    Then it prints one line naming drivers.csv, that driver and shapes
    And it exits 1

  Scenario: A walkthrough question is answered by a query
    Given the added driver is removed and the check script prints nothing
    When he runs the render script and the query for drivers that shape no decision
    Then the query lists exactly the drivers whose shapes cell is empty
