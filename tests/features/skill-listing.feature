# Traces to: openspec/changes/agent-runtime (DEC-7 to DEC-10; design D-1 to D-5), stage 2;
# specs/skill-listing-budget, specs/distribution, specs/catalogue-governance,
# specs/rules-first-routing (ADDED), specs/vault-planning, specs/epic-delivery (retrospective line).
# Run by hand on a model in a session with the branch's bundles; no step definitions (skillery runs
# no model in CI). The lint scenarios of these deltas are automated in tests/test_repo_lint*.py and
# tests/test_rulebook.py; this file holds only what needs a live session. Results go to
# openspec/changes/agent-runtime/evidence/acceptance.md.
@manual
Feature: Our skills stay visible in the listing, and procedures are started by a person
  The skill listing has a budget; our descriptions fit it, and a skill the model cannot start is
  asked for by its command.

  Rule: Entry skills keep their description in the listing

    # Traces to: skill-listing-budget, "Entry skills stay visible" (proof 2)
    Scenario: Entry skills stay visible
      Given a session on a model with a 1,000,000-token context
      And the branch's bundles and the other plugins of the measurement before the change are installed
      When the person runs "agent_audit.py listing" on that session
      Then every installed entry skill is shown with its description
      And the totals are recorded beside the numbers before the change

  Rule: A procedure is asked for by its command

    # Traces to: skill-listing-budget, "The weekly review reaches its rules step";
    # vault-planning, "Weekly review with pending rule candidates"
    Scenario: The weekly review reaches its rules step
      Given a vault session running the weekly review
      When the review reaches its rules step
      Then it asks the owner to type "/meaningfy-core:rule-steward"
      And the model does not try to start the steward itself

    # Traces to: vault-planning, "The owner skips the rules step"
    Scenario: The owner skips the rules step
      Given the weekly review asks for the steward's command
      When the owner answers "not this week"
      Then the review goes on and the rule candidates stay in "00 Inbox/proposed/"

    # Traces to: epic-delivery, "A change is archived"
    Scenario: A change is archived
      Given a change whose archive has finished
      When the model writes its closing message
      Then the message holds "/meaningfy-building:session-retrospective" once
      And the model does not run the retrospective itself

  Rule: A due rule review is nudged

    # Traces to: rules-first-routing, "The review is due" (proof 3)
    Scenario: The review is due
      Given the steward's last report stamp is 8 days old and the Langfuse settings are present
      When the owner's session loads the rules for "writing"
      Then the output holds one line "NUDGE rule-steward: last report 8 days ago; …"

  Rule: The disciplines need no superpowers

    # Traces to: catalogue-governance, "The agents find the discipline without superpowers"
    Scenario: The agents find the discipline without superpowers
      Given a machine without the superpowers plugin
      When an implementer starts a task
      Then "test-driven-development" loads from meaningfy-core

    # Traces to: distribution, "A new installer"
    Scenario: A new installer
      Given a person follows docs/environment/setup-claude.md to its last step
      Then no step installs superpowers
      And the three disciplines are listed under meaningfy-core
