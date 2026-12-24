# Traces to: openspec/changes/hook-driven-sessions/design.md D-2, D-3, D-5, D-11 (DEC-1, DEC-2, DEC-3,
# DEC-6). Run by the owner after the release that ships the stage hooks and the settings install from
# docs/modules/ROOT/pages/development/orca-bot.adoc; each run is recorded in evidence/acceptance.md (scenario, pass or fail,
# date, environment).
@manual
Feature: A merged stage starts the next stage with no prompt typed
  Only a real Orca run shows the whole chain: the merge event, the bot's fresh chat, the hand-over
  told at its first prompt, the stage guard and the gate at the end.

  Scenario: The next stage starts from the hand-over alone
    Given the bot's hooks are installed from the binding page
    And an EPIC has a gated plan and a merged stage pull request whose last commit is a valid hand-over
    When the stage pull request merges
    Then a fresh bot chat starts without a prompt typed by the owner
    And its first reply names the next stage from the hand-over
    And it checks that the next stage has no open or merged pull request before it starts workers

  Scenario: A stage cannot end without its hand-over
    Given a coordinator ran the merge check on its stage pull request without committing the hand-over
    When it tries to end its turn
    Then it is held once with the missing note named
    And it commits the hand-over or says in one line that it is missing

  Scenario: The hooks follow a plugin update
    Given the bot's hooks are installed and a newer plugin version is installed
    When the next stage pull request merges
    Then the hand-over is told from the newer version's scripts without editing the bot's settings
