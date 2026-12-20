# Traces to: openspec/changes/shape-kinds/specs/epic-shape/spec.md (requirements "A shape names one
# kind" and "The shape states its success measure and its demo"); design.md D-1. The lint scenarios
# of the same requirement are proven by tests/test_shape_kind.py (task 2.3); these are the planner's
# readiness check, run by hand at the acceptance demo.
@manual
Feature: The EPIC readiness check refuses a shape that does not say its kind or how success is seen
  A shape with no kind cannot say what done means, so the agent defines done itself.

  Scenario: A shape with no kind is refused
    Given a proposal.md with no "## Kind" section
    When the planner runs the EPIC readiness check of epic-planning step 5
    Then the check fails
    And the planner asks the developer for the kind, naming the kinds table

  Scenario: A success measure without a baseline is refused
    Given a proposal.md whose "## Success measure" names its inputs but no baseline
    When the planner runs the EPIC readiness check of epic-planning step 5
    Then the check fails
    And the planner asks the developer for the baseline
