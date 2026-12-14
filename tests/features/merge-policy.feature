# Traces to: openspec/changes/delivery-economy/design.md D-1, D-2, D-3 (DEC-9; issues #451, #407).
# Also traces to: openspec/changes/stage-sessions/design.md DEC-4, D-2, D-5 (specs/merge-policy).
# Proven by tests/test_merge_ready.py, which runs the commands of stage-loop.md with a stub gh.
Feature: A merge is earned the way the repository says
  The default is the pasted local-gates result; a repository that wants CI says "merge-on: ci".

  Scenario Outline: Under merge-on ci the merge waits for every run on the head commit
    Given a repository that says "merge-on: ci"
    And the pull request's secret scan passed
    And the workflow runs on the head commit are "<runs>"
    When the lead runs the merge command
    Then the pull request is "<result>"

    Examples:
      | runs                        | result     |
      | all successful              | merged     |
      | queued, then successful     | merged     |
      | queued, then failed         | not merged |
      | one successful, one skipped | merged     |
      | cancelled                   | not merged |
      | none registered             | not merged |

  Scenario: A push during the wait stops the merge
    Given the lead waits for the runs of the head commit
    When another commit is pushed to the branch
    Then the pull request is not merged

  Scenario: Local gates earn the merge when CI cannot run
    Given a repository that says "merge-on: local-gates"
    And the pasted full-gates result is green and names its commit
    And only the hand-over note changed after that commit
    And the CI jobs failed before their first step because of billing
    When the lead merges
    Then the pull request is merged
    And the report says that CI did not run

  Scenario: Code that changed after the local gates is not merged
    Given a repository that says "merge-on: local-gates"
    And a source file changed after the commit the pasted result names
    When the lead runs the merge command
    Then the pull request is not merged

  # stage-sessions DEC-4, D-2. Spec merge-policy: Under local-gates the pasted gate result earns the merge (A check ran and failed).
  Scenario: A check that ran and failed does not stop the merge under local gates
    Given a repository that says "merge-on: local-gates"
    And the gates are green on the head
    And a secret scanner's CI check is red
    When the lead runs the merge command
    Then the command prints "ci: red (advisory)"
    And the pull request is merged
    And the pull request body reports the red check and the lead opens a follow-up

  Scenario Outline: A pending or missing CI run does not stop the merge under local gates
    Given a repository that says "merge-on: local-gates"
    And the head commit has <ci state>
    When the lead runs the merge command
    Then the command prints "<line>"
    And the pull request is merged

    Examples:
      | ci state        | line                    |
      | a pending run   | ci: pending (advisory)  |
      | no run          | ci: none (advisory)     |

  Scenario: A missing required review stops the merge under local gates
    Given a repository that says "merge-on: local-gates"
    And the gates are green
    And a required review has not been given
    When the lead runs the merge command
    Then the pull request is not merged
    And the lead asks the developer for the review

  Scenario: Only the hand-over note moved after the gates
    Given a repository that says "merge-on: local-gates"
    And only "handover.md" differs between the commit the result names and the head
    When the lead runs the merge command
    Then the command prints the "ci:" line
    And the pull request is merged

  Scenario Outline: A bad verdict or change id is a named refusal
    Given a repository that says "merge-on: local-gates"
    And the merge command receives <input>
    When the lead runs the merge command
    Then the command refuses with a named refusal, not a usage error
    And the pull request is not merged

    Examples:
      | input                                                         |
      | no gate sha                                                   |
      | a gate sha that is not 7 to 40 hexadecimal characters         |
      | the verdict "@a1b2c3d+dirty"                                  |
      | a gate commit absent from the local history after a rebase    |
      | the change id "../x"                                          |
      | a change id with an upper-case letter                         |

  # stage-sessions DEC-4, D-2. Spec merge-policy: A repository states how a merge is earned.
  Scenario: A repository that says nothing merges on local gates
    Given neither "AGENTS.md" nor the rules name "merge-on" or "ci-lanes"
    Then the lead works with "local-gates" and "partial"
    And a repository that wants the merge to wait for CI says "merge-on: ci"

  Scenario: An unknown value falls back to the default
    Given "AGENTS.md" says "merge-on: none"
    Then the lead uses "local-gates"
    And tells the developer the value is not one of the two

  Scenario: Two places disagree
    Given "AGENTS.md" says "merge-on: ci" and a rule says "merge-on: local-gates"
    Then the lead uses "ci"
    And reports the disagreement with both places named

  Scenario: ci-lanes has no effect under local gates
    Given a repository that says "merge-on: local-gates" and "ci-lanes: all"
    Then "ci-lanes" has no effect
    And the lead reports that

  # stage-sessions DEC-4, D-2. Spec merge-policy: Under ci-lanes all the full run after the fix pass is CI.
  Scenario: A local-gates fix pass that changed code runs the full gates again
    Given a repository on "local-gates"
    And a fix pass ended having changed a source file
    Then the full gates run once more
    And the new verdict names the new head

  Scenario: A local-gates fix pass that changed no code does not
    Given a repository on "local-gates"
    And a fix pass ended having changed only the hand-over note
    Then the full gates do not run again

  # stage-sessions DEC-12, D-5. Spec merge-policy: A nightly clean run reports environment drift.
  Scenario: The first red night opens one issue
    Given the nightly "validate" or "validate-spine" job is red
    And no open issue titled "nightly validate red" with the label "nightly" exists
    Then the workflow creates that issue with the label and the failing verdict line

  Scenario: A red night again comments on the open issue
    Given the nightly run is red
    And an issue titled "nightly validate red" is already open
    Then the workflow adds a comment to it
    And it opens no second issue

  Scenario: A green night leaves no trace
    Given the nightly run is green
    Then no issue is created and no comment is added

  Scenario: A red push build opens no issue
    Given a push or pull request run of "validate" is red, not a scheduled one
    Then the issue job does not run
