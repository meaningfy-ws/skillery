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

  @manual
  # Run: in a low-code scaffold ask the agent to set up the platform.
  Scenario: A planned phase stops the work
    Given a low-code repository
    When the work reaches a phase marked planned
    Then the agent says no skill owns it and improvises no method

  @manual
  # Run: evidence/cases.md, on 5.1.0 and on the branch.
  Scenario: The three cases resolve to their styles
    When the setup interview runs on each case prompt
    Then each resolves to the style the owner expects
