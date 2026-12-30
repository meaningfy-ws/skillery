# Traces to: openspec/changes/conformance-and-drift/specs/ (assurance-profile, epic-delivery, quality-checks), DEC-13.
# Each scenario's header names the automated test that proves it.
Feature: A project's profile and setup drift are reported, not left to memory
  The profile check fails an unenforced profile, the setup check reports drift and never gates, and
  delivery reads both.

  # Proved by: tests/test_conformance.py::test_removed_enforced_target_fails
  Scenario: An enforced check removed from the gate list
    When "check-architecture" is removed from CHECKS in a Standard project
    Then check_profile.py exits 1 with one line naming "layers" and "check-architecture"

  # Proved by: tests/test_conformance.py::test_unlogged_lowering_fails and
  # tests/test_conformance.py::test_lowering_with_a_decision_id_passes
  Scenario: A level lowered with no real decision id
    When an override lowers "layers" with the decision "yes", then with "DEC-4"
    Then the first exits 1 with one line naming "layers" and the forms DEC-n, D-n and ADR-n, the second gives no finding for the override

  # Proved by: tests/test_conformance.py::test_advisory_and_tester_rows_never_fail
  Scenario: Mutation in a Critical project
    When a Critical project has no mutation target in CHECKS
    Then check_profile.py gives no finding for the tester row

  # Proved by: tests/test_conformance.py::test_loosened_key_fails and
  # tests/test_conformance.py::test_tightened_key_passes
  Scenario: A loosened and a tightened key
    When "fail_under" in ".coveragerc" is 70, then 90, under Standard
    Then the first exits 1 with one line naming the file and the key, the second exits 0

  # Proved by: tests/test_conformance.py::test_loosened_key_fails and
  # tests/test_flow_delivery_text.py::test_checker_reads_profile_lines
  Scenario: A stage that loosened mypy.ini
    When the checker runs check_profile.py and it prints a line for "strict"
    Then item 1 is unmet, with that line as evidence

  # Proved by: tests/test_conformance.py::test_older_repo_one_line_each
  Scenario: A repository scaffolded at an older release
    When the manifest names a newer QUALITY_VERSION, a file the repository lacks and a changed script hash
    Then the check exits 1 with exactly one line for each

  # Proved by: tests/test_conformance.py::test_openspec_pin_line and
  # tests/test_conformance.py::test_pin_ahead_is_quiet
  Scenario: An OpenSpec check pin behind, and one ahead
    When the project's OPENSPEC_VERSION is older than the manifest's, then newer
    Then the first run prints one line naming both versions and exits 1, the second prints none

  # Proved by: tests/test_conformance.py::test_current_repo_is_silent
  Scenario: A current repository
    When the repository matches the manifest and the profile check is clean
    Then the check exits 0 and prints nothing

  # Proved by: tests/test_project_setup_templates.py::test_check_setup_offline_exits_2
  Scenario: No network
    When the manifest cannot be downloaded
    Then the check exits 2 with one line

  # Proved by: tests/test_conformance.py::test_rubric_flag_prints_each_row and
  # tests/test_conformance.py::test_rubric_has_sixteen_known_rows
  Scenario: Rating an existing repository
    When a person runs "make check-setup RUBRIC=1"
    Then sixteen rubric lines are printed, the three profile dimensions with their level and findings

  # Proved by: tests/test_flow_delivery_text.py::test_prepare_names_setup_check
  Scenario: Drift found
    When the setup check prints a pin behind in stage 1
    Then the line is in the PR body's follow-ups and the stage goes on without a question

  # Proved by: tests/test_flow_delivery_text.py::test_prepare_names_setup_check
  Scenario: A repository without the target
    When the Makefile has no "check-setup" target
    Then the lead skips the step and writes one line saying so in the PR body

  # Proved by: tests/test_conformance.py::test_openspec_pin_has_one_value
  Scenario: The OpenSpec pin raised in one place
    When "openspec/openspec-version.txt" is raised and the template's OPENSPEC_VERSION is not
    Then the one-value test fails naming the values

  # Proved by: tests/test_setup_manifest.py::test_manifest_is_fresh
  Scenario: A template changed without regenerating
    When a file under "project-setup/assets/templates/quality/" changes and "make bundles" was not run
    Then the freshness test fails naming the manifest
