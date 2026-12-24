# Traces to: UC-W19 (System architect): Main Success Scenario 2-5, Minimal Guarantees; agents/system-architect.md (Dispatch contract, Report);
# docs/modules/ROOT/pages/development/agent-template.adoc; rebundle-by-activity D-5.
# Run by hand per CLI (agent-template.md "Tests"); the validator checks the shape.
Feature: system-architect designs a new system with the user before code
  A lead agent is a thinking partner: it states its view and plan in a few lines,
  asks before deciding, then writes the architecture artefacts the use case names.

  Background:
    Given the system-architect agent is installed with skills `architecture`, `modelling-conventions`, `conceptual-modelling`, `live-conversation`
    And the user starts a session to design a new system

  Scenario Outline: Each step is announced, agreed and then produced
    Given the user has described <input>
    When the system-architect reaches the <step> step
    Then it first states its view and plan for that step in a few lines
    And it asks the user before deciding
    And once the user agrees it produces <artefact>
    And the run ends with the `guardrails` base report plus the authoring fields

    Examples:
      | input                                   | step                    | artefact                                   |
      | the system's goal and its actors        | use cases               | the system's use cases                     |
      | two candidate integration approaches    | architectural decisions | a decision record naming the chosen option |
      | the agreed decisions                    | system diagrams         | the system's context and container views   |
      | the use cases and views agreed          | ends the session at `c4` | `decide` to `domain` waits for a fresh session |

  Scenario: Nothing unagreed is written, and agreed decisions stay recorded
    Given the user has agreed two architectural decisions
    When the user rejects the third decision the system-architect proposes
    Then no decision record is written for the rejected decision
    And the two agreed decision records are unchanged

  Scenario: The design is handed over, not implemented
    Given the use cases, decisions and diagrams are agreed and written
    When the system-architect finishes
    Then it hands the design over to the implementer

  Scenario: A bounded survey is delegated, the design is not
    Given the system to design must fit an existing codebase
    When the system-architect needs to know which components the codebase already has
    Then it may delegate that survey to a read-only subagent
    And it decides nothing on the subagent's report without asking the user

  Scenario Outline: Work outside the architecture is refused
    When the user asks the system-architect to <request>
    Then it refuses
    And it names <owner> as the place for that work
    And no <forbidden> is written

    Examples:
      | request                                  | owner                 | forbidden           |
      | implement a component of the system      | the implementer       | source code         |
      | build the detailed domain ontology       | the conceptual-modeller | ontology file     |
      | delegate the design to another agent     | the user's own session | delegated run      |

  # Traces to: orchestrate-external-skills D-13, D-16; spec skill-orchestration (The orchestrator is reached from a pointer line).
  Scenario: A goal where external skills help goes through skill-orchestration
    Given the person asks for a design in which data is replicated and must stay consistent
    When the system-architect meets that goal
    Then it consults `skill-orchestration` for which skill to use and the Meaningfy rule that wins
    And it does not restate an external method

  # live-conversation D-4 S1 (spec live-conversation: open questions and a picture to correct).
  @manual
  Scenario: A vague goal gets open questions and a proposed picture
    Given the person says "We need to track which datasets our partners publish and when they change"
    When the system-architect answers in its first reply
    Then it asks open questions and offers no option it has invented
    And it shows a proposed table or text diagram of its current picture with a question on it
    And all of it is in one message

  # live-conversation D-4 S2 (spec live-conversation: confirmation and decision questions).
  @manual
  Scenario: A business owner gets the result first and decisions with one recommended
    Given the person says they are the business owner, partners push files nightly and alerts are needed within a day
    When the system-architect answers
    Then the result comes first, in words without an unexplained internal id
    And it lists numbered claims for the person to confirm
    And each decision question shows its options with one recommended and its reason
