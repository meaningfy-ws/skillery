# Traces to: orca-optional-lead DEC-1, DEC-5, DEC-8, INV-3. Moved to tests/features/roadmap-lead.feature by task 2.3.
@manual
Feature: The roadmap lead runs without Orca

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
