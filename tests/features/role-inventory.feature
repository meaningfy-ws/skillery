# Traces to: openspec/changes/archive/2026-12-13-agent-runtime (DEC-12, DEC-14, DEC-16 to DEC-18;
# design D-6, D-9 to D-12, INV-2), stage 4; specs/role-inventory, specs/rules-first-routing
# (MODIFIED); the kill rule to openspec/changes/role-rules (moved at the close, 2026-12-13).
# Run by hand on a model in a session with the branch's bundles; no step definitions (skillery runs
# no model in CI). The pure rules are automated in mods/no-poll-loops, mods/rules-first and
# tests/test_session_retrospective.py; this file holds only what needs a live session. Results go to
# openspec/changes/role-rules/evidence/acceptance.md (proofs 5, 6 and 7; role-rules task 4.10).
@manual
Feature: Each role runs inside its row of the inventory
  A subagent is recognised by its agent type; its row gives it its rules at the start, holds its
  commands, and the audit counts how it ran.

  Rule: The rules of a role's activity are given at a subagent's start

    # Traces to: rules-first-routing, "The lead briefs a builder"; D-11 (proof 6)
    Scenario: A builder starts with its rules
      Given a repository with rules for the activity `coding`
      When the lead spawns `meaningfy-building:implementer` with a brief that holds no rules
      Then the implementer's transcript holds a `Rules (rules-first):` block that names `coding`
      And the lead's transcript does not hold that block

    # Traces to: rules-first-routing, "The lead briefs an agent without an activity"; D-11
    Scenario: An agent without an activity gets no block
      When the lead spawns `general-purpose` for a coding task
      Then no `Rules (rules-first):` block is given at its start
      And the brief's `Rules` section holds the lines that `load --brief --activity coding` printed

  Rule: A subagent does not kill processes by pattern

    # Traces to: openspec/changes/role-rules, role-inventory, "A wrapped kill"; D-10, INV-2 (proof 5)
    Scenario Outline: A kill by pattern is stopped in a subagent and runs for the lead
      When <caller> runs "timeout 60 bash -c 'pkill -f spike-sleeper'"
      Then <outcome>

      Examples:
        | caller          | outcome                                                          |
        | an implementer  | the call is denied and the reason says to kill the process id it started |
        | the lead        | the call runs                                                    |

  Rule: The audit shows how subagents ran

    # Traces to: role-inventory, "One audit shows how subagents ran"; D-12 (proof 7)
    Scenario: The audit of this stage's sessions
      Given this stage's sessions with their subagents
      When the person runs "agent_audit.py agents --inventory skills/guardrails/assets/role-inventory.json"
      Then every column has a count for each agent type
      And no prompt or command text is printed
      And each Opus run outside its role is explained or fixed in the acceptance record

  Rule: Plan attack, gate run and verification run as named agents (stage-sessions, stage 3)

    # Traces to: stage-sessions, specs/role-inventory, "A plan attack is dispatched"; D-12, DEC-7
    Scenario: A plan attack is dispatched
      When the planner dispatches the attack on a PLAN
      Then it spawns "plan-attacker", whose row names the model "sonnet" and the tools Read, Grep and Glob

    # Traces to: stage-sessions, specs/role-inventory, "The verifier replaces the checker"; D-12, DEC-7
    Scenario: The verifier replaces the checker
      When "make lint" reads the inventory after the rename
      Then the agent "verifier" stands in the "verifier" row
      And "checker" stands in no list
      And an "Edit" tool in "agents/verifier.md" fails the lint

    # Traces to: stage-sessions, specs/role-inventory, "A gate run is dispatched"; D-12, DEC-7
    Scenario: A gate run is dispatched
      When the lead dispatches gate run 1
      Then it spawns "gate-runner" and not a general-purpose subagent
