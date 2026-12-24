# Traces to: agents/adversarial-reader.md (Dispatch contract, Report); skills/guardrails; docs/modules/ROOT/pages/development/agent-template.adoc; D-1, D-9, D-44; spec subagent-dispatch (The adversarial reader has one brief).
# Run by hand per CLI (agent-template.md "Tests"); the validator checks the shape.
Feature: adversarial-reader reads one draft in a role and reports where it breaks
  The reader is read-only and given a brief and a draft path only. It returns an assessment, with a
  quotation per finding and no verdict, and leaves the revising to the author.

  Background:
    Given the adversarial-reader agent is installed with skills `guardrails`
    And a brief that names a draft path, a role, the criteria stated from the owning skill's Review profile and the attack list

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

  # Traces to: guardrails references/adversarial-reader.md sections 1 and 2; D-9; INV-3.
  Scenario: A profile with two roles is read by one reader per role in one batch
    Given the owning skill's Review profile names two roles
    When the author dispatches the readers
    Then each role is read by its own fresh reader, started in the same batch
    And the findings are merged by quotation
    And the draft keeps its one profile

  # Traces to: guardrails references/adversarial-reader.md section 7; phase-opponents D-4, D-5; spec subagent-dispatch (A phase read's brief carries the phases' criteria and its inputs).
  Scenario: A phase read opens only its draft and inputs
    Given a methodology skill's line places a read at the exit of a workflow phase
    And the brief names the draft, the covered phases' succeeds and fails lines as criteria, and the inputs as paths
    When the caller dispatches the adversarial-reader
    Then it opens the draft and the named inputs and no other file
    And each finding names the criterion of a covered phase and quotes the draft

  # Traces to: guardrails references/adversarial-reader.md section 7; phase-opponents D-4; spec subagent-dispatch (A brief that names no inputs).
  Scenario: A phase brief with no inputs
    Given a phase read's brief names a draft and criteria but no inputs
    When the caller dispatches the adversarial-reader
    Then it reads only the draft
    And it lists each criterion it could not check under open questions

  # Traces to: guardrails references/adversarial-reader.md section 6; D-8; INV-3 (internal).
  Scenario: No reader can start
    Given the depth limit or the tool scope refuses a new agent
    When the author hands over a piece that leaves the company
    Then the piece is marked unread, first in the hand-over or report
    And it is never called ready to send
    And the session that receives it runs the reader
