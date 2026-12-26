Feature: The repository's tools meet the house standard and behave as before
  Proven by the plan: D-1 to D-11 and INV-1, INV-2 and INV-5 in design.md.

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

  Scenario: A check's message is pinned before its function is cleaned
    Given a check function of the lint that carries a finding
    When its file is to be cleaned
    Then a test asserts its whole list of messages on a tree where it fires

  Scenario: A line without a test gets one first
    Given a line with a finding that no test runs
    When its file is to be cleaned
    Then a test of its present behaviour is committed before the line changes

  Scenario: An environment variable is missing
    Given a tool that needed a variable before
    When the variable is not set
    Then the tool fails with the same error as before

  Scenario: A type error in an unlisted module fails the gate
    Given a module under "tools" with no section in "mypy.ini"
    When a function without annotations is added to it
    Then "make check-own-code" fails and names the file, the line and "no-untyped-def"

  Scenario: A listed module cannot gain an error of another code
    Given a module under "tools" listed for "type-arg" only
    When a function without annotations is added to it
    Then "make check-own-code" fails and names "no-untyped-def"

  Scenario: The type list names a module that is gone
    Given a section of "mypy.ini" for a module of "tools" whose file was deleted
    When the settings test runs
    Then it fails and names the section

  Scenario: The tests are not type-checked
    Given a test file with a type error
    When "make check-own-code" runs
    Then the type check does not report the file

  Scenario: A removed list entry needs its decision line
    Given a cleaned file whose entry is removed from "ruff.toml" or "mypy.ini"
    When no commit message and no open change holds a line with a decision id and the file's name
    Then the gate's guard fails and names the settings file

  Scenario: A cleaned file stays clean
    Given a file under "tools" that left both lists
    When a magic value is added to it
    Then "make validate" fails and names the file, the line and the rule

  Scenario: An assumption fails at the start of delivery
    Given the baseline task finds a Ruff key for "tools" that names a folder
    When the builder checks the assumptions
    Then delivery stops before any code task and the plan goes back to the planner

  @manual
  Scenario: The owner reads the comparison of the split
    Given the comparison report of the split's pull request
    When the owner opens it
    Then every row reads equal and no existing test but the three patches changed

  Scenario: A new file directly under tools gets a draft component row
    Given "own-code-architecture" is delivered and its component rows are present
    When a task creates "tools/config_resolver.py"
    Then one new draft row names the file alone and row C-26 is unchanged

  Scenario: Before the architecture records are delivered the task writes no row
    Given "tests/test_code_records.py" does not exist
    When a task creates "tools/config_resolver.py"
    Then no component row is added and the baseline says that "own-code-architecture" writes it

  @manual
  Scenario: The owner reads the new component row
    Given the draft row named in the close
    When the owner reads it
    Then it is present, with the reader and the date of the reading
