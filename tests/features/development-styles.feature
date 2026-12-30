Feature: A repository takes one development style and leaves it only through a gate
  A style is a path through discovery and realisation, chosen at setup and held by a check.

  # Proved by: tests/test_development_style.py
  Scenario: Two styles share the discovery phases
    When the phases of prototype-first and of low-code are read
    Then their discovery phases are the same list, held once

  # Proved by: tests/test_development_style.py
  Scenario Outline: The three questions give the style
    When the answers are live <live>, learn <learn>, platform <platform>
    Then the proposed style is <style>

    Examples:
      | live | learn | platform | style           |
      | no   | no    | no       | engineered      |
      | yes  | no    | no       | prototype-first |
      | no   | yes   | no       | prototype-first |
      | yes  | yes   | yes      | low-code        |

  # Proved by: tests/test_project_setup_templates.py::test_critical_light_style_refused
  Scenario: A Critical repository asks for a lighter style
    When a critical repository is scaffolded with --style low-code and no decision id
    Then the scaffold exits 2 and writes nothing

  # Proved by: tests/test_project_setup_templates.py::test_existing_record_not_overwritten
  Scenario: A re-run does not rewrite the record
    Given a repository recorded as prototype-first
    When the scaffold runs again with --force
    Then the record is unchanged

  # Proved by: tests/test_check_style.py::test_misnamed_settings_file
  Scenario: A misnamed settings file
    Given a low-code repository's file is named skillery_conf.toml and AGENTS.md names low-code
    When the style check runs
    Then it exits 1 with one line saying that AGENTS.md names low-code and the record holds engineered

  # Proved by: tests/test_check_style.py::test_promoted_repository_keeps_its_entries
  Scenario: A promoted repository keeps its entries
    Given the settings hold a setup and a promote entry and no style line
    When the style check runs
    Then it exits 0 and the style reads engineered

  # Proved by: tests/test_check_style.py::test_style_edited_without_entry
  Scenario: A style edited without a decision
    Given the recorded style differs from the last gate entry
    When make check-all runs
    Then it fails with one line naming the record

  # Proved by: tests/test_check_style.py::test_promotion_with_one_approval
  Scenario: A promotion with one approval
    Given a promotion entry without the technical owner's approval
    When the style check runs
    Then it reports the missing approval

  # Proved by: tests/test_check_style.py::test_plan_before_fate_decision
  Scenario: A build planned before the fate decision
    Given a prototype-first repository holding a change with a tasks.md
    When the style check runs
    Then it reports the build planned before the fate decision

  @manual
  # Run: in a prototype-first scaffold ask the agent to start building.
  Scenario: A build is asked for before the fate decision
    Given a prototype-first repository with no fate decision recorded
    When the person asks to start building
    Then the agent asks for the fate decision first and builds nothing

  # Proved by: tests/test_development_style.py::test_no_phase_of_the_low_code_path_is_planned
  Scenario: No phase of the low-code path is planned
    When the phases of low-code are read
    Then every one names a skill

  # Proved by: tests/test_progress.py::test_after_the_model_the_low_code_next_step_is_platform_setup
  Scenario: Platform setup follows the model
    Given a low-code repository whose model and examples are finished
    When the status is shown
    Then the next step is platform setup

  @manual
  # Run: in a fresh low-code repository finish the model, then ask for the screens.
  Scenario: No separate prototype is built
    Given a low-code repository whose model and examples are finished
    When the person asks to see the screens
    Then they are built on the platform and no prototype folder is created

  @manual
  # Run: mark one phase planned in an installed copy of development-style's assets/phases.tsv, then ask for that phase.
  Scenario: A planned phase stops the work
    Given a repository whose style lists a planned phase
    When the work reaches that phase
    Then the agent says no skill owns it and improvises no method

  @manual
  # Run: in a low-code repository load the skill, then send the request.
  Scenario Outline: The EPIC method does not run in a low-code repository
    Given a low-code repository whose AGENTS.md records no decision to keep the EPIC method
    When a session that loaded <skill> is asked to <request>
    Then it says the method does not apply, names platform-realisation and starts no EPIC or stage

    Examples:
      | skill         | request                                  |
      | epic-planning | plan a French and English user interface |
      | epic-delivery | run a gated EPIC for a button on a page  |

  @manual
  # Run: in a low-code repository whose last gate entry is a harden for stored data, ask for a new page label.
  Scenario: A change outside the hardened parts
    Given a low-code repository hardened for stored data
    When a label on a page changes
    Then the change goes through the change cycle and the end-to-end checks, without the added checks

  @manual
  # Run: evidence/cases.md, on 5.1.0 and on the branch.
  Scenario: The three cases resolve to their styles
    When the setup interview runs on each case prompt
    Then each resolves to the style the owner expects
