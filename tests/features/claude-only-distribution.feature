# Parent: openspec/specs/distribution/spec.md, from the Claude-only EPIC of 2026-11-29
# (proposal P1, P3; design D-3, D-6).
# Manual acceptance checks run by the lead at the stage checks (tasks 1.7 and 2.6).
Feature: The Claude distribution survives the retirement unchanged

  @manual
  Scenario: The Claude renderings are unchanged after the tooling stage
    Given the lead recorded the P1 snapshot of ".claude-plugin" and "bundles" before the first edit
    When stage 1 is done and "make bundles" has run
    Then the P1 command's output equals the recorded snapshot line for line

  @manual
  Scenario: Only edited mod copies differ after the docs stage
    Given the P1 snapshot recorded before the first edit
    When stage 2 is done and "make bundles" has run
    Then every differing line is a copied file under "bundles/*/mods/" whose source under "mods/" changed in this branch
    And no path is added or removed, no link target changes, and no "plugin.json" or "marketplace.json" changes

  @manual
  Scenario: The retirement check's own files hold no leftover mention
    Given the retirement lint allows its own file and its test file as a whole
    When the lead lists every match of the retirement pattern in those two files
    Then each match is the lint's pattern, its message, its allow-list, or a test of it
