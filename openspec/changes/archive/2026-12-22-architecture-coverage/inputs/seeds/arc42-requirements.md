# Seed: what arc42 asks of an architecture description

Secondary input, kept as received; never groomed. The EPIC (`proposal.md`) is the primary truth.

**Source:** the twelve pages `https://docs.arc42.org/section-1/` to
`https://docs.arc42.org/section-12/`, fetched on 2026-12-22 by a fetch subagent (all twelve loaded),
and the topic diagram of section 8,
`https://docs.arc42.org/assets/images/sections/08/concepts-EN.drawio.png`, read by the lead on the
same day. The text below is the subagent's paraphrase of the pages, not a quotation. The lead read
none of the twelve pages itself.

**Use:** a checklist of what the source must be able to answer. arc42 is not a document to fill in.

## Section 1. Introduction and goals

- Sub-sections: 1.1 Requirements overview, 1.2 Quality goals, 1.3 Stakeholders.
- 1.1: a short description of the functional requirements and driving forces, an extract of the
  requirements, and links to the requirements documents.
- 1.2: the top three (at most five) architecture quality goals of highest importance to the major
  stakeholders, not project goals. Form: a table of goals with concrete scenarios, ordered by
  priority.
- 1.3: an explicit overview of the stakeholders: people, roles or organisations that should know
  the architecture, must be convinced of it, must work with it or its code, need its documentation,
  or decide about the system. Form: a table with the columns Role/Name, Contact, Expectations.

## Section 2. Architecture constraints

- Any requirement that limits the architects' freedom in design, implementation or process
  decisions. Optionally split into technical constraints, organisational and political constraints,
  and conventions (programming, versioning, documentation, naming).
- Form: simple tables of constraints with explanations.

## Section 3. Context and scope

- Sub-sections: 3.1 Business context, 3.2 Technical context.
- 3.1: all communication partners (users, IT systems) with their domain inputs, outputs or
  interfaces. Form: a diagram of the system as a black box, or a table of partner, inputs, outputs.
- 3.2: the technical interfaces (channels, transmission media) and a mapping of the domain inputs
  and outputs to the channels they use.

## Section 4. Solution strategy

- A short summary of the fundamental decisions: technology decisions, the top-level decomposition,
  how the key quality goals are reached, and relevant organisational decisions.
- Form: short; a list or a table of quality goal, scenario, solution approach, link to details.

## Section 5. Building block view

- The static decomposition into building blocks and their dependencies, in levels.
- White box: an overview diagram, the motivation for the decomposition, the black boxes it holds.
- Black box fields: purpose or responsibility; interfaces; optionally quality or performance
  characteristics, the directory or file location, fulfilled requirements, and open issues or risks.

## Section 6. Runtime view

- Behaviour of the building blocks in scenarios from: important use cases, interactions at critical
  external interfaces, operation and administration (launch, start-up, stop), and error and
  exception scenarios. A representative selection, not a large number.

## Section 7. Deployment view

- Sub-sections: 7.1 Infrastructure level 1; 7.2 Infrastructure level 2.
- (1) The technical infrastructure that runs the system: locations, environments, computers,
  processors, channels, network topologies. (2) The mapping of the software building blocks to
  that infrastructure. All relevant environments (development, test, production) are documented.
- 7.1 also holds the justification for the structure and its quality or performance features.
- Form: diagrams, plus tables and text.

## Section 8. Cross-cutting concepts

- Practices, patterns, regulations or solution ideas that concern several building blocks. The page
  says to pick only the most needed topics and not to try to cover every topic of its diagram.
- Form: concept papers of any structure, example implementations, model excerpts or scenarios.
- The diagram ("arc42 Proposals for Crosscutting Concerns"), as the lead read it:
  - **Domain concepts:** domain terminology, domain processes, domain (data) models.
  - **Patterns:** architecture patterns, design and coding patterns.
  - **Safety and security:** authorisation and authentication, information security, safety and
    security standards compliance, safety, threat analysis.
  - **Development processes:** build, test, deployment and release, configuration, software
    evolution.
  - **Operation and administration:** provisioning and setup, high availability, disaster recovery,
    clustering and scaling, observability and monitoring, logging and tracing.
  - **Under the hood:** persistence (CRUD, schema evolution, read and write optimisation), user
    interface (user experience, ergonomics, internationalisation and localisation), process
    control, plausibility checks and validation, integration and communication, exception and error
    handling, parallel processing, business rules, reporting, batch processing.

## Section 9. Architecture decisions

- Important, expensive, large-scale or risky decisions with their rationale. The architecture
  decision record fields: title, context, decision, status, consequences.

## Section 10. Quality requirements

- Sub-sections: 10.1 Quality requirements overview; 10.2 Quality scenarios.
- 10.1: an overview grouped by category or topic. 10.2: scenarios that make the requirements
  concrete and checkable. Short form: context, stimulus, metric or acceptance criteria. Long form:
  id, name, source, stimulus, environment, artefact, response, response measure.

## Section 11. Risks and technical debt

- A list of identified technical risks or technical debts, ordered by priority. Form: a list or a
  table, probably with suggested measures to minimise, mitigate or avoid a risk or to reduce debt.

## Section 12. Glossary

- The most important domain and technical terms. Form: a table of term and definition.
