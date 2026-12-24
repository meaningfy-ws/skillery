# Traces to: openspec/changes/roadmap-lead/design.md D-4, D-5, D-6, D-8 (DEC-3, DEC-8, DEC-12, I-1 to I-4).
# Run by the owner after the release that ships the lead and the install from docs/modules/ROOT/pages/development/orca-bot.adoc
# (task 7.5); each run is recorded in evidence/acceptance-report.md (scenario, pass or fail, date, versions).
@manual
Feature: The roadmap lead runs the roadmap with no prompt typed
  Only a real Orca run shows the whole chain: the merge event or the hourly tick, the precheck, the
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

  Scenario: The session start shows the census line
    Given a merge event starts a lead session while two stray branches exist
    When the session's first prompt arrives
    Then the hand-over text, if any, comes first
    And the next line reads "branches: 2 findings, run make branches"
