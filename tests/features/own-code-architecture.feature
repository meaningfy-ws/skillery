# Traces to: openspec/changes/own-code-architecture/specs/architecture-records, DEC-2, DEC-3, DEC-4.
# A scenario's header names the test that proves it. A `@manual` scenario is checked by a person.
Feature: The architecture records describe skillery's code and who runs it
  Each area of the code has one component row, each row names its runners, and a test holds the rows to the code.

  # Proved by: tests/test_code_records.py::test_records_cover_the_code
  Scenario: Every product Python file belongs to exactly one component
    When the Python files under "tools/" and "skills/" are set beside the paths of the component rows
    Then each file lies under the paths of exactly one row

  # Proved by: tests/test_code_records.py::test_each_fault_is_named (case no-row)
  Scenario: A new script with no row
    When "tools/newthing/run.py" is added and no row's paths hold it
    Then the gate fails with one line that names "tools/newthing/run.py"

  # Proved by: tests/test_code_records.py::test_each_fault_is_named (case two-rows)
  Scenario: A file under two rows
    When two rows name a folder that holds the same file
    Then the gate fails with one line that names the file and both rows

  # Proved by: tests/test_code_records.py::test_each_fault_is_named (cases path-gone, whole-root)
  Scenario Outline: A row names a path it may not name
    When a row's package cell names <path>
    Then the gate fails with one line that names the row and <path>

    Examples:
      | path         |
      | "tools/gone" |
      | "tools"      |

  # Proved by: tests/test_code_records.py::test_each_fault_is_named (cases no-node, unnamed-node)
  Scenario: Components and nodes name each other
    When a component names no node, or a node is named by no component
    Then the gate fails with one line that names that component or that node

  # Proved by: tests/test_code_records.py::test_each_fault_is_named (cases shipped-at-home, unshipped-abroad)
  Scenario Outline: Only shipped code runs outside this repository
    When the component of <path> names <nodes>
    Then the gate fails with one line that names the component

    Examples:
      | path              | nodes                    |
      | "tools/repo_lint" | a scaffolded project     |
      | "skills/rulebook" | only this repository     |

  # Proved by: make check-records and make build-docs, both inside make validate
  Scenario: The records and the page still pass their checks
    When the rows for the code and the two diagrams are in place
    Then the records check passes and the documentation builds

  @manual
  Scenario: The owner reads who runs a script
    When the owner reads the architecture page and picks three scripts
    Then they can say for each who runs it, and they record the reading with "make page-read"

  @manual
  Scenario: The owner adds a script in a new folder
    When the owner adds a Python file in a new folder under "tools/" and runs "make validate"
    Then the gate fails and names the file
