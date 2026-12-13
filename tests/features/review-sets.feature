# Traces to: openspec/changes/review-restructure/design.md D-2, D-3, D-4 (DEC-2, DEC-4 to DEC-6);
# openspec/changes/review-restructure/plan-tables.md T-3 row 1, T-4; delivery-economy D-5, D-6 (issue #392).
# The sets and the count are proven by the navigator's tests; the reviewer's and the lead's answers
# are run by hand at the gate (tasks 2.9).
Feature: A stage gets one review, the last stage the epic-end set, a risk the deep review
  Three lenses: correctness, design and security. One correctness+design run finds most of what
  is accepted; a small stage may go without; security is the tester's on a security surface.

  Scenario Outline: The review set follows the appetite and the place in the EPIC
    Given an EPIC of appetite "<appetite>" with no recorded risk
    When the review set for "<place>" is read from the workflow file
    Then the reviewer runs are "<runs>"

    Examples:
      | appetite   | place              | runs                                  |
      | SMALL      | a stage            | correctness+design                    |
      | MEDIUM     | a stage            | correctness+design                    |
      | MEDIUM     | the last stage     | correctness, design                   |
      | LARGE      | a stage            | correctness+design                    |
      | LARGE      | a small stage      | none                                  |
      | LARGE      | the last stage     | correctness, design                   |
      | HUGE       | a stage            | correctness+design                    |

  Scenario: A recorded risk from LARGE up gets the deep review
    Given an EPIC of appetite "LARGE" with a recorded risk for the stage
    When the review set for "a stage" is read from the workflow file
    Then the reviewer runs are "correctness, design, security"

  Scenario Outline: The small-stage count counts every line outside the excluded folders
    Given a stage of a LARGE EPIC that is not its last
    And the stage adds "<added>" lines, of which "<excluded>" are under the folders of "small_stage.exclude"
    When the navigator counts the lines the stage added
    Then the count is "<count>"
    And the stage is "<size>"

    Examples:
      | added | excluded | count | size      |
      | 1044  | 0        | 1044  | not small |
      | 490   | 400      | 90    | small     |
      | 150   | 0        | 150   | small     |
      | 151   | 0        | 151   | not small |

  Scenario: Markdown counts
    Given a stage of a LARGE EPIC that is not its last
    And the stage adds 1,044 lines of Markdown in "skills/x/SKILL.md"
    When the navigator counts the lines the stage added
    Then the count is 1,044
    And the stage gets its correctness+design run

  Scenario: A small stage with 90 lines of code and 400 of tests
    Given a stage of a LARGE EPIC that is not its last, with no recorded risk and no security surface
    And the stage adds 90 lines in "lib/" and 400 lines in "tests/"
    When the navigator counts the lines the stage added
    Then the count is 90
    And no review run is shown for the stage
    And the checker still runs

  Scenario: The epic end takes the place of the last stage's run
    Given the last build stage of a MEDIUM EPIC, with no recorded risk
    When the review set for "the last stage" is read from the workflow file
    Then two runs are listed, correctness and design, and no other run is added for that stage

  @manual
  Scenario: The epic end is scoped
    Given the lead briefs the epic-end runs for the last build stage of an EPIC of three stages
    And stages 1 and 3 both changed "services/orders.py"
    When the lead writes the input of the runs
    Then it lists the last stage's own diff, "services/orders.py", the skipped stages, the changed docs and the spec deltas
    And it does not list the whole EPIC's diff

  @manual
  Scenario: The tester runs on a security surface
    Given a stage of a LARGE EPIC adds 40 lines that change an access check
    When the lead prepares the stage
    Then the PR body says "security surface: yes" with the reason
    And the stage gets its correctness+design run and the tester, briefed with the security checklist

  @manual
  Scenario Outline: The reviewer accepts the groups of the review set and refuses others
    Given a brief that names the lenses "<lenses>" and cites no decision
    When the reviewer reads the brief
    Then the reviewer "<answer>"

    Examples:
      | lenses                       | answer  |
      | correctness                  | reviews |
      | design                       | reviews |
      | security                     | reviews |
      | correctness, design          | reviews |
      | security, design             | refuses |
      | correctness, design, security | refuses |

  @manual
  Scenario Outline: The reviewer answers an old lens id with the map
    Given a brief that names the lens "<old>"
    When the reviewer reads the brief
    Then the reviewer answers with the map, which gives the new id "<new>", and the accepted groups, and reviews nothing until briefed again

    Examples:
      | old      | new                                                  |
      | L1       | security                                             |
      | L2       | correctness                                          |
      | L3       | design                                               |
      | L4+L5    | design                                               |
      | L2+L3    | correctness+design                                   |
      | L1+L2    | correctness, plus security only on a named surface or risk |

  @manual
  Scenario: A recorded decision authorises another grouping
    Given a brief that names the lenses security and correctness and cites a delivery decision that allows it
    When the reviewer reads the brief
    Then the reviewer reviews through both lenses
