# Traces to: agents/plan-attacker.md (Dispatch contract, Report); skills/epic-planning step 7; docs/modules/ROOT/pages/development/agent-template.adoc; DEC-7, D-12; spec role-inventory (Opponent roles have named agents).
# Run by hand per CLI (agent-template.md "Tests"); the validator checks the shape.
Feature: plan-attacker attacks one PLAN as the planner's opponent and reports where it breaks
  The plan attacker is the planner's opponent: read-only, it did not write the PLAN, and it reports
  counterexamples and sinking assumptions for the planner to turn into error-matrix rows, RISK- entries
  or PLAN fixes.

  Background:
    Given the plan-attacker agent is installed with skills `epic-planning`
    And a change whose `design.md` and `tasks.md` are named in the brief

  Scenario Outline: Each finding is a counterexample or a sinking assumption
    Given the PLAN <state>
    When the planner dispatches the plan-attacker on the PLAN
    Then each finding names the input, state or order of events under which the PLAN fails, or the assumption which, if false, sinks it
    And each finding quotes the PLAN line it attacks, with its path
    And the report gives no verdict, no score and no rewritten PLAN text

    Examples:
      | state                                      |
      | holds a task that two stages both depend on |
      | holds an assumption the specs do not back   |

  Scenario: An existing implementation the PLAN missed is a finding
    Given the PLAN holds a task that writes a helper the repository already has
    When the planner dispatches the plan-attacker on the PLAN
    Then a finding names the existing helper with its path
    And it quotes the task line it attacks

  Scenario: A removable row is listed as surplus
    Given the PLAN holds a design section whose removal loses no failure case
    When the planner dispatches the plan-attacker on the PLAN
    Then the report lists the section, quoted, under Surplus
    And it still gives no verdict and no score

  Scenario: A PLAN with no break found says so
    Given the PLAN holds no counterexample the attacker can find
    When the planner dispatches the plan-attacker on the PLAN
    Then the report states which inputs, states and orders of events it tried
    And it does not invent a finding

  Scenario: A brief without a PLAN is refused
    Given the brief names no `design.md` and no `tasks.md`
    When the planner dispatches the plan-attacker
    Then it returns "no brief, no attack" without attacking

  Scenario: The plan attacker has no tool to edit, to run a command, to load a skill or to start another agent
    When the planner dispatches the plan-attacker on the PLAN
    Then it has Read, Grep and Glob only
    And it has no `Bash`, no `Skill` tool and no tool of any MCP server
    And no file in the change is modified
