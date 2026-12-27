# Traces to: openspec/changes/delivery-economy/design.md D-9 (DEC-5; issue #367).
# Proven by mods/no-poll-loops/no-poll-loops.test.mjs; each example is a test case there.
Feature: An agent waits for a notice, not with tail
  A wait built from tail holds a session open and can outlive the run it waits for.

  Scenario Outline: A wait built from tail is denied
    When an agent runs "<command>"
    Then the command is denied
    And the message says to run a long command once in the background and end the turn, as its notice wakes the agent

    Examples:
      | command                                        |
      | timeout 590 tail --pid=4711 -f /dev/null       |
      | tail -f run.log \| grep -m1 exit                |
      | tail -F run.log \| tr a b \| grep -q exit        |
      | tail --follow run.log \| grep --max-count=1 exit |
      | timeout 590 tail -f run.log                    |

  Scenario Outline: The message for a sleep loop names the replacement for its wait
    When an agent runs "<command>"
    Then the command is denied
    And the message names <replacement>

    Examples:
      | command                                                   | replacement                         |
      | until [ -f .gates/validate.exit ]; do sleep 15; done      | the background run and its notice   |
      | while true; do sleep 5; gh run list --limit 1; done       | the blocking gh commands            |
      | until nc -z localhost 5432; do sleep 1; done              | a healthcheck and compose --wait    |

  Scenario Outline: A near miss is allowed
    When an agent runs "<command>"
    Then the command runs

    Examples:
      | command                              |
      | tail -n 40 run.log                   |
      | tail -n 40 run.log \| grep -m1 FAILED |
      | tail -f run.log                      |
      | timeout 600 make lint                |
      | echo 'tail --pid=1'                  |
