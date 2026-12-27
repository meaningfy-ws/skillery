# Traces to: openspec/changes/own-code-shipped-scripts/design.md (D-2 to D-6, D-9, INV-1 to INV-4).
# Each scenario names the check that shows it; EV = openspec/changes/own-code-shipped-scripts/evidence;
# G = tests/test_own_code_gate.py; C = tests/test_portfolio_contracts.py and tests/test_platform_contracts.py.
Feature: The scripts we ship leave the Ruff list and do what they did

  # Shown by: G::test_a_listed_file_is_held_to_the_rules_it_is_not_listed_for and the gate, after each cleaning task
  Scenario: A cleaned script is held to the rule it left
    Given "decide_action.py" has left the list for "PLR2004"
    When a comparison with a magic value is added to it
    Then "make validate" fails, naming the file, the line and "PLR2004"

  # Shown by: the rows Tests and Existing tests of each EV/compare-<stage>.md (D-4)
  Scenario: A cleaned script does what it did
    Given the test files that name a script, unchanged since the stage's base
    When the script is cleaned
    Then those tests pass, and the suite has no fewer tests collected or passed

  # Shown by: the task's present-test file, named by D-3, committed before the cleaning
  Scenario: A line no test runs is tested before it changes
    Given coverage shows a line of a script as missed, and the task will change it
    When the task starts
    Then a test of the line's present behaviour is committed first and passes on the unchanged script

  # Shown by: the mutation counts in EV/compare-<stage>.md of stages 7, 10, 11, 12 and 13 (D-3)
  Scenario: A weak assertion on an unattended script is found first
    Given a mutant survives in a line of "worktree_claim.py" that the task will change
    When the task starts
    Then a test that kills the mutant is committed before the line changes

  # Shown by: the row What stays of each EV/compare-<stage>.md, summed in EV/close.md (D-5)
  Scenario: A finding with no behaviour-keeping fix stays listed
    Given "stop-gate.py" catches "Exception" as its last clause
    When the file is cleaned
    Then its key holds "BLE001" alone, and the report gives the reason

  # Shown by: C, one test class per pair of port and implementation of D-6, 18 in all
  Scenario: Every adapter and fake passes its port's contract suite
    Given the port "RowStore" and its implementations "NocodbTool" and "FakeRows"
    When the contract suites run
    Then both pass the same tests

  # Shown by: C, the wrong-kind test of each port (xfail, strict)
  Scenario: A drifted fake fails the suite
    Given a fake of "SpineReader" that returns the wrong kind of object
    When its port's contract suite runs on it
    Then the suite fails

  @manual
  # Shown by: the lead's reading of the row Imports of each EV/compare-<stage>.md, and for the guard T::test_the_guard_imports_the_standard_library_only in tests/test_check_test_integrity.py
  Scenario: No shipped script gains an import
    When a stage's changes under "skills/" are compared with its base
    Then every added import is a reorder, of the standard library, or of the script's own folder

  # Shown by: the rows Shipped paths, Help text and Generated of each EV/compare-<stage>.md, and tests/test_project_setup_templates.py in the Tests row
  Scenario: A scaffolded project receives the same files
    When a stage's changes under "skills/" are compared with its base
    Then no file is added, removed or renamed, each help text is the same, and the scaffold's tests pass unchanged

  @manual
  # Shown by: tasks 10.3, 12.3 and 13.4, written to EV/compare-10.md, EV/compare-12.md and EV/compare-13.md (D-9)
  Scenario: The unattended scripts decide as the installed release does
    Given the lead's precheck and automation from the installed release and from the checkout
    When each precheck runs with "--peek" on this repository
    Then both print the same line and exit with the same code
