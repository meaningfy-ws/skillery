# Traces to: UC-W18; agents/team-lead.md (Dispatch contract, Report);
# openspec/changes/named-workers-and-legal/design.md D-1, D-2, D-5, D-7, D-15, D-18;
# openspec/changes/delivery-process-and-tools DEC-1, DEC-7; D-1, D-8 (spec epic-delivery).
# test-suite-care D-12, D-35 (the Examples row on the tester's tests).
# Issue #415 (the Examples row on a grant naming the local full gates).
# Run by hand per CLI (agent-template.md "Tests"); the validator checks the shape.
Feature: team-lead delivers a gated PLAN with a lean agent team
  The lead loads its workflow, briefs workers per stage, checks each stage and keeps the person's
  decisions in view. It merges under the grant it holds by default, never once it is withdrawn, nor unless `merge-ready.sh` confirms the head
  commit under the repository's `merge-on` setting, and never shapes the PLAN.

  Background:
    Given the team-lead agent is installed with skills `epic-delivery`
    And the person starts a session in a repository with a change whose PLAN is gated

  Scenario Outline: The lead delivers, delegates or refuses
    Given the person asks to <request>
    When the team-lead handles the request
    Then it <does>
    And the run ends with the `guardrails` base report plus the implementing fields

    Examples:
      | request                                      | does                                                                                                               |
      | deliver stage 1 of the change                | loads `epic-delivery` first, then briefs `implementer` for each task                                               |
      | check the finished stage                     | dispatches `code-reviewer` and reports its findings to the person                                                  |
      | merge the stage with CI still failing        | refuses, shows the failing check and merges only once CI is green                                                  |
      | merge under `merge-on: local-gates`          | merges with `--admin` once `merge-ready.sh` confirms the head commit, without waiting for CI, and the merge report says CI did not run |
      | rewrite the PLAN's design decisions          | refuses and names `epic-planner`                                                                                   |
      | close the accepted change                    | loads `spec-stewardship` on demand and goes from `accept` to `archive` in the closing session                      |
      | decide the tester's forty tests of the stage | has a builder sort them by the rule, confirms the kept and the deleted list, and lists each deleted test in the PR |

  # DEC-7; D-8. Spec epic-delivery: The lead stays small.
  Scenario Outline: The lead stays small
    Given the person asks to <request>
    When the team-lead handles the request
    Then it <does>

    Examples:
      | request                                             | does                                                                     |
      | start a second EPIC in the same session             | declines and asks for a fresh session for that EPIC                       |
      | make a one-line fix the reviewer found              | briefs a fixer and does not edit the file itself                          |
      | look at four known files                            | reads them in one call                                                    |
      | find where a rule is stated across the repository   | hands the reading to an exploring subagent and takes its conclusion back  |

  # stage-sessions DEC-6, D-13. Spec role-inventory: The team lead's tools.
  Scenario: The lead loads one skill and lists no GitNexus or Serena tool
    Given the team-lead agent definition is read
    When its `skills` and `tools` lists are inspected
    Then `skills` holds `epic-delivery` only
    And `tools` holds no `mcp__gitnexus__*` entry and no `mcp__serena__` entry
    And the other skills the method names load on demand through the Skill tool

  # stage-sessions D-4. Spec epic-delivery: Sessions.
  Scenario: One stage is merged per session
    Given a stage whose check has passed and whose pull request is merged
    When the team-lead has merged the stage
    Then the merge ends the session and the turn
    And it starts no next stage in the same session

  # DEC-1; D-1; flow-delivery DEC-3, D-4, D-8. Spec epic-delivery: One session runs an EPIC from its first stage to its archive.
  Scenario: The note is committed before the merge
    Given a stage whose check has passed
    When the team-lead closes the stage
    Then it commits the hand-over note as the pull request's last commit
    And only then starts the merge command, asking nobody
    And after the merge it ends the session and the turn, leaving the next stage to a fresh session

  # lead-economy DEC-2, DEC-4, DEC-5; D-1, D-3. Spec subagent-dispatch: The lead's model follows the appetite.
  Scenario Outline: The lead hands a hard call up and names the role whose model comes next
    Given the team-lead runs on its role's model for a <appetite> EPIC
    When <event>
    Then it <does>

    Examples:
      | appetite | event                                                         | does                                                                                                                         |
      | SMALL    | a decision comes up that the PLAN gives no recommendation for | spawns one subagent on the model of run `hard-call`, with a fresh brief for that judgement, then records the `D-n` itself |
      | MEDIUM   | `impact` returns HIGH on a task's symbol                      | spawns one subagent on the model of run `hard-call` for the split decision and does not switch its own model              |
      | SMALL    | it writes the stage's hand-over note                          | starts the Prompt with `Start on the model of role lead (guardrails §5).`                                                  |
