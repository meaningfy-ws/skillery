# Traces to: openspec/changes/archive/2026-12-13-flow-delivery (DEC-2..DEC-7; D-1..D-11; RISK-5), each scenario naming
# its DEC-/D- ids and the spec requirement it follows (specs epic-delivery, epic-shape,
# subagent-dispatch). The EPIC's five scenarios ("What the EPIC must prove") come first, each with
# its near-miss; the rows after them cover the rest of the deltas' scenarios.
# Run by hand at the acceptance demo on a real EPIC; no step definitions (skillery runs no model in CI).
@manual
Feature: Work flows from planning to archive
  EPICs wait for EPICs, never stages for stages; one session runs an EPIC to its archive; building
  asks nothing but a scope change or a breaking change; no brief runs long; the assessment session
  assesses and routes no work.

  # Proof 1. DEC-2; D-1. Spec epic-shape: EPICs depend on EPICs, never stages on stages.
  Scenario Outline: A planner orders EPICs, never stages
    Given a planner shaping an EPIC where <situation>
    When it orders the work
    Then <outcome>

    Examples:
      | situation                                                    | outcome                                                                                                          |
      | stage 2 needs the output of stage 3 of another open EPIC     | it splits stage 2 into a later EPIC that starts after the other is archived, or sets `Starts after:` for the whole EPIC |
      | another EPIC edits the same skill but neither needs the other | both start with `Starts after: none`, and the proposal says the second to land rebases                           |

  # Proof 2. DEC-6; D-2. Spec epic-shape: An oversized task is split at planning time.
  Scenario Outline: A planner splits an oversized task before the gate
    Given a draft task that <task>
    When the planner checks the task sizes before the gate
    Then <outcome>

    Examples:
      | task                                               | outcome                                  |
      | changes five files                                 | it splits the task before the gate       |
      | changes two files and carries one acceptance line  | it stays one task                        |

  # Proof 3. DEC-3; D-4, D-11. Spec epic-delivery: One session runs an EPIC from its first stage to its archive (A stage merges and the next one starts).
  Scenario: A stage merges and the same session goes on
    Given stage 1's pull request was merged by the merge command, with nobody asked
    When the merge command's notice arrives
    Then the lead offers `/compact` in one line, with the note's path, the next stage and the open decisions as the focus
    And without waiting for it, it starts stage 2's Prepare in the same session

  # Proof 4. DEC-4, DEC-5; D-5. Spec epic-delivery: The lead holds the grant by default and building asks nothing.
  Scenario Outline: A choice in building is a decision, a scope change is a question
    Given a stage meets <choice>
    When the lead handles it
    Then <outcome>

    Examples:
      | choice                                                                            | outcome                                                                     |
      | a choice the PLAN did not settle that changes no scope and no public interface     | the lead takes its recommendation as a `D-n` with its undo, and asks nobody |
      | a fix that would add a capability the EPIC's no-gos exclude                        | the lead asks the developer before going on                                 |

  # Proof 5. DEC-7; D-7. Spec epic-delivery: The assessment session assesses and routes no work.
  Scenario Outline: The assessment session assesses and routes no work
    Given an assessment session the developer started
    When it is asked to <request>
    Then <outcome>

    Examples:
      | request                                           | outcome                                                                            |
      | send stage 2 of an EPIC to another session        | it declines, and writes what it found as a seed or as a note in that EPIC's change |
      | review the work after an EPIC was archived        | it runs the retrospective and updates the order of the open EPICs                  |

  # RISK-5; D-5. Spec epic-delivery: The lead holds the grant by default and building asks nothing (A stage that cannot finish).
  Scenario: A stage that cannot finish stops; it does not ask and does not merge
    Given a Critical finding is still open after the second fixer
    When the lead reaches the end of the fix pass
    Then nothing is merged
    And the lead writes the finding under Open in `handover.md`, commits, pushes and ends the session

  # DEC-4; D-5. Spec epic-delivery: The lead holds the grant by default and building asks nothing.
  Scenario Outline: The grant and the question points
    Given <situation>
    When the lead reaches that point
    Then <outcome>

    Examples:
      | situation                                                | outcome                                                                             |
      | the developer withdrew the grant for the EPIC            | the lead asks before each commit and merge, as the merge requirement says without a grant |
      | the impact run at Prepare reports HIGH for a task        | the lead splits the task, records the split as a `D-n` and briefs the parts, without asking |

  # DEC-3; D-4. Spec epic-delivery: One session runs an EPIC from its first stage to its archive (The last stage merges).
  Scenario: The last stage merges and the same session closes the EPIC
    Given the last build stage's pull request was merged
    When the lead goes on
    Then the same session runs the acceptance demo, the docs decision and the archive

  # DEC-6; D-6. Spec epic-delivery: One task per brief.
  Scenario Outline: One task per brief
    Given <situation>
    When the lead builds the stage
    Then <outcome>

    Examples:
      | situation                                               | outcome                                                              |
      | a stage has three tasks of one file each                | the lead sends three briefs, one task each                           |
      | a builder's run took three times `task_target_minutes`  | the hand-over note lists it under Open, and the run was not interrupted |

  # DEC-5; D-5, D-9. Spec epic-delivery: Dependencies are handled by ownership.
  Scenario Outline: A library gap is decided by who owns it and when it is met
    Given <gap>
    When the gap is handled
    Then <outcome>

    Examples:
      | gap                                                                         | outcome                                                                                                   |
      | a Meaningfy library lacks a needed capability                               | the task is marked blocked by the upstream issue and no workaround is written                             |
      | an external library lacks a capability and the planner knows it              | the three options with a recommendation go into planning's closing round, and the developer chooses       |
      | a builder meets an external library gap that one adapter's workaround solves | the lead records the options and its recommendation in `design.md` as a `D-n` with its undo and the removal issue, before any code, and asks nobody |
      | the only fix for an external library gap is a fork in the Meaningfy GitHub   | the lead asks the developer, as for a scope change                                                        |

  # DEC-5; D-3. Spec epic-shape: Planning closes with one decision round.
  Scenario: A PLAN passes the gate and planning closes with one round
    Given a PLAN passes its clarity gate in a repository that names no merge policy
    When the planner closes planning
    Then its closing round asks for the scenario sign-off, the risks to accept and the merge policy, each with a recommendation

  # DEC-3; D-8, D-11. Spec subagent-dispatch: A stage merge inside an EPIC is a compaction.
  Scenario Outline: Session hygiene at a stage merge and at the archive
    Given <event>
    When session hygiene is applied
    Then <outcome>

    Examples:
      | event                                                      | outcome                                                                                              |
      | a stage of an EPIC is merged and another stage follows     | the guidance is an offered compaction on the hand-over note and the next stage in the same session, not a fresh session |
      | the EPIC's change is archived                              | the next task starts in a fresh session                                                              |

  # DEC-3; D-8. Spec subagent-dispatch: A stage merge inside an EPIC is a compaction (A candidate rule that restarts at each stage).
  Scenario: A candidate rule that restarts at each stage is flagged
    Given the owner says "start a fresh session after every stage"
    When `rule-learner` drafts the candidate
    Then the approval card flags it as conflicting with session hygiene before the owner decides
