# Traces to: openspec/changes/generic-task-test-profiles/design.md D-11 (Manual acceptance), D-18, D-19; stage 4: D-72.
# Run by hand by the lead at tasks 1.7, 3.5 and 4.4; the validator checks the shape.
Feature: The adversarial reader and the review profiles are proven by hand on one offer
  The planted-flaw check shows that the reader finds what is planted and invents nothing; the
  acceptance demo shows each path to the owner.

  @manual
  Scenario: The reader finds the planted flaws and invents none
    Given the owner was told the number of runs
    And the brief names the sceptical-buyer role, the skill's Attacks bullet and D-3's example criteria, and no planted flaw
    When the reader agent is started three times on each of the two fabricated offers
    Then the counts per flaw and per file are recorded in evidence/planted-flaw.md
    And the owner judges them against the bar of D-19

  @manual
  Scenario: The acceptance demo shows each path
    Given stage 3 is merged
    When the lead shows one offer from request to hand-over, one pick-up of a sales draft, the baseline pairs and the scheduled scenario's hand-run result
    Then the owner answers O-5 for each pair and gives a verdict, recorded in evidence/acceptance.md

  @manual
  Scenario: The sharpened offer and sales profiles are tried again
    Given the stage-4 edits are on the delivery branch
    And the calibration run lists one meaningfy plugin and no MCP server
    When the with runs of B-1 and B-4 are made once each with the prompts and flags of task 3.2
    Then each run starts the adversarial reader before hand-over, or says first that the piece is unread
    And the owner answers O-5 for both pairs and gives a verdict, recorded in evidence/acceptance.md
