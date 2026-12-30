# Traces to: openspec/changes/assurance-profile/specs/assurance-profile/spec.md (DEC-14).
# Each scenario's header names the automated test that proves it; the @manual outline is run by hand.
Feature: A project's assurance tier decides which checks block
  One registry of checks and tiers drives the scaffold, so the tier chosen is the tier enforced.

  # Proved by: tests/test_assurance_profile.py::test_registry_rows_are_well_formed and
  # tests/test_project_setup_templates.py::test_lists_follow_the_registry[critical]
  Scenario: A tester-enforced concept never reaches a gate list
    When the mutation row is read for the Critical tier
    Then its level is enforced, its enforcer is tester, and no Makefile list names it

  # Proved by: tests/test_project_setup_templates.py::test_malformed_registry_line_fails
  Scenario: A malformed row stops the scaffold
    When a registry line has six fields
    Then the scaffold exits 1 with one line naming the file, the line number and the field, and writes nothing

  # Proved by: tests/test_project_setup_templates.py::test_lists_follow_the_registry[standard]
  Scenario: Without the flag the lists are the Standard column's
    When a product is scaffolded without --assurance
    Then CHECKS and ADVISORY are the registry's make rows at enforced and at advisory in the Standard column, in row order

  # Proved by: tests/test_project_setup_templates.py::test_lists_follow_the_registry[script]
  Scenario: Script blocks only the cheap checks
    When a product is scaffolded with --assurance script and the registry this change ships
    Then CHECKS is "lint typecheck check-bindings" and ADVISORY is "check-semgrep test"

  # Proved by: tests/test_project_setup_templates.py::test_advisory_failure_does_not_block
  Scenario: An advisory failure does not block
    When every check in CHECKS passes and one in ADVISORY fails
    Then make check-all prints one warning naming the advisory checks and exits 0

  # Proved by: tests/test_project_setup_templates.py::test_edited_row_moves_list and
  # test_removed_row_leaves_lists (a registry edit moves the lists with scaffold.sh unchanged)
  Scenario: A row added later joins its list
    When a registry row check-integrity enforced at Standard is added and a Standard project is scaffolded
    Then CHECKS ends with check-integrity and scaffold.sh is unchanged

  # Proved by: tests/test_project_setup_templates.py::test_one_tier_everywhere[critical] and
  # test_profile_records_archetype_and_tier
  Scenario: One tier everywhere
    When a library is scaffolded with --assurance critical
    Then the settings say archetype "library" and tier "critical", the Makefile holds Critical's lists, and AGENTS.md names the Critical tier

  # Proved by: tests/test_project_setup_templates.py::test_conflicting_flag_is_refused
  Scenario: An existing profile wins over a conflicting flag
    Given the target's settings say tier "script"
    When the scaffold runs with --assurance standard
    Then the scaffold exits 2 naming both tiers and writes nothing

  # Proved by: tests/test_project_setup_templates.py::test_default_tier_of_a_set_up_repository_wins
  Scenario: The default tier of a set-up repository wins too
    Given the target has the registry and no settings file
    When the scaffold runs with --assurance critical
    Then the scaffold exits 2 naming "standard" and "critical" and writes nothing

  # Proved by: tests/test_project_setup_templates.py::test_no_profile_for_doc_only_or_minimal
  Scenario: doc-only and minimal get no profile
    When a doc-only repository, or a --minimal one, is scaffolded without the flag
    Then no tier is written, no registry is installed and AGENTS.md has no tier line

  # Proved by: tests/test_conformance.py::test_agents_names_the_tier_of_the_settings
  Scenario: A Critical repository loses its settings file
    When AGENTS.md names the Critical tier and no settings file exists
    Then check_profile.py exits 1 with one line saying that AGENTS.md names "critical" and the settings give "standard"

  # Proved by: tests/test_conformance.py::test_unreadable_inputs_exit_2[no-tier-and-no-style-table]
  Scenario: No tier written and no style table
    When the settings hold no tier and scripts/quality/development-styles.tsv is absent
    Then check_profile.py exits 2 with one line naming that file and the scaffold re-run

  # Proved by: tests/test_project_setup_templates.py::test_script_skeleton and
  # test_script_agents_has_no_spine_or_layers
  Scenario: Script has no spine and no test tiers
    When a product is scaffolded with --assurance script
    Then neither openspec/ nor tests/unit/ exists, tests/test_smoke.py exists, and AGENTS.md mentions neither openspec/ nor .importlinter

  # Proved by: tests/test_project_setup_templates.py::test_refusals
  Scenario Outline: Script refuses what needs a heavier tier
    When a product is scaffolded with --assurance script and <flag>
    Then the scaffold exits 2 with one line naming that flag and writes nothing

    Examples:
      | flag                 |
      | --ui-tool playwright |
      | --test-queue         |
      | --neo4j              |
      | --deployable         |

  # Run by hand once per tier; nothing automated runs make install on a scaffolded project.
  @manual
  Scenario Outline: Each tier's skeleton passes its own gate
    When a product is scaffolded with --assurance <tier> and make install && make check-all runs on it
    Then make check-all exits 0

    Examples:
      | tier     |
      | script   |
      | standard |
      | critical |
