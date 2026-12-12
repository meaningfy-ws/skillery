# Traces to: openspec/changes/delivery-economy/design.md D-11 (DEC-4; issues #360, #363).
# Run by hand at task 3.8 on one machine; the lanes' shape is proven by
# tests/test_project_setup_templates.py.
Feature: Parallel sessions on one machine share the test queue
  Two full runs at once slow each other until tests time out.

  @manual
  Scenario: The second run waits and both results count
    Given two projects scaffolded with the test queue on one machine
    When a session in each project starts its full lane at the same time
    Then one of them prints a line that it waits for the test queue
    And both runs end with their own result
    And no test fails because of the other run

  @manual
  Scenario: A builder's gate runs fewer tests than the full lane
    Given a project scaffolded with the test queue and a seeded selection
    When a builder changes one module and runs the changed-tests lane
    Then fewer tests run than in the full lane
    And both counts are recorded in the acceptance evidence

  Scenario: A project that did not ask for the queue keeps its lanes
    Given a project scaffolded without the test queue
    When its test lanes are listed
    Then no lane names the queue
