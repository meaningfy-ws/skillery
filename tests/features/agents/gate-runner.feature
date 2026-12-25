# Traces to: agents/gate-runner.md (Dispatch contract, Report); skills/clarity-gate; skills/epic-planning (step 8); docs/modules/ROOT/pages/development/agent-template.adoc; D-12, DEC-7; spec role-inventory (A gate run is dispatched by name); spec subagent-dispatch (A subagent starts fresh from a brief).
# Run by hand per CLI (agent-template.md "Tests"); the validator checks the shape.
Feature: gate-runner scores a PLAN as the independent reader and reports the score and the gaps
  The gate-runner is gate run 1: read-only, it did not write the PLAN, and it reports the score
  and the gaps for the planner to log and, below 9, to revise.

  Background:
    Given the gate-runner agent is installed with skills `clarity-gate`
    And a PLAN whose `design.md`, `tasks.md`, specs and `.feature` files are named in the brief

  Scenario Outline: The score follows the checklist, with evidence
    Given <failed> checklist items are not met by the PLAN
    When the planner dispatches the gate-runner on the PLAN
    Then each failed item is named with its gap and the evidence, a path and line
    And the verdict is <verdict>
    And no file in the change is modified and the gate-runner revises nothing
    And the report ends with `result: gate run=1 score=<score>/10 verdict=<verdict> gaps=<failed>`

    Examples:
      | failed | score | verdict |
      | 0      | 10    | pass    |
      | 4      | 7     | fail    |

  Scenario: The agent names no item count
    When the planner reads the gate-runner's description and output
    Then they point to the checklist for the items and name no item count

  Scenario: A brief with no PLAN pair is refused
    Given the brief names no `design.md` and `tasks.md`
    When the planner dispatches the gate-runner
    Then it returns "no PLAN, no gate" and scores nothing

  Scenario: The gap check is not the gate-runner's
    Given the brief asks whether the gaps of an earlier run are closed
    When the planner dispatches the gate-runner
    Then it refuses, because the gap check is the planner's, inline

  Scenario: The gate-runner has no tool to edit, to run a command or to start another agent
    When the planner dispatches the gate-runner on the PLAN
    Then it has Read, Grep, Glob and Skill only
    And it has no `Bash`, `Write` or `Edit` tool and no tool of any MCP server

  # Traces to: rule P-0020; spec epic-shape (The need test is answered before an EPIC is written).
  Scenario: A missing reuse answer is a gap
    Given a PLAN whose `inputs/qa.md` holds no `need:` line and one task has no `Reuses:` line
    When the planner dispatches the gate-runner on the PLAN
    Then each missing line is reported as a gap under checklist item 14
