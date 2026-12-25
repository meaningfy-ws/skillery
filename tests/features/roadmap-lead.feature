# Traces to: openspec/changes/roadmap-lead/design.md D-4, D-5, D-6, D-8 (DEC-3, DEC-8, DEC-12, I-1 to I-4).
# Run by the owner after the release that ships the lead and the install from docs/modules/ROOT/pages/development/orca-bot.adoc
# (task 7.5); each run is recorded in evidence/acceptance-report.md (scenario, pass or fail, date, versions).
@manual
Feature: The roadmap lead runs the roadmap with no prompt typed
  Only a real run shows the whole chain: the merge event or the hourly tick, the precheck, the
  claim, the session and the owner's three Prompts. Each scenario shows one behaviour.

  Scenario: A ready plan pull request merges and stage 1 starts
    Given a listed EPIC outside the deferred group has a gated plan and the decisions-log line "closing round · answered"
    And its plan pull request was opened as a draft and the owner marked it ready
    When the hourly tick fires
    Then the lead merges the plan pull request after the local gates pass
    And the merge event then starts a session for stage 1 of that EPIC

  Scenario: A red plan pull request goes back to draft
    Given a ready plan pull request whose local gates fail
    When the lead runs on it
    Then the pull request is set back to draft with a comment naming the red gate
    And the lead does not retry it

  Scenario: A stall resumes at the tick
    Given a session died after it took the claim, over a clean worktree, before opening a pull request
    When the next hourly tick fires
    Then the precheck prints the EPIC's next stage
    And a new session takes over the dead claim and resumes that stage

  Scenario: A deferred EPIC never starts
    Given a gated EPIC listed under "deferred-epics"
    When the merge event, the tick and a manual Prompt each reach the lead
    Then the precheck prints nothing for it
    And no session starts for it

  Scenario: A stop leaves a draft pull request and an answer resumes it
    Given a stage reached a question that only the owner can decide
    When the session stops
    Then the question is under "Open" in the hand-over note and the stage pull request is a draft
    And no tick starts that EPIC while the question is open
    When the owner sends "answer <id>: <the decision>"
    Then the session takes the claim, clears "Open", marks the pull request ready and resumes the stage

  # Issue #707. Spec epic-delivery: A standing acceptance is the owner's, for one EPIC.
  Scenario Outline: A standing acceptance closes one EPIC only on a full pass
    Given the owner switched the standing acceptance on for one EPIC
    And its acceptance report has <criteria>
    When the lead runs the close of that EPIC
    Then the close pull request <outcome>

    Examples:
      | criteria                     | outcome                                       |
      | every criterion passed       | is merged with the owner's words as the verdict |
      | one criterion that failed    | stays open and the owner is told              |
      | one criterion that never ran | stays open and the owner is told              |

  Scenario: The session start shows the census line
    Given a merge event starts a lead session while two stray branches exist
    When the session's first prompt arrives
    Then the hand-over text, if any, comes first
    And the next line reads "branches: 2 findings, run make branches"

  # The two scenarios without Orca trace to: orca-optional-lead DEC-1, DEC-5, DEC-8, INV-3.
  Scenario: cron delivers a one-task EPIC with no prompt typed
    Given an account with no Orca and a scratch repository whose one-task EPIC has a plan marked ready
    And the owner printed the cron form with Claude Code's headless command and installed its cron line
    When the first full hour passes
    Then the lead merges the plan pull request
    When the next full hour passes
    Then the lead delivers stage 1 and the owner has typed no prompt

  Scenario: A blocked EPIC reaches the owner through GitHub
    Given no Orca, and an EPIC with uncommitted work in its worktree and no open pull request
    When the lead runs on it on two days in a row
    Then one open issue titled "<id> is blocked" names the worktree by its folder name
    And the second day adds nothing to it
    And the uncommitted work is untouched
