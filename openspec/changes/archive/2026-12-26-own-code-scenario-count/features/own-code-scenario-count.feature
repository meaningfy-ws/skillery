Feature: The feature scenarios are counted by kind for the BDD decision
  Proven by the plan: D-1 to D-5 and INV-1, INV-2 in design.md.

  Scenario: Every scenario is listed once with one class
    Given the scenarios the count finds in the feature files under tests on the base commit
    When the list of scenarios is compared with them
    Then every scenario is in the list exactly once
    And its class is code, agent or manual

  Scenario: The sorting table adds up
    Given the sorting table tallied from the list
    When its three class columns are summed
    Then the sum equals the number of scenarios counted in the files

  Scenario: No feature file is changed
    Given the base commit of the list
    When the files under tests are compared with it at the stage's head
    Then no file differs

  Scenario: A failed assumption stops the sorting
    Given a BDD runner is a dependency of the test suite
    When the assumptions are checked
    Then nothing is sorted and the plan goes back to the planner

  Scenario Outline: The second reading decides whether the sort stands
    Given a sample of 28 scenarios sorted a second time without the first classes
    When <agree> of them have the same class in both readings
    Then <outcome>

    Examples:
      | agree | outcome                                                   |
      | 26    | the sort stands and the agreement is written under the table |
      | 25    | the rule gets an example and the files in doubt are sorted again |

  @manual
  Scenario: The owner decides on executable scenarios
    Given the sorting table and the question with its recommendation
    When the owner reads the number of scenarios about code
    Then the owner says whether they become executable in a new EPIC
    And the answer is logged in the decisions log
