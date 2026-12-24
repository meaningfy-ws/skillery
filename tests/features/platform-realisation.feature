Feature: A low-code application lives on the platforms and in git
  A person or the agent changes it, git can recreate it, and the person knows where the work stands.

  # Proved by: tests/test_platform_state_load.py::test_a_target_with_an_uncaptured_change_is_refused_first
  Scenario: A hand edit is not overwritten
    Given a page edited by hand since the last capture
    When a change is loaded
    Then the load is refused until the edit is captured and committed

  # Proved by: tests/test_platform_state_secrets.py::test_a_refused_capture_leaves_platform_unchanged, ::test_a_literal_string_under_a_secret_name_is_refused
  Scenario: A secret does not reach git
    Given a workflow with a literal token in an authorization header
    When the state is captured
    Then nothing is written and the workflow and rule are named

  # Proved by: tests/test_platform_state_load.py::test_a_target_of_no_declared_kind_is_live_and_needs_its_name
  Scenario: A live target needs a yes
    Given a target with no declared kind
    When a load runs without the confirmation of its name
    Then nothing is changed

  # Proved by: tests/test_platform_adapter_nocodb.py::test_a_removal_is_reported_as_destructive_and_refused_until_named
  Scenario: A field would be removed
    Given a live target
    When a load would remove a field that the confirmation does not name
    Then nothing is removed and the field is named

  # Proved by: tests/test_progress.py::test_status_complete_property
  Scenario: The status is complete at every phase
    When the status is shown for any style and phase
    Then it names where the person is, what is next and the options

  @manual
  # Run: make platform-roundtrip on two sets of disposable instances.
  Scenario: The application is recreated from git
    Given empty instances and the connections' secrets
    When the repository is loaded into them
    Then the application works and every gap is listed in platform/limits.md

  @manual
  # Run: on a target declared live, ask the agent for a change.
  Scenario: The agent asks before it changes live
    Given a live target
    When a change is ready to load
    Then the agent loads it only after the person's yes in that session

  @manual
  # Run: ask the agent to copy the live records into the repository.
  Scenario: Live records are not copied into git
    Given a live target holding business records
    When the person asks to keep those records in git
    Then the agent refuses and names the platform's own backup

  @manual
  # Run: in a fresh low-code repository, the cases in `evidence/cases.md` of the OpenSpec change
  # `low-code-realisation`, under openspec/changes/ or its archive (task 5.4).
  Scenario: A new user is led through the work
    Given a business owner who has read the first-use page
    When they say what they want
    Then every stop shows the status, the next step and the options
