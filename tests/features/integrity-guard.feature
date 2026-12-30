# Traces to: openspec/changes/integrity-guard/specs/test-integrity-guard/spec.md (DEC-1 to DEC-6).
# Each scenario's header names the automated test that proves it; T = tests/test_check_test_integrity.py.
Feature: A weakened test, scenario, contract or gate fails without a decision
  One guard compares the tree with the merge base, and the stage checker reads its result.

  # Proved by: T::test_removed_test_is_found_with_its_base_line
  Scenario: A deleted test
    When a change deletes a test function and no decision line names its file
    Then the guard prints "<file>:<line>: test removed: <name>: ..." and exits 1

  # Proved by: T::test_strengthening_is_clean
  Scenario: A strengthening change
    When a change only adds tests or assertions
    Then the guard prints no finding line and exits 0

  # Proved by: T::test_no_merge_base_exits_2_naming_base
  Scenario: No merge base
    When BASE has no merge base with HEAD
    Then the guard exits 2 with a message naming BASE

  # Proved by: T::test_decision_in_open_change_log_lifts_but_archive_does_not
  Scenario: A lifted finding
    When the decisions log holds "D-3 · tests/unit/test_order.py: merged"
    Then the removal in that file prints "lifted by D-3" and the guard exits 0

  # Proved by: T::test_lift_is_per_path
  Scenario: A decision on another path
    When the only decision line names "tests/unit/test_a.py"
    Then a finding in "tests/unit/test_b.py" still fails

  # Proved by: T::test_profile_tier_changes
  Scenario: Tier lowered
    When the profile's tier changes from critical to standard with no decision
    Then each row whose level falls is a finding and the guard exits 1

  # Proved by: T::test_profile_tier_changes
  Scenario: Tier raised
    When the tier changes from standard to critical
    Then the guard reports no profile finding

  # Proved by: T::test_settings_of_both_sides_are_compared
  # Proved by: T::test_deleted_profile_is_a_finding
  Scenario: A settings file deleted
    When a branch deletes a skillery-conf.toml that says tier = "critical"
    Then each row whose level falls from Critical to Standard is a finding and the guard exits 1

  # Proved by: T::test_settings_of_both_sides_are_compared
  Scenario: A settings file added
    When a branch adds a skillery-conf.toml with tier = "script" to a repository that had none
    Then each row whose level falls from Standard to Script is a finding and the guard exits 1

  # Proved by: T::test_settings_of_both_sides_are_compared
  Scenario: The old files moved
    When a branch replaces the two old files by the file that skillery_conf.py move wrote
    Then the guard reports no profile finding

  # Proved by: T::test_settings_of_both_sides_are_compared
  Scenario: A default repository moved
    When a branch deletes the two old files of an engineered Standard repository with no override and adds no file
    Then the guard reports no profile finding

  # Proved by: T::test_a_first_scaffold_lowers_nothing
  Scenario: A first scaffold
    When the merge base has no scripts/quality/assurance-tiers.tsv
    Then the guard reports no profile finding

  # Proved by: T::test_suppressions_are_counted_last_with_exit_unchanged
  Scenario: Two noqa comments added
    When a change adds two "# noqa" comments and nothing else
    Then the guard prints "suppressions added: 2" and exits 0

  # Proved by: tests/test_assurance_profile.py::test_standard_and_critical_check_lists_hold_check_integrity
  Scenario: Script tier
    When a project is scaffolded with --assurance script
    Then CHECKS does not hold check-integrity

  # Proved by: skills/stage-check/SKILL.md, Check item 1 (the checker runs the base's copy of the guard)
  Scenario: The checker meets an unlifted line
    When the guard prints a finding with no "lifted by" on the stage's head
    Then the checker marks item 1 unmet
