# Traces to: openspec/changes/delivery-economy/design.md D-5, D-6 (DEC-6; issue #392).
# The sets are proven by the navigator's tests; the reviewer's answers are run by hand at task 2.8.
Feature: A stage gets one review and the epic end gets the wide one
  Two lenses per stage find most of what is accepted. The rest runs once, over the whole EPIC.

  Scenario Outline: The review set follows the appetite and the place in the EPIC
    Given an EPIC of appetite "<appetite>" with no recorded risk
    When the review set for "<place>" is read from the workflow file
    Then the reviewer runs are "<runs>"

    Examples:
      | appetite | place    | runs               |
      | SMALL    | a stage  | L2+L3              |
      | MEDIUM   | a stage  | L2+L3              |
      | MEDIUM   | epic end | L2, L3+L4+L5, (L1) |
      | LARGE    | a stage  | L2+L3              |
      | LARGE    | epic end | L2, L3+L4+L5, (L1) |

  @manual
  Scenario Outline: The reviewer accepts the groups of the review set and refuses others
    Given a brief that names the lenses "<lenses>" and cites no decision
    When the reviewer reads the brief
    Then the reviewer "<answer>"

    Examples:
      | lenses             | answer  |
      | L2, L3             | reviews |
      | L3, L4, L5         | reviews |
      | L4, L5             | reviews |
      | L1                 | reviews |
      | L1, L4             | refuses |
      | L1, L2, L3, L4, L5 | refuses |

  @manual
  Scenario: A recorded decision authorises another grouping
    Given a brief that names the lenses L1 and L2 and cites a delivery decision that allows it
    When the reviewer reads the brief
    Then the reviewer reviews through both lenses
