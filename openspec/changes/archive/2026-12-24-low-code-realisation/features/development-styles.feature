Feature: The low-code path has an owner at every phase
  A low-code repository is led from discovery into the platform without a gap.

  # Proved by: tests/test_development_style.py
  Scenario: No phase of the low-code path is planned
    When the phases of low-code are read
    Then every one names a skill

  # Proved by: tests/test_progress.py
  Scenario: Platform setup follows the model
    Given a low-code repository whose model and examples are finished
    When the status is shown
    Then the next step is platform setup

  @manual
  # Run: in a fresh low-code repository finish the model, then ask for the screens.
  Scenario: No separate prototype is built
    Given a low-code repository whose model and examples are finished
    When the person asks to see the screens
    Then they are built on the platform and no prototype folder is created

  @manual
  # Run: in a repository of any style ask the agent to do a phase marked planned.
  Scenario: A planned phase stops the work
    Given a repository whose style lists a planned phase
    When the work reaches that phase
    Then the agent says no skill owns it and improvises no method
