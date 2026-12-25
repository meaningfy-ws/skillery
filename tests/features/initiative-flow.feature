# Traces to: openspec/changes/archive/2026-12-15-initiative-flow/design.md D-6 (DEC-1 to DEC-13).
# Run by hand at the EPIC's acceptance; the text invariants are in tests/test_initiative_flow_text.py.
Feature: An initiative is shaped on one branch and each EPIC is delivered on its own
  The branch names are owned by meaningfy-git-workflow; the notes a session needs are files on the branch.

  @manual @DEC-1 @spec-epic-shape-one-branch
  Scenario: Several EPICs are shaped on one branch
    Given an initiative of three EPICs
    When the planners shape and plan them
    Then every EPIC is on the initiative's branch, spine files only, in one pull request
    And each EPIC was shaped in its own fresh session or planner subagent

  @manual @DEC-7 @spec-epic-shape-dispatch
  Scenario: A LARGE planner subagent hands the attack to the main session
    Given a planner runs as a subagent on a LARGE PLAN
    When it has derived the PLAN
    Then it reports that the attack and gate run 1 are pending
    And the main session starts the plan-attacker and the gate-runner

  @manual @DEC-8 @spec-epic-shape-cross-check
  Scenario: The PLANs are checked together before the pull request merges
    Given every PLAN on the initiative's branch is gated
    When the lead checks the PLANs together
    Then each clash of a shared file, a shared definition or a summed prose budget is fixed in the PLANs
    And one line "cross-check <date>: <n> clashes; fixed in <ids>" is logged

  @manual @DEC-2 @spec-epic-delivery-own-branch
  Scenario: Two EPICs run in parallel
    Given two EPICs that start after none are ready
    When their leads start
    Then each works on its own branch in its own worktree
    And the second to land rebases

  @manual @DEC-3 @spec-epic-delivery-merge-command
  Scenario: A stage merge keeps the branch
    Given stage 1 of a three-stage EPIC is ready to merge
    When the merge command runs
    Then the EPIC's branch still exists
    And the stage 2 session continues on it after a fast-forward to develop

  @manual @DEC-5 @spec-epic-delivery-notes-in-files @INV-3
  Scenario Outline: A fresh session resumes from files
    Given the EPIC's write path is "<path>"
    When a session is given only the hand-over Prompt and the branch
    Then it reaches the next brief without reading a pull request body or a commit message

    Examples:
      | path                                         |
      | create: the first stage's note               |
      | update: the note re-committed after a fix    |
      | replace: a logged re-shape                   |
      | bulk: two EPICs in parallel                  |
      | internal: an idle reset                      |

  @manual @DEC-11 @spec-epic-delivery-reread
  Scenario: The PLAN is re-read at stage 1
    Given a PLAN gated before the EPIC it starts after was archived
    When stage 1 Prepare reads the archived design and the Delivery decisions of its decisions log
    Then a change inside the PLAN is recorded as a D-n
    And a change that breaks the bet stops the stage with a logged re-shape

  @manual @DEC-1 @DEC-8 @spec-epic-shape-one-branch @INV-4
  Scenario Outline: The initiative branch merges
    Given the initiative's branch and the write path "<path>"
    When its pull request is about to merge
    Then it merges only when every PLAN on it is gated and the cross-check is logged
    And an EPIC on it without a PLAN starts after one not yet archived

    Examples:
      | path                                  |
      | create: an EPIC added late, ungated   |
      | update: a PLAN revised after its gate |
      | replace: a re-shape                   |
      | delete: an EPIC dropped               |
      | bulk: many planners at once           |

  @manual @DEC-15 @DEC-16 @INV-5
  Scenario: A PR without its change folder's name fails pr-trace
    Given a pull request that adds openspec/changes/foo/proposal.md
    And its body does not name openspec/changes/foo
    When pr-trace runs on the opened or edited event
    Then the check fails and names openspec/changes/foo
    And naming the folder in the body re-runs the check green

  @manual @DEC-16 @INV-5
  Scenario: A back-merge passes pr-trace
    Given a pull request that touches no openspec/changes folder
    When pr-trace runs
    Then the check passes
