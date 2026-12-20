# Traces to: openspec/changes/living-specification/proposal.md Demo, DEC-4, DEC-6, DEC-9; tasks.md Verification.
# Draft for task 1.4, which copies it to tests/manual/. The lead runs it at the first real shaping
# session after stage 2 merges; nothing binds the steps. Each run (scenario, pass or fail, date,
# change id) is recorded in the change's evidence/acceptance.md.
@manual
Feature: A planner tests a new requirement for fit and records a read-back unprompted
  The skill is proven in a real shaping session, with no paid scenario run.

  Scenario: Seed intake writes a fit line unprompted
    Given a real change is shaped after stage 2 merges
    And nobody asks the planner for the fit test
    When the planner finishes seed intake
    Then the change's inputs/qa.md holds a "fit:" line naming a question, a shape and what was consulted

  Scenario: A derived artefact gets a read-back line unprompted
    Given the same change derives an artefact from the owner's story
    And nobody asks the planner for a read-back
    When the owner has read the artefact
    Then the change's inputs/qa.md holds a "read-back:" line naming the artefact, the reader and the date
    And no PLAN cites the artefact before that line exists
