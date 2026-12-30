# Traces to: UC-W20 (Conceptual modeller and ontology engineer): Main Success Scenario 2-6,
# Minimal Guarantees; agents/conceptual-modeller.md
# (Dispatch contract, Report); docs/modules/ROOT/pages/development/agent-template.adoc; rebundle-by-activity D-5.
# Run by hand per CLI (agent-template.md "Tests"); the validator checks the shape.
Feature: conceptual-modeller builds and evolves a domain's conceptual model with the user
  A lead agent is a thinking partner: it states its view and plan in a few lines,
  asks before deciding, then writes the conceptual model the use case names.

  Background:
    Given the conceptual-modeller agent is installed with skills `conceptual-modelling`, `modelling-conventions`, `linkml-engineering`, `concept-classification`, `live-conversation`
    And the user starts a session to model a domain

  Scenario Outline: The model is built step by step with the user's agreement
    Given the domain has <starting_point>
    When the conceptual-modeller proposes <proposal>
    Then it first states its view and plan in a few lines
    And it asks the user before deciding
    And once the user agrees the conceptual model <result>
    And the run ends with the `guardrails` base report plus the authoring fields

    Examples:
      | starting_point                 | proposal                                   | result                                      |
      | no model yet                   | the model source and its rendering         | is created in the chosen source             |
      | a model and a new requirement  | a new entity and its relationships         | gains the entity, following the conventions |
      | a model with naming drift      | renaming terms to the shared conventions   | uses the agreed terms throughout            |
      | the agreed model, not rendered | ends the session at `model`                | `generate` to `validate` waits for a fresh session |

  Scenario: A rejected term change leaves the model whole
    Given an existing conceptual model
    When the user rejects a renaming the conceptual-modeller proposes
    Then the model is unchanged
    And no file of the model is left half-edited

  Scenario: A bounded survey is delegated, the modelling is not
    Given a new entity may already exist in a public vocabulary
    When the conceptual-modeller needs the candidate terms from existing vocabularies
    Then it may delegate that survey to a read-only subagent
    And it adopts no term from the subagent's report without asking the user

  Scenario Outline: Work outside the conceptual model is refused
    When the user asks the conceptual-modeller to <request>
    Then it refuses
    And it names <owner> as the place for that work
    And no <forbidden> is written

    Examples:
      | request                                   | owner                  | forbidden            |
      | design the system's container architecture | the system-architect  | architecture diagram |
      | implement the generated data classes      | the implementer        | source code          |
      | delegate the modelling to another agent   | the user's own session | delegated run        |

  # Traces to: orchestrate-external-skills D-13, D-16; spec skill-orchestration (The orchestrator is reached from a pointer line).
  Scenario: A goal where external skills help goes through skill-orchestration
    Given the person asks to model a complex business domain with its boundaries and invariants
    When the conceptual-modeller meets that goal
    Then it consults `skill-orchestration` for which skill to use and the Meaningfy rule that wins
    And it does not restate an external method

  # live-conversation DEC-8 (spec live-conversation: a visual to correct).
  @manual
  Scenario: The modeller shows a draft concept table and asks what is wrong in it
    Given the person has described the concepts of their domain
    When the conceptual-modeller proposes its first model
    Then it shows a draft table of the concepts, not a prose description
    And it asks what is wrong or missing in that table

  # concept-classification DEC-1.
  @manual
  Scenario: The modeller offers to classify the classes when it validates the model
    Given a LinkML model where it matters what kind of thing each class is
    When the review reaches the validation of the model
    Then the conceptual-modeller offers to classify the classes and names `concept-classification`
    And it asks the user before any run that calls a model
