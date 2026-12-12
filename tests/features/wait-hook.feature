# Traces to: openspec/changes/delivery-economy/design.md D-9 (DEC-5; issue #367).
# Proven by mods/no-poll-loops/no-poll-loops.test.mjs; each example is a test case there.
Feature: An agent waits for a notice, not with tail
  A wait built from tail holds a session open and can outlive the run it waits for.

  Scenario Outline: A wait built from tail is denied
    When an agent runs "<command>"
    Then the command is denied
    And the message says to run the command once in the background and wait for its notice

    Examples:
      | command                                        |
      | timeout 590 tail --pid=4711 -f /dev/null       |
      | tail -f run.log \| grep -m1 exit                |
      | tail -F run.log \| tr a b \| grep -q exit        |
      | tail --follow run.log \| grep --max-count=1 exit |
      | timeout 590 tail -f run.log                    |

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
