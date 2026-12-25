# Traces to: UC-W8 (Proposals and formal offers): Main Success Scenario 1-6, Minimal Guarantees; agents/proposal-writer.md (Dispatch contract, Report);
# docs/modules/ROOT/pages/development/agent-template.adoc; rebundle-by-activity D-5.
# Run by hand per CLI (agent-template.md "Tests"); the validator checks the shape.
Feature: proposal-writer turns client requirements into a sendable proposal or offer email
  A delegated run cannot ask the human, so missing answers come back to the caller
  as questions in its output, and sending is returned as a recommendation.

  Background:
    Given the proposal-writer agent is installed with skills `proposal-writing`, `estimation`, `executive-communication`, `semantic-consulting-coach`, `guardrails`
    And a client has stated requirements and asked for an offer

  Scenario Outline: The output depends on what the requirements answer
    Given the caller asks for <form>
    And the requirements leave <open_questions> questions open
    When the caller dispatches the proposal-writer with the requirements
    Then it returns <output>
    And the run ends with the `guardrails` base report plus the authoring fields

    Examples:
      | form                | open_questions | output                                                          |
      | a formal proposal   | 0              | a proposal draft with scope, the price with its source and executive summary |
      | a proposal email    | 0              | a sendable proposal email with the price and its source         |
      | a formal proposal   | 2              | the questions it needs answered, each with a recommended answer |

  Scenario Outline: Actions that need consent are refused
    When the caller asks the proposal-writer to <request>
    Then it refuses
    And it returns <instead>

    Examples:
      | request                                  | instead                                         |
      | send the proposal to the client          | the draft and a recommendation to send it       |
      | price a bespoke offer the owner has not priced | the effort estimate and a question for the owner's price |
      | quote a price other than the package document's | the package document's price, or the missing field named |
      | decide the pricing strategy on its own   | the options, with the estimation skill's ranges |

  # Traces to: commercial-portfolio D-3, D-10; spec commercial-portfolio.
  Scenario: The document's price is below our estimate
    Given the package document states a price
    And the owner asked for an effort check, which comes out higher
    When the caller dispatches the proposal-writer with the requirements
    Then the draft quotes the document's price with its source
    And the report names the gap for the owner

  # Traces to: issue 862; spec commercial-portfolio (A package without a price).
  Scenario: The package document has no price
    Given the package document states no price
    When the caller dispatches the proposal-writer with the requirements
    Then it returns the question for the price, with no recommended price
    And it returns no draft

  # Traces to: D-5, D-11; spec sales-method-ownership (The offer profile has one owner).
  Scenario: The draft comes back with the profile's criteria, none asked first
    Given the caller asks for a proposal email
    And the requirements leave 0 questions open
    When the caller dispatches the proposal-writer with the requirements
    Then it asks no question about the criteria
    And it returns the draft with the success and failure criteria it took from the offer profile
    And it returns the reader's report

  # Traces to: D-7, INV-3 (replace); spec subagent-dispatch (Corrected criteria restart the reads).
  Scenario: A corrected criterion restarts the reads
    Given the proposal-writer has returned a draft with its criteria and the reader's report
    And the caller passes the owner's corrected criterion
    When the proposal-writer revises the draft
    Then it has the revised draft read again against the corrected criteria
    And the count of reads restarts, at most two

  # Traces to: D-5, D-11; spec sales-method-ownership (The offer profile has one owner).
  Scenario: A sceptical buyer reads the draft before it comes back
    Given the caller asks for a proposal email
    When the proposal-writer has drafted the proposal
    Then it starts the adversarial reader with the sceptical-buyer role, the draft and the criteria only
    And it revises on the reader's findings and has the draft read at most twice
    And it returns the draft with the reader's last report

  # Traces to: D-5, D-7, D-11; spec subagent-dispatch (The reader runs on what leaves the company).
  Scenario: No reader can be started
    Given the caller asks for a proposal email
    And the session does not let the proposal-writer start a subagent
    When the proposal-writer has drafted the proposal
    Then it returns the draft marked unread, with the read as its first recommendation

  # Traces to: orchestrate-external-skills D-13, D-16; spec skill-orchestration (The orchestrator is reached from a pointer line).
  Scenario: A goal where external skills help goes through skill-orchestration
    Given the person asks to shape an offering or a packaged service
    When the proposal-writer meets that goal
    Then it consults `skill-orchestration` for which skill to use and the Meaningfy rule that wins
    And it does not restate an external method
