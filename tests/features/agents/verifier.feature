# Traces to: agents/verifier.md (Dispatch contract, Report); skills/stage-check; docs/modules/ROOT/pages/development/agent-template.adoc; D-2, D-3, D-7, D-14, D-41; spec subagent-dispatch (A subagent starts fresh from a brief).
# Run by hand per CLI (agent-template.md "Tests"); the validator checks the shape.
Feature: verifier checks one finished stage against its briefs and reports a verdict
  The verifier is the stage's four-eyes pass: read-only, it did not build, test or review the stage,
  and it ends its report with the result line (role token `checker`, D-7) for the lead to carry into the PR body.

  Background:
    Given the verifier agent is installed with skills `stage-check`
    And a stage whose briefs, accepted findings, spec scenarios and diff range are named in the brief

  Scenario Outline: The verdict follows the items, with evidence
    Given <unmet> brief items are not met by the diff
    When the caller dispatches the verifier on the stage
    Then each item carries a yes or a no with its evidence, a path and line or a command and its exit code
    And the verdict is <verdict>
    And the report names each unmet item with the evidence that it is unmet
    And no file in the change is modified and the verifier fixes nothing
    And the report ends with `result: stage=<s> role=checker verdict=<verdict> findings=<unmet> accepted=-`

    Examples:
      | unmet | verdict |
      | 0     | pass    |
      | 1     | fail    |

  Scenario Outline: The security-surface line is tested against the diff
    Given the security-surface line of the PR body is <line> and the diff <diff>
    And the PR body's `Results` <tester> a tester result line
    When the caller dispatches the verifier on the stage
    Then the security-surface item is <outcome>
    And when it is unmet the report gives the evidence and the tester runs before the merge

    Examples:
      | line    | diff                    | tester   | outcome |
      | "yes"   | changes an access check | holds    | met     |
      | "no"    | parses uploaded files   | holds no | unmet   |
      | "yes"   | changes an access check | holds no | unmet   |
      | missing | changes an access check | holds no | unmet   |

  Scenario: A late Critical with no line is an unmet item
    Given the lead accepted a Critical from the tester before the check
    And the PR body's `Results` holds no `role=late` line for it
    When the caller dispatches the verifier on the stage
    Then the late-line item is unmet and the report names the Critical
    And the lead adds the line before the merge

  Scenario: The verifier has no tool to edit, to load a skill or to start another agent
    When the caller dispatches the verifier on the stage
    Then it has Read, Grep, Glob and Bash only
    And it has no `Skill` tool and no tool of any MCP server

  # Traces to: evidence-scope D-3, D-35 (an item's evidence stands only while the files it covers are unchanged).
  Scenario: Evidence older than a change to its file is a no
    Given a gate item's evidence names a commit
    And a file that item covers changed after that commit
    When the caller dispatches the verifier on the stage
    Then the item is unmet
    And the report names the file and the commit
