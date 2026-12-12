# Traces to: openspec/changes/delivery-economy/design.md D-10 (DEC-5, DEC-11; issue #366).
# Proven by the tests of agent-runtime's enforcement data (task 3.3) and one run by hand (task 3.8).
Feature: Builders run their task's gate and the lead runs the heavy lanes
  Two builders in one worktree lose time and each other's environment when both run everything.

  Scenario Outline: A heavy lane or an environment sync depends on who runs it
    Given a worktree shared by the lead and a builder
    When the "<who>" runs "<command>"
    Then the command is "<result>"

    Examples:
      | who     | command           | result  |
      | builder | make check-all    | denied  |
      | builder | make test-fast    | denied  |
      | builder | pytest --testmon  | denied  |
      | builder | uv sync           | denied  |
      | builder | make test-changed | allowed |
      | lead    | make check-all    | allowed |
      | lead    | uv sync           | allowed |

  Scenario: The denial tells the builder what to do
    Given a worktree shared by the lead and a builder
    When the builder runs "make check-all"
    Then the message names the task gate to run instead

  @manual
  Scenario: A real builder session is stopped and goes on with its gate
    Given a stage whose builder is told to run the full gate
    When the builder runs it
    Then the run is denied
    And the builder runs its task gate and reports it
