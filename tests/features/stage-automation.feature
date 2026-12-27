# Traces to: openspec/changes/hook-driven-sessions/design.md D-1, D-2, D-3, D-12 (DEC-2, DEC-3, DEC-9).
# Proven by tests/test_handover.py, tests/test_check_handover_pr.py, tests/test_stage_feed.py and
# tests/test_stop_gate.py; each test names its scenario in its docstring.
Feature: A stage coordinator starts from the hand-over and cannot end without one
  The bot that runs the stages is told the stage's hand-over when a stage pull request merges, and
  the session that merges a stage is held once when the hand-over it leaves is missing or invalid.

  Scenario Outline: The hand-over check names what is wrong
    Given a hand-over note whose <part> is <state>
    When the hand-over is checked
    Then the check <verdict>

    Examples:
      | part                       | state                                  | verdict                               |
      | five headings              | in the template's order                | passes                                |
      | five headings              | missing the Open heading               | fails naming the headings             |
      | Held until section         | naming a change to be archived         | passes                                |
      | Held until section         | naming no change to be archived        | fails naming that line                |
      | Next section               | naming an existing task                | passes                                |
      | Next section               | naming a task the plan does not hold   | fails naming the Next section         |
      | Next section               | starting with Accept after the last stage | passes                             |
      | Prompt section             | not naming the change folder           | fails naming the Prompt section       |
      | decisions cited            | naming a decision the design has as a heading | passes                         |
      | decisions cited            | naming a decision absent from the design | fails naming that decision          |
      | note                       | absent                                 | fails naming the missing note         |

  Scenario Outline: Only a stage pull request is checked
    Given a merged pull request that <changes>
    When its hand-over is looked up
    Then it <counts>

    Examples:
      | changes                                               | counts                    |
      | ticks the plan's tasks of an open change              | counts as a stage         |
      | adds the plan of a change                             | does not count as a stage |
      | adds only a proposal                                  | does not count as a stage |
      | moves a change to the archive                         | does not count as a stage |
      | touches two open changes                              | cannot be read            |

  Scenario Outline: The note of an archived change is checked
    Given a pull request that archives a change whose note <state>
    When its hand-over is looked up
    Then it <verdict>

    Examples:
      | state                                      | verdict                    |
      | is valid                                   | passes                     |
      | has a Prompt that reads "none"             | passes                     |
      | names a decision absent from the design    | fails naming that decision |
      | is absent                                  | does not count as a stage  |
      | was corrected after the merge              | passes                     |
      | is new in the pull request with its change | passes                     |

  Scenario Outline: The coordinator is told the hand-over at its first prompt
    Given the bot receives a first prompt <prompt>
    When the prompt is submitted
    Then the session is told <told>

    Examples:
      | prompt                                                        | told                                                 |
      | about a merged stage pull request with a valid hand-over      | the hand-over's Prompt, Next and Open                |
      | about a merged stage pull request with an invalid hand-over   | the three sections and that no stage may start       |
      | about a merged stage pull request with no hand-over           | that the hand-over is missing and no stage may start |
      | about a merged plan pull request                              | nothing                                              |
      | about a failed check                                          | nothing                                              |
      | about a pull request of another repository                    | nothing                                              |
      | while the code host cannot be reached                         | nothing                                              |

  Scenario: A worker's report later in the chat adds nothing
    Given a coordinator was told the hand-over at its first prompt
    When a worker's report arrives as a later prompt
    Then the session is told nothing more

  Scenario Outline: The session that merges a stage is held once
    Given a session that ran the merge check on a stage pull request
    And the pull request's last commit <last commit>
    When the session tries to end
    Then the session <outcome>

    Examples:
      | last commit                                  | outcome                                       |
      | is a valid hand-over and nothing else        | ends                                          |
      | is a valid hand-over and the roadmap pages   | ends                                          |
      | is a code change after the hand-over         | is held once with the files named             |
      | holds no hand-over                           | is held once with the missing note named      |
      | is a hand-over that fails its check          | is held once with each problem named          |
      | is an invalid hand-over since corrected on the base branch | ends                            |

  Scenario: A session that never merged a stage ends freely
    Given a session that waits for its workers and ran no merge check
    When the session tries to end
    Then the session ends

  Scenario: A plan merged through the merge check ends freely
    Given a session that ran the merge check on a pull request adding a plan
    When the session tries to end
    Then the session ends

  Scenario Outline: The gate never holds a session twice
    Given the gate already held this session once
    And the hand-over is still invalid
    When the session tries to end <when>
    Then the session ends
    And the person is shown the hand-over's remaining problems

    Examples:
      | when                     |
      | in the same turn         |
      | in a later turn          |

  Scenario Outline: The gate decides nothing it cannot name
    Given a session that tries to end while <condition>
    When the gate runs
    Then the session ends
    And no stage is named

    Examples:
      | condition                                      |
      | the conversation record cannot be read         |
      | the merge check names no pull request number   |
      | the code host cannot be reached                |

  Scenario: No hook starts or changes a session
    Given any prompt or end of a bot session
    When the feed or the gate runs
    Then only reads of the code host are made
    And no session is started, resumed or stopped
