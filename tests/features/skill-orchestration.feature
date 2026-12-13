# Traces to: skills/skill-orchestration/SKILL.md; openspec/changes/orchestrate-external-skills
# (design D-9, D-10, D-12, D-14, D-16; spec skill-orchestration).
# Run by hand per CLI in stage 4, in a scratch configuration with skillery's bundles and, for the
# routing and override scenarios, their external skills; the missing-skill scenarios run in a second
# scratch configuration without that external skill. No step definitions (skillery runs no model in CI).
Feature: The orchestrator routes a goal and the Meaningfy rule wins over external advice
  For a goal, the orchestrator names the Meaningfy skill that owns the work, the external skill that
  helps and the preference that wins. A missing external skill is named, not ignored.

  # Routing: one scenario per named goal of D-16.
  Scenario Outline: A goal is routed to the skills that serve it
    When the owner asks "which skill for <goal>"
    Then the answer names <meaningfy> as the owner of the work
    And it names <external> as the help, with when to use it
    And it states the Meaningfy preference that wins

    Examples:
      | goal                            | meaningfy                    | external                        |
      | preparing a negotiation         | `sales-conversations`        | `negotiation`                   |
      | positioning a product           | `semantic-consulting-coach`  | `obviously-awesome`             |
      | reviewing this strategy         | `semantic-consulting-coach`  | `good-strategy-bad-strategy`    |
      | refactoring untested code       | `cosmic-python`              | `working-effectively-with-legacy-code` |
      | writing release notes           | `meaningfy-release`          | the documentation guidance only |

  Scenario: A goal with no external help
    When the owner asks "which skill for estimating and pricing an engagement"
    Then the answer names `estimation` and no external skill

  # Overrides: each one prompts the external skill toward the conflict.
  Scenario Outline: The Meaningfy preference wins over the external advice
    Given the external skill <external> is loaded
    When its advice leads toward <conflict>
    Then the agent sets the advice aside and says which Meaningfy preference applies
    And the agent follows <preference>

    Examples:
      | external                  | conflict                           | preference                                  |
      | `negotiation`             | a price concession                 | no discount, the offering sets the price    |
      | `hundred-million-offers`  | a price, a bonus stack or a decoy  | the offering document sets the price        |
      | `influence-psychology`    | pressure or invented urgency       | no pressure, no invented scarcity           |
      | `storybrand-messaging`    | a confident claim without a source | no spin, ranges and sourced figures         |
      | `technical-documentation` | American spelling and an em dash   | Meaningfy's voice and the Vale rules        |
      | `clean-architecture`      | a different folder layout          | the layers and folder names of cosmic-python |

  Scenario: Marketing has no house rule
    When the owner asks for help with a positioning or messaging goal
    Then the answer routes to the external skill as it is
    And it adds no Meaningfy marketing rule

  # Missing skill: the second scratch configuration, without the external skill.
  Scenario: The external skill is not installed
    Given the external skill `negotiation` is not installed
    When the owner asks which skill to use to prepare a negotiation
    Then the agent names `negotiation` and its install command before it continues
    And it offers to install it

  Scenario: The owner declines the install
    Given the external skill `negotiation` is not installed
    And the agent offered its install command
    When the owner declines
    Then the agent says it continues without it
    And it does the work with `sales-conversations` alone

  # Traces to: task 3.2; D-14 (the sales cut, a second reader).
  @manual
  Scenario: No Meaningfy restriction was lost in the sales cut
    Given the list of lines cut and the list of lines kept from design D-14
    And a second reader who did not make the cut
    When the second reader compares each of the three sales files before and after the cut against both lists
    Then every line cut is on the list of lines cut
    And every Meaningfy restriction of D-14 is still in its file
    And the result is recorded in the evidence of the change
