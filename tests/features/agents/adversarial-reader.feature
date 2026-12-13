# Traces to: agents/adversarial-reader.md (Dispatch contract, Report); skills/guardrails; docs/development/agent-template.md; D-1, D-9, D-44; spec subagent-dispatch (The adversarial reader has one brief).
# Run by hand per CLI (agent-template.md "Tests"); the validator checks the shape.
Feature: adversarial-reader reads one draft in a role and reports where it breaks
  The reader is read-only and given a brief and a draft path only. It returns an assessment, with a
  quotation per finding and no verdict, and leaves the revising to the author.

  Background:
    Given the adversarial-reader agent is installed with skills `guardrails`
    And a brief that names a draft path, a role, the confirmed criteria and the attack list

  Scenario Outline: The report quotes the draft and holds no verdict
    Given the role in the brief is <role>
    When the caller dispatches the adversarial-reader on the draft
    Then each finding names a criterion and quotes the draft
    And the report lists the criteria it has no finding on
    And a point that matches no criterion is returned under open questions as a proposed criterion
    And the report holds no verdict, no score and no rewritten passage

    Examples:
      | role               |
      | sceptical buyer    |
      | opposing counsel   |
      | stranger scrolling |
      | busy recipient     |

  Scenario: The reader has no tool to write, to run commands or to start an agent
    When the caller dispatches the adversarial-reader on the draft
    Then it has Read, Grep and Glob only
    And it has no `Bash`, no `Skill` tool and no tool of any MCP server
