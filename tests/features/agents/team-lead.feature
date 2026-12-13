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
    Given the team-lead agent is installed with skills `epic-delivery`, `guardrails`, `meaningfy-code-review`, `spec-stewardship`, `meaningfy-git-workflow`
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

  # D-48 F-7. The lead's code-intelligence tools are named, not wildcarded, for Serena.
  Scenario: The lead's tools name the three Serena tools and keep GitNexus
    Given the team-lead agent definition is read
    When its `tools` list is inspected
    Then it names `mcp__serena__rename_symbol`, `mcp__serena__safe_delete_symbol` and `mcp__serena__get_diagnostics_for_file` exactly
    And it holds no `mcp__serena__*` wildcard
    And it keeps `mcp__gitnexus__*`

  # DEC-1; D-1; flow-delivery DEC-3, D-4, D-8. Spec epic-delivery: One session runs an EPIC from its first stage to its archive.
  Scenario: The note is committed before the merge
    Given a stage whose check has passed
    When the team-lead closes the stage
    Then it commits the hand-over note as the pull request's last commit
    And only then starts the merge command, asking nobody
    And after the merge it offers the compaction in one line and starts the next stage's Prepare in the same session

  # lead-economy DEC-2, DEC-4, DEC-5; D-1, D-3. Spec subagent-dispatch: The lead's model follows the appetite.
  Scenario Outline: The lead on sonnet hands a hard call up and names the next model
    Given the team-lead runs on sonnet for a <appetite> EPIC
    When <event>
    Then it <does>

    Examples:
      | appetite | event                                                          | does                                                                                          |
      | SMALL    | a decision comes up that the PLAN gives no recommendation for  | spawns one opus subagent with a fresh brief for that judgement, then records the `D-n` itself |
      | MEDIUM   | `impact` returns HIGH on a task's symbol                       | spawns one opus subagent for the split decision and does not switch its own model             |
      | SMALL    | it writes the stage's hand-over note                           | starts the Prompt with `Start on sonnet (guardrails §5).`                                      |
