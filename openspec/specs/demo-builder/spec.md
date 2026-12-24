<!-- generated from architecture/use-cases/demo-builder/spec.md sha256:0652bddc1bf32ed9ecc5932edada5bd286ef13643c25770aaabd46720282544f; edit the use case -->
# UC-W21 Demo builder

## Purpose

**Brief Description:**

Demo builder: quick demos in Neo4j, GraphWise or others, synthetic data on a demo domain, interaction shown through metaphacts, Linkurious and AI agents.

**Trigger:** a prospect needs a demo

**Stakeholders and Interests:**

- **The pre-sales consultant:** a convincing demo, built fast.
- **The prospect:** to see a problem like theirs solved on data that looks like theirs.
- **The owner:** demos that can be reused, and no client data in any demo.

**Out of Scope:**

Qualifying the prospect (UC-W10), the offer (UC-W8), the production conceptual model (UC-W20) and
building the client's real solution (UC-W18).

**Artefacts:**

- Planned: the demo package (model, synthetic data, load scripts, demo script); where it is kept is
  open. Read by the consultant and reused for later demos.
- Planned: the running demo on a demo instance of the chosen stack.
- Planned: the `demo-builder` agent and the demo-scaffolding skill (`add-demo-builder`).

**Evidence:**

- Planned: Gherkin scenarios and an outcome suite (`add-demo-builder`).
- The demo script runs end to end on a fresh environment, and the data holds no real names (checked
  on the artefact).

**Feedback Loop:**

A demo that failed in front of a prospect, or a question it could not answer, becomes a Defect issue;
it ends as a change to the scaffolding or the story template. Demos that worked are kept as examples.

**Slices:**

1. A graph demo with synthetic data on one store: planned (`add-demo-builder`). The modelling step can
   lean on the released `conceptual-modelling` skill.
2. Interaction through metaphacts, Linkurious or an AI agent: planned (`add-demo-builder`).

**Open Points:**

**Confidence:** low. The owner named the stacks and the synthetic-data rule; the steps, the slices and
the artefact are a first guess.

- Which stack and which demo domain come first, and who hosts the demo environments?
- Where are demos kept so they can be reused: a demo repository, or elsewhere?

## Requirements

### Requirement: UC-W21 Demo builder
The catalogue SHALL ensure that a working demo exists on a demo domain with synthetic data, showing the interaction through the chosen tools.
**Level:** White · **Primary actor:** a Meaningfy pre-sales consultant · **Scope:** the catalogue

#### Scenario: UC-W21.MS Main success
- **GIVEN** The prospect's domain and question are known from qualification (UC-W10). The consultant has access
  to a demo environment for the chosen stack (Neo4j, GraphWise or another store; metaphacts,
  Linkurious or an AI agent for the interaction).
- **WHEN** 1. The consultant names the prospect's domain, the question the demo must answer and the stack.
- **AND** 2. The agent proposes a demo story: the question, a small model, the data and the moments to show.
- **AND** 3. **[human]** The consultant approves the story.
- **AND** 4. The agent builds a small conceptual model of the demo domain.
- **AND** 5. The agent generates synthetic data that fits the model and the story.
- **AND** 6. The agent loads the model and data into the chosen store and wires the interaction layer.
- **AND** 7. The agent runs the demo script end to end and returns the steps and what each one shows.
- **AND** 8. **[human]** The consultant rehearses and presents the demo.
- **THEN** a working demo exists on a demo domain with synthetic data, showing the interaction through the chosen tools

#### Scenario: UC-W21.E1a A demo for the domain already exists
- **WHEN** at step 1 a demo for the domain already exists
- **THEN** the agent adapts it instead of starting again.
- **AND** Only synthetic data is used. No environment is changed outside the demo's own space. Nothing is shown
  to the prospect without the consultant.

#### Scenario: UC-W21.E6a The agent has no access to the environment
- **WHEN** at step 6 the agent has no access to the environment
- **THEN** it returns the model, the data and the load
  scripts for the consultant to load.
- **AND** Only synthetic data is used. No environment is changed outside the demo's own space. Nothing is shown
  to the prospect without the consultant.

#### Scenario: UC-W21.E7a A step fails
- **WHEN** at step 7 a step fails
- **THEN** the agent fixes it or removes it from the script, and says which.
- **AND** Only synthetic data is used. No environment is changed outside the demo's own space. Nothing is shown
  to the prospect without the consultant.
