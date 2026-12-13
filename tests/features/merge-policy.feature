# Traces to: openspec/changes/delivery-economy/design.md D-1, D-2, D-3 (DEC-9; issues #451, #407).
# Proven by tests/test_merge_ready.py, which runs the commands of stage-loop.md with a stub gh.
Feature: A merge is earned the way the repository says
  The default is CI on the head commit. A repository whose CI cannot run says so in its own rules.

  Scenario Outline: The default merges only when every run on the head commit succeeded
    Given a repository that names no merge policy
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

  Scenario: A check that ran and failed stops the merge under local gates
    Given a repository that says "merge-on: local-gates"
    And the secret scan ran and is red
    When the lead runs the merge command
    Then the pull request is not merged

  Scenario: A missing required review stops the merge under local gates
    Given a repository that says "merge-on: local-gates"
    And a required review has not been given
    When the lead runs the merge command
    Then the pull request is not merged
