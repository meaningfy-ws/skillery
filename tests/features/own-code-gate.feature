# Traces to: openspec/changes/archive/2026-12-26-own-code-gate/specs/quality-checks/spec.md and
# openspec/changes/archive/2026-12-26-own-code-gate/specs/test-integrity-guard/spec.md (DEC-1 to DEC-5, DEC-8).
# Each scenario's header names the automated test that proves it; G = tests/test_own_code_gate.py,
# T = tests/test_check_test_integrity.py, P = tests/test_project_setup_templates.py.
Feature: Skillery's own Python passes the lint and format checks it ships
  The gate runs the shipped Ruff and formatter checks on our own code, and the guard keeps the list.

  # Proved by: G::test_an_unlisted_finding_fails
  Scenario: A new finding in a clean file
    When a file outside the list gains a comparison with a magic value
    Then the gate fails, naming the file, the line and "PLR2004"

  # Proved by: G::test_settings_are_the_template
  Scenario: A setting other than the template's
    When the root "ruff.toml" sets "line-length = 120"
    Then the settings test fails, naming the key

  # Proved by: G::test_list_keys_are_tracked_files
  Scenario: A key for a file that is gone
    When a listed file is deleted and its key stays
    Then the list test fails, naming the key

  # Proved by: T::test_settings_reads_only_the_settings_files
  Scenario: The settings part runs alone
    When a change deletes a test function and changes "ruff.toml", and the guard runs with "--settings"
    Then it prints the "ruff.toml" finding only

  # Proved by: T::test_settings_an_unrelated_open_change_does_not_lift
  Scenario: An unrelated open change's line
    When a branch changes "ruff.toml", the only decision line naming it is in the "design.md" of an open change the branch changed no file of, and the guard runs with "--settings"
    Then it prints the finding unlifted and exits 1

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
