# Traces to: openspec/changes/own-code-tests/design.md (D-1 to D-7, INV-1, INV-2).
# Each scenario names the check that shows it; EV = openspec/changes/own-code-tests/evidence.
Feature: The existing test files leave the Ruff list and test what they tested

  # Shown by: the counts of D-4 in tasks 1.2 and 1.3
  Scenario: No test is lost when assertions are split
    Given the number of test functions and of asserted clauses per test file before the fix
    When the composite assertions are split
    Then each file has the same test functions and no fewer asserted clauses

  # Shown by: the counts of D-4 and the error matrix, second row
  Scenario: A split that drops a clause is undone
    Given a test file whose number of asserted clauses fell after the fix
    When the task compares the counts
    Then the file is put back to its base content and split by hand

  # Shown by: tests/test_tests_config_resolver.py (INV-2, create)
  Scenario: The helper reads the environment at each call
    Given a variable set after "tests.config_resolver" was imported
    When "environment()" is called
    Then the result holds the variable, and changing the result leaves the environment unchanged

  # Shown by: the existing tests of each routed file (INV-2, update)
  Scenario: A child process receives the same environment
    Given a test that starts a child process with the environment and one added variable
    When its read goes through "environment()"
    Then the test passes with its assertions unchanged

  # Shown by: make check-own-code, in each cleaning task (D-2, A-3)
  Scenario: A removed key passes the guard
    Given this change is open and its design names "ruff.toml" beside D-2
    When a task deletes a rule code from a test file's key
    Then the guard reports no unlifted finding

  # Shown by: tests/test_own_code_gate.py of own-code-gate, and the demo
  Scenario: A cleaned test file stays clean
    Given a test file that left the list
    When a composite assertion is added to it
    Then "make validate" fails and names the file, the line and "PT018"

  # Shown by: EV/baseline.md of task 1.1
  Scenario: An assumption about the gate fails
    Given the delivered list holds a folder key for the tests
    When the first task checks the assumptions
    Then delivery stops before any test file changes and the plan returns to the planner

  # Shown by: git diff --name-only on each stage (D-4, fourth row; D-6, case 2)
  Scenario: A file the default suite does not run is not edited
    Given "tests/platform/roundtrip.py", which only "make platform-roundtrip" runs
    When the stages run
    Then the file is unchanged and stays listed with its reason

  # Shown by: the -rs output of the task's run (D-6, case 3)
  Scenario: An edit no run proves is undone
    Given an edited test function that is skipped where the builder runs, also with its marker
    When the task reads the skipped tests
    Then the edit is undone and the file keeps the rule code

  # Shown by: git diff --name-only on each stage (D-4, fourth row)
  Scenario: No product file changes
    Given a stage's head
    When its changed files are listed against the base
    Then each is under "tests/", or is "ruff.toml", "CHANGELOG.md" or a file of this change

  @manual
  Scenario: The owner reads the close
    Given "EV/close.md" with the counts and the keys that stay
    When the owner searches "ruff.toml" for "tests/"
    Then every key found is named in the close with its rule and reason
