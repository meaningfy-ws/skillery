# Traces to: openspec/changes/scenario-runner/specs/skill-scenarios/spec.md (one scenario per spec scenario);
# design.md D-1 to D-12 (DEC-1 to DEC-20). Each scenario names the test file that proves it ("Proven by");
# the one @manual scenario is run by hand under an approval at task 4.4, after the owner approved its cost.
Feature: Skill scenarios are run, compared and accepted under an approval
  A skill change is judged by a mock scenario run on the real skills, never by a reading of the text.

  # Requirement: A scenario is a well-formed folder
  # Proven by: tests/test_scenario_layout.py
  Scenario: A limits file with a budget
    Given a scenario whose limits.yaml holds a key max_cost_usd
    When the layout test loads the folder
    Then it fails and names the scenario and the key

  # Proven by: tests/test_scenario_layout.py
  Scenario: A model alias
    Given a scenario whose limits.yaml names the alias sonnet for a role
    When the layout test loads the folder
    Then it fails and names the role

  # Requirement: Each run is recorded from its local transcripts
  # Proven by: tests/test_scenario_session.py
  Scenario: A run that times out
    Given a run that passes its time limit
    When the session ends
    Then a record with status infra is appended and no score is given
    And the run is charged its cap until its cost is known

  # Requirement: The copied login is guarded and removed
  # Proven by: tests/test_scenario_home.py
  Scenario: The login after a failed run
    Given a run that ends with an error
    When the scratch home is closed
    Then the scratch home no longer holds the copied login

  # Proven by: tests/test_scenario_upload.py
  Scenario: A transcript that holds the login token is not uploaded
    Given a record whose status is invalid
    When upload is asked for the scenario
    Then it refuses and posts nothing

  # Requirement: A skill change is compared with the previous version's baseline
  # Proven by: tests/test_scenario_compare.py
  Scenario: A change raises cost without a decision
    Given a scenario whose median cost rises beyond the margin over its baseline
    And no decision is cited
    When compare gives its verdict
    Then the verdict is FAIL and names the scenario, the baseline figure and the measured figure

  # Requirement: A verdict says what it compares
  # Proven by: tests/test_scenario_compare.py
  Scenario: The CLI changed
    Given a candidate that ran on another CLI version than the baseline
    When compare gives its verdict
    Then the verdict is INCOMPARABLE and asks for a new baseline under an approval

  # Requirement: A baseline changes only by acceptance
  # Proven by: tests/test_scenario_baseline.py
  Scenario: Accepting a failed run
    Given records whose verdict is FAIL on score
    When the accept step is run
    Then it refuses and the baseline is unchanged

  # Requirement: Model runs are approved and started locally
  # Proven by: tests/test_scenario_approvals.py and tests/test_scenario_cli.py
  Scenario: No approval for the spend
    Given no dated approval covering the estimate
    When the runner is asked to start model runs
    Then it refuses, starts nothing and names the approval it needs and the estimate

  # Proven by: tests/test_scenario_approvals.py and tests/test_scenario_cli.py
  Scenario: Started in CI
    Given the environment variable CI is set
    When the runner is started
    Then it refuses and starts nothing

  # Requirement: Recorded spend and run caps hold under one ceiling
  # Proven by: tests/test_scenario_record.py
  Scenario: A killed run
    Given a run killed before its record is written
    When another run is asked under the same approval
    Then the killed run counts at its full cap against the ceiling

  # Requirement: A change lists the scenarios it affects
  # Proven by: tests/test_scenario_affected.py
  Scenario: A covered skill is edited
    Given a file under a skill that a scenario covers has changed
    When affected is run
    Then that scenario is listed as affected and the others are not

  # Acceptance of the EPIC (design.md D-8, task 4.4). Recorded in evidence/acceptance.md.
  @manual
  Scenario: Both scenarios are run under an approval, compared and accepted
    Given the owner approved the cost of the first baselines in a dated row of the approvals file
    And the scenarios shape-lint-size and small-plan-one-task
    When each is run under that approval for the policy number of runs
    And compare gives NO-BASELINE and accept writes each baseline
    And a second compare gives PASS
    Then each scenario has a baseline.json holding its covers hash, models and CLI version
    And the spend recorded is within the approval's ceiling
    And upload to Langfuse is run only after the owner has seen the records
