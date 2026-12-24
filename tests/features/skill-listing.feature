# Traces to: openspec/changes/archive/2026-12-13-agent-runtime (DEC-7 to DEC-10; design D-1 to D-5), stage 2;
# specs/skill-listing-budget, specs/distribution, specs/catalogue-governance,
# specs/rules-first-routing (ADDED), specs/vault-planning, specs/epic-delivery (retrospective line;
# a fault that stops delegation).
# Run by hand on a model in a session with the branch's bundles; no step definitions (skillery runs
# no model in CI). The lint scenarios of these deltas are automated in tests/test_repo_lint*.py and
# tests/test_rulebook.py; this file holds only what needs a live session. Results go to
# openspec/changes/archive/2026-12-13-agent-runtime/evidence/acceptance.md.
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

    # Traces to: rules-first-routing, "The report was started and not finished"
    Scenario: The report was started and not finished
      Given the steward ran "rules.py stats" and the session ended before its report
      When the owner's next session loads the rules
      Then the recorded date is unchanged
      And the output still holds the nudge

  Rule: The rule review can run on a schedule without applying anything

    # Traces to: rules-first-routing, "The scheduled run"
    Scenario: The scheduled run
      Given the weekly schedule starts "/meaningfy-core:rule-steward report"
      And one rule is flagged
      When the run has finished
      Then a run note in "04 Daily/rule-steward/" lists the flag and its proposal
      And no rule note has changed

  Rule: The disciplines need no superpowers

    # Traces to: catalogue-governance, "The agents find the discipline without superpowers"
    Scenario: The agents find the discipline without superpowers
      Given a machine without the superpowers plugin
      When an implementer starts a task
      Then "test-driven-development" loads from meaningfy-core

    # Traces to: catalogue-governance, "What a check covers"
    Scenario: What a check covers
      Given a reader looks in "verification-before-completion" for which check answers which question
      When the reader reads the answer
      Then it names "test-strategy"
      And it gives no rule of its own

    # Traces to: catalogue-governance, "Nothing external is installed"
    Scenario: Nothing external is installed
      Given a machine without the superpowers plugin
      When a person starts "epic-planning"
      Then the elicitation runs
      And the person is not asked to install superpowers

    # Traces to: catalogue-governance, "A brainstorming design is shaped as the EPIC"
    Scenario: A brainstorming design is shaped as the EPIC
      Given a contributor uses "superpowers:brainstorming" in a spine repository
      When the design is written
      Then it is authored as the change's "proposal.md"
      And no separate file is created under "docs/superpowers/specs/"

    # Traces to: distribution, "A new installer"
    Scenario: A new installer
      Given a person follows docs/modules/ROOT/pages/environment/setup.adoc to the last step of its install section
      Then no step installs superpowers
      And the three disciplines are listed under meaningfy-core

  Rule: The setup guide explains why a skill does not fire

    # Traces to: distribution, "Skills do not fire on a smaller model"
    Scenario: Skills do not fire on a smaller model
      Given a person works on a model with a 200,000-token context
      When the person looks in docs/modules/ROOT/pages/environment/setup.adoc for why a skill does not fire
      Then the guide names "skillListingBudgetFraction"
      And it names the command that lists the hidden descriptions

  Rule: A fault that stops delegation stops the run once

    # Traces to: epic-delivery, "The login has expired"
    Scenario: The login has expired
      Given two spawns in a row have failed because the login has expired
      When the lead handles the second failure
      Then the lead stops and names the fault and the command that renews the login
      And it spawns nothing until the person answers
      And the report is not repeated in later turns
