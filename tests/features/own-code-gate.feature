# Traces to: openspec/changes/own-code-gate/specs/quality-checks/spec.md and
# openspec/changes/own-code-gate/specs/test-integrity-guard/spec.md (DEC-1 to DEC-5, DEC-8).
# Each scenario's header names the automated test that proves it; G = tests/test_own_code_gate.py,
# T = tests/test_check_test_integrity.py, P = tests/test_project_setup_templates.py.
Feature: Skillery's own Python passes the checks it ships
  The gate runs the shipped Ruff, formatter and mypy checks on our own code, and the guard keeps the lists.

  # Proved by: G::test_an_unlisted_finding_fails
  Scenario: A new finding in a clean file
    When a file outside the lists gains a comparison with a magic value
    Then the gate fails, naming the file, the line and "PLR2004"

  # Proved by: G::test_settings_are_the_templates
  Scenario: A setting looser than the template
    When the root "mypy.ini" sets "strict = False"
    Then the settings test fails, naming the key

  # Proved by: G::test_list_keys_are_tracked_files
  Scenario: A key for a file that is gone
    When a listed file is deleted and its key stays
    Then the list test fails, naming the key

  # Proved by: T::test_settings_reads_only_the_two_settings_files
  Scenario: The settings part runs alone
    When a change deletes a test function and changes "mypy.ini", and the guard runs with "--settings"
    Then it prints the "mypy.ini" finding only

  # Proved by: T::test_a_removed_list_entry_is_no_finding
  Scenario: A cleaned file leaves the list
    When a change removes a file's key from the Ruff list and holds no decision line
    Then the guard prints no finding line and exits 0

  # Proved by: T::test_a_removed_list_entry_is_no_finding
  Scenario: A removed entry that tightened
    When a change removes "disallow_untyped_defs = True" from a module's section
    Then the guard prints "gate config changed"

  # Proved by: T::test_an_added_list_entry_needs_its_key
  Scenario: A line naming only the settings file
    When "ruff.toml" gains the key "pkg/legacy.py" and the only decision line names "ruff.toml"
    Then the guard prints "list entry added: pkg/legacy.py" and exits 1

  # Proved by: T::test_an_added_list_entry_needs_its_key
  Scenario: A line naming the added file
    When "ruff.toml" gains the key "pkg/legacy.py" and a decision line holds "D-2" and "pkg/legacy.py"
    Then the finding prints "lifted by D-2" and the guard exits 0

  # Proved by: T::test_a_new_settings_file_is_one_finding
  Scenario: A new settings file
    When a change adds a "ruff.toml" that holds twenty keys and the base has none
    Then the guard prints one "gate config changed" line for it

  # Proved by: T::test_the_guard_imports_the_standard_library_only
  Scenario: The guard keeps to the standard library
    When the guard's imports are read
    Then each one is a module of the standard library

  # Proved by: P::test_lint_fails_on_an_unformatted_file
  Scenario: An unformatted file in a scaffolded project
    When a scaffolded project holds one unformatted Python file
    Then "make lint" exits 1 and prints "unformatted files: run make format"

  @manual
  Scenario: The reformatting keeps every syntax tree
    When all Python in scope is reformatted in stage 1
    Then no file's syntax tree differs and the suite passes the same number of tests

  @manual
  Scenario: The gate in CI is advisory
    When "make check-own-code" fails in the CI job
    Then the step is red and the job is green
