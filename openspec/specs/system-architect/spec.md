<!-- generated from architecture/use-cases/system-architect/spec.md sha256:e36da5b26968cd868ddf40294b990f1bc640716916638bf2336a517cc9f75492; edit the use case -->
# UC-W19 System architect

## Purpose

**Brief Description:**

System architect: design a new system first; use cases, architectural decisions, system diagrams. Served by the `system-architect` agent.

**Trigger:** a new system is to be designed

**Stakeholders and Interests:**

- **The architect:** decisions they can defend.
- **The developers:** a design they can build from.
- **The client:** a system that fits their landscape.

**Out of Scope:**

Writing code and the build loop (UC-W18), the detailed conceptual model (UC-W20), code structure
inside a service (`cosmic-python`), and the infrastructure the system runs on (UC-W6).

**Artefacts:**

- The system's use cases, written to the Cockburn convention the `architecture` skill teaches, in
  the project's architecture documentation; read by the developers and by `bdd-gherkin` when it
  derives scenarios.
- The architectural decisions as ADRs on the template the `architecture` skill owns, read by the
  architect, the developers and later reviewers.
- The context and container diagrams (C4 levels 1 and 2), referenced from the documentation;
  read by the developers and the client.

**Evidence:**

- `tests/features/agents/system-architect.feature`: each step announced, agreed and then produced;
  nothing unagreed written; the design handed over, not implemented; work outside the
  architecture refused.
- The artefacts exist and each ADR follows the `architecture` template (checked by reading).
- Planned: an outcome suite for the `meaningfy-architecture` bundle (`evaluate-catalogue`).

**Feedback Loop:**

A design the architect rewrote, or a decision the agent should have asked about, becomes a Defect
issue (`.github/ISSUE_TEMPLATE/defect.yml`); it ends as a fix in `architecture` or
`modelling-conventions`, or a scenario row in `system-architect.feature`. A decision that proved
wrong in the build comes back through the lessons loop (`docs/modules/ROOT/pages/development/lessons-loop.adoc`).

**Slices:**

1. Use cases, ADRs, context and container diagrams with the user: released (`system-architect`,
   `architecture`, `modelling-conventions`, `conceptual-modelling` in `meaningfy-architecture`).
2. Component and code levels, contracts (OpenAPI, AsyncAPI, LinkML): released as method in
   `architecture`; the agent's steps stop at the container level.

**Open Points:**

**Confidence:** high. The owner approved the first four sections on 2026-10-26, and the agent and
its feature file exist.

- What does the hand-over at step 6 consist of: an EPIC seed for an `epic-planner` session, or the artefacts
  alone?

## Requirements

### Requirement: UC-W19 System architect
The catalogue SHALL ensure that the system has its use cases, architectural decisions and system diagrams before code is written.
**Level:** White · **Primary actor:** a Meaningfy architect · **Scope:** the catalogue

#### Scenario: UC-W19.MS Main success
- **GIVEN** The system's goal and its main actors are known.
- **WHEN** 1. The user describes the system to design.
- **AND** 2. The agent states its view and plan.
- **AND** 3. **[human]** The agent drafts the system's use cases; the user agrees.
- **AND** 4. **[human]** The agent drafts the architectural decisions as ADRs; the user agrees.
- **AND** 5. **[human]** The agent draws the context and container diagrams; the user agrees.
- **AND** 6. The agent hands the design over to the implementer.
- **THEN** the system has its use cases, architectural decisions and system diagrams before code is written

#### Scenario: UC-W19.E1a The system's goal or main actors are unclear
- **WHEN** at step 1 the system's goal or main actors are unclear
- **THEN** the agent asks for them before planning, and
  the use case restarts at 1.
- **AND** Nothing is written that the user has not agreed; the decisions already agreed stay recorded.

#### Scenario: UC-W19.E3a The user does not agree a draft (use cases, decisions or diagrams)
- **WHEN** at step 3 the user does not agree a draft (use cases, decisions or diagrams)
- **THEN** the agent revises it, or
  asks what is missing; nothing is written until the user agrees.
- **AND** Nothing is written that the user has not agreed; the decisions already agreed stay recorded.

#### Scenario: UC-W19.E4a A decision needs an option the user has not chosen
- **WHEN** at step 4 a decision needs an option the user has not chosen
- **THEN** the agent returns the options and their
  trade-offs, and asks.
- **AND** Nothing is written that the user has not agreed; the decisions already agreed stay recorded.

#### Scenario: UC-W19.E4b The decision depends on the detailed domain model
- **WHEN** at step 4 the decision depends on the detailed domain model
- **THEN** the agent names the
  `conceptual-modeller` (UC-W20) and keeps the model at sketch depth.
- **AND** Nothing is written that the user has not agreed; the decisions already agreed stay recorded.

#### Scenario: UC-W19.E6a The user asks the agent to write the code
- **WHEN** at step 6 the user asks the agent to write the code
- **THEN** it refuses and returns the work to the
  `implementer` (UC-W18).
- **AND** Nothing is written that the user has not agreed; the decisions already agreed stay recorded.

#### Scenario: UC-W19.E6b Existing architecture artefacts are to be reshaped
- **WHEN** at step 6 existing architecture artefacts are to be reshaped
- **THEN** the agent reads them at 2 and keeps the
  agreed decisions that still hold.
- **AND** Nothing is written that the user has not agreed; the decisions already agreed stay recorded.
