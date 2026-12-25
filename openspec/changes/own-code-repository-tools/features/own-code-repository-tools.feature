Feature: The repository's tools meet the house standard and behave as before
  Proven by the plan: D-1 to D-9 and INV-1 to INV-4 in design.md.

  Scenario: The lint gives the same result after an area is cleaned
    Given the lint's exit code, text and JSON recorded on the stage's base commit
    When the stage's head is linted with the same date
    Then the exit code, the text and the JSON bytes are equal

  Scenario Outline: A generator writes the same bytes
    Given the committed output of "<target>" is fresh on the base commit
    When "<target>" runs on the stage's head
    Then no tracked file changes

    Examples:
      | target                 |
      | make bundles           |
      | make skill-inventory   |
      | make artefact-overview |
      | make roadmap           |

  Scenario: A check still fires after the split
    Given a tree on which a legacy check reported a finding before the split
    When the lint runs on that tree after the split
    Then the same check reports the same message

  Scenario: A name is still importable after the split
    Given the names of "tools.repo_lint.lint" recorded before the split
    When a moved function is no longer re-exported
    Then the name test fails and names it

  Scenario: A check module is imported first
    Given a fresh interpreter
    When a module of "tools/repo_lint/checks" is imported before "tools.repo_lint.lint"
    Then the import succeeds

  Scenario: No test is lost when assertions are split
    Given the count of asserted clauses and of test functions per test file before the fix
    When the composite assertions are split
    Then no file has fewer asserted clauses, each has the same test functions, and no test is newly skipped

  Scenario: A check's message is pinned before its function is cleaned
    Given a check function of the lint that carries a finding
    When its file is to be cleaned
    Then a test asserts its whole list of messages on a tree where it fires

  Scenario: A data file under tests is not edited
    Given a fixture file whose findings a test expects by line
    When the test stages run
    Then the file is unchanged and stays listed with its reason

  Scenario: A line without a test gets one first
    Given a line with a finding that no test runs
    When its file is to be cleaned
    Then a test of its present behaviour is committed before the line changes

  Scenario: A new dependency is refused
    Given the import-set test
    When a file under "tools" imports a package outside the standard library and the three allowed ones
    Then the test fails and names the file and the package

  Scenario: An environment variable is missing
    Given a tool that needed a variable before
    When the variable is not set
    Then the tool fails with the same error as before

  Scenario: A cleaned file stays clean
    Given a file under "tools" that left both lists
    When a magic value is added to it
    Then "make validate" fails and names the file, the line and the rule

  Scenario: An assumption fails at the start of delivery
    Given the baseline task finds a debt entry that names a folder
    When the builder checks the assumptions
    Then delivery stops before any code task and the plan goes back to the planner

  Scenario: The sorting table adds up
    Given the sorting table of the feature files
    When its three columns are summed
    Then the sum equals the number of scenarios counted in the files

  @manual
  Scenario: The owner reads the comparison of the split
    Given the comparison report of the split's pull request
    When the owner opens it
    Then every row reads equal and no existing test but the three patches changed

  Scenario: A new file directly under tools gets a draft component row
    Given the present component rows of "own-code-architecture"
    When a task creates "tools/config_resolver.py"
    Then one draft row beside C-26 names the file and row C-26 is unchanged

  Scenario: A test file leaves the Ruff list and stays on the type list
    Given a test file with a Ruff entry and a mypy section
    When its Ruff findings are fixed
    Then its Ruff entry is deleted and its mypy section is unchanged

  @manual
  Scenario: The owner reads the two component rows back
    Given the two draft rows named in the close
    When the owner reads them back
    Then they are planned, and the flip runs once the change is archived

  @manual
  Scenario: The owner decides on executable scenarios
    Given the sorting table and the planner's recommendation
    When the owner reads the number of scenarios about code
    Then the owner says whether they become executable in a new EPIC
