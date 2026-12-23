# Skillery modelling and architecture toolkit: specifications that drive code

Dec 19, 2026 · @Eugeniu Costetchi

## Summary

The modelling practice already makes the conceptual model the single source from which semantic and technical artefacts are generated. Three things are missing for it to drive software as well as it drives ontologies: the model carries structure but not behaviour, the architecture is written for readers and not for tools, and one shape template serves three different kinds of work. This handover defines nine packages for the architects and ontologists who maintain the `meaningfy-architecture` bundle and the shaping skills.

**Companion.** [Skillery coding toolkit: contracts and verification for agentic development](https://claude.ai/artifact/7CqyeucuKbnssmRKA1iEoA) covers the code side: strict types, contracts in code, the integrity guard, assurance tiers. Its packages are cited here as WP 1 to WP 12; the packages of this handover are MA 1 to MA 9.

**Basis.** The bundles `meaningfy-architecture`, `meaningfy-building` and `meaningfy-core` as synced on 19 December 2026.

**The rule behind every recommendation.** A statement in a model or a specification earns its place when it settles a question a builder would otherwise guess, and when a tool can generate code from it or check code against it. Anything else is documentation.

| MA | Change | Closes | Effort |
| --- | --- | --- | --- |
| 1 | The model carries behaviour: aggregate roots, invariants, lifecycles, value objects | Invariants start in an EPIC’s PLAN; the model cannot say where consistency lives | Medium |
| 2 | A constraint ladder, and one fixture set run against every generated target | A rule can sit in the wrong place, and Pydantic and SHACL can disagree unnoticed | Medium |
| 3 | Model versions and breaking-change detection | A model change reaches consumers with no signal of what breaks | Small |
| 4 | Architecture records as typed, identified text, with their own schema | Drivers, components and boundaries are prose and diagrams a tool cannot read | Medium |
| 5 | Every record declares its Confirmation, at one of three strengths | Only ADRs have one; a driver with a number becomes no test | Small |
| 6 | Contracts state failure, and trust boundaries are declared once | Contracts give shapes; error, retry and ordering rules are implied | Small |
| 7 | The golden thread hardened into a checked, queryable graph | The chain is coarse by decision, awaiting an architecture documentation standard | Medium |
| 8 | Typed work shapes: three defined kinds, each with its own content and exit, and a general one | Architecture, modelling and development work share one template | Medium |
| 9 | The shape template gains what the hand-over check already asks for | The success measure and the model and contract deltas have no section | Small |

MA 1, MA 4 and MA 8 carry most of the effect. MA 7 depends on MA 4.

## Principles shared with the coding handover

The eight principles below are the same ones the coding handover applies to code, restated for models and specifications. A package in either handover that breaks one of them is wrong.

| Principle | In code (coding handover) | In models and specifications (this handover) |
| --- | --- | --- |
| The check is independent of the generator | The builder does not own the tests it must pass | The builder does not own the model, the contracts or the architecture records it must satisfy |
| Cheapest form first | Type, then model constraint, then contract, then test | Schema constraint, then model rule, then shape rule, then code contract |
| One home per fact | An invariant lives in one validator or one contract | A fact lives in the model or in one record; every document and diagram is a view |
| Generated beats checked beats reviewed | A rule a script can decide never reaches a reviewer | A statement code is generated from cannot drift; one a test is derived from fails a gate; one a person reads is the last resort |
| Deterministic outside the model’s reasoning | Linters and scripts before any reviewer | Generation runs through `make`, never through the agent; this bundle already says so |
| Protected artefacts | Tests, scenarios and gate configs change only with a decision id | The model, the contracts and the architecture records are protected the same way, by the same guard (WP 2) |
| The same name everywhere | No free strings; names reveal the domain | A model term is the class name, a use case title is the service function, an enumeration value is never retyped |
| Proportion | The assurance tier decides which checks a project runs (WP 10) | The tier decides which specification artefacts a project must have |

### What data-centric and model-centric mean here

- **Data-centric.** The data and its meaning outlive any application. Applications are consumers of the model, and none of them owns it.
- **Model-centric.** The model is the working source, not a picture of the code. A change starts in the model and reaches the code by generation.
- **Ontology-driven.** Identity, definitions and constraints are complete enough to produce OWL and SHACL, even when a project ships only Python and JSON. `linkml-engineering` already requires this.

The consequence for agents is direct: the less an agent has to invent about the domain, the less it gets wrong, and the less it has to read.

## The derivation chain

*Diagram: Agents write behaviour; the model and the records supply the rest (derivation chain · 2 sources, 4 derived groups, 1 hand-written part)*

Conceptual model · LinkML: classes, slots, enums, · aggregates, invariants, · lifecycles, definitions\
Architecture records · drivers, use cases, · contracts, components, · boundaries, decisions\
Semantic artefacts · OWL, SHACL shapes, SKOS, · JSON-LD context\
Technical artefacts · Pydantic with validators, · JSON Schema, database DDL\
Derived checks · API contract tests, import · rules, fitness tests\
Skeletons and briefs · ports, service signatures, · features, records by id\
What agents write · Behaviour only: service · bodies, adapters and · entrypoints. · Checked by the gates · against everything to · the left.

Two sources feed everything. The conceptual model yields the semantic and technical artefacts, as it does today. The architecture records yield the checks and the skeletons, which is new. What is left for an agent is behaviour, and every gate compares that behaviour with what the two sources say.

Three properties make the chain work:

- **Each arrow is a `make` target.** Nothing on it passes through an agent. A stale output fails the freshness gate, as `make check-models` does today for the model.
- **Each element has an identifier that survives the arrow.** A class IRI, a use case id and an invariant id appear unchanged in the generated artefact, the test and the brief.
- **The sources are small and typed.** A planner pastes the few records a task needs into its brief by id. The builder reads no narrative.

## What the conceptual model must carry

The model already states structure: classes, reusable slots, enumerations, ranges, cardinalities and patterns. To drive software it must also state where consistency lives and how things may change. Five additions cover it.

| Model element | How it is stated | What is generated from it | What checks it |
| --- | --- | --- | --- |
| **Aggregate root** | An annotation on the class, beside its `identifier` slot; one schema file per aggregate, as `generation-and-templates.md` already lays out | One repository port stub per root | A script: no repository for a class that is not a root |
| **Value object** | An annotation on the class | A frozen Pydantic model | The model cannot be mutated; the type checker refuses assignment |
| **Invariant inside one aggregate** | A LinkML constraint where one exists (`unique_keys`, bounds, `pattern`); a class-level rule where it relates slots; an annotation with id, statement and kind (state or history) where neither can express it | A model validator, or its stub carrying the `INV-` id; a SHACL constraint; a property test skeleton | The fixture set of MA 2; the traceability check of WP 3 |
| **Lifecycle** | A state enumeration and a transition table (state, event, next state, guard) | One transition function; a stateful test | The stateful test, generated from the table |
| **Classification of data** | An annotation on the slot: personal, confidential, public | A marker on the generated field | The trust boundary rules of MA 6; a lookup for the security surface |

Three notes on scope:

- **An invariant across two aggregates is not a model rule.** It is a service postcondition or an event, as the coding handover says. The model records it as a statement with its id and the aggregates it spans, and generates nothing.
- **Lifecycles are for entities that have one.** The house default of `architecture`, that entity evolution is tracked by monotonic versions and not by status fields, stands. A transition table is written only where the domain itself has named states.
- **Generator support must be confirmed.** How far the pinned LinkML generators render class-level rules into Pydantic and SHACL is not established here. MA 1 starts with a spike; where support is missing, a custom template renders the stub, by the technique `generation-and-templates.md` already uses for the strict base.

### The constraint ladder (MA 2)

A rule is stated on the highest rung that can express it. Each step down is dearer to keep in step.

1. **A schema constraint:** range, `required`, `pattern`, bounds, `unique_keys`, an enumeration. Generated into every target.
2. **A model rule** relating slots of one class. Generated where the generator supports it.
3. **A shape rule** in SHACL, for what the data must satisfy in a store and the schema cannot say.
4. **A code contract** on a port or a service, for what relates input to output or spans aggregates.
5. **A test alone**, only for what none of the above can state.

`linkml-engineering` already names the mistake of a validation in Python that the schema can state. The ladder extends that rule downwards and gives a reviewer a single question to ask: could this have been stated one rung higher?

### One fixture set for every target (MA 2)

The same constraint is rendered into Pydantic, JSON Schema and SHACL by different generators, and nothing today proves they agree. `linkml-engineering` advises one valid and one invalid instance per constraint; that advice becomes a gate:

- Each constraint has one valid and one invalid instance, kept beside the schema.
- A target, `make check-constraints`, runs every instance through each generated target the project ships.
- A valid instance that any target rejects, or an invalid one that any target accepts, fails the gate.

This is a differential test across the model’s own renderings. It is cheap, deterministic, and catches the class of defect that a regenerated golden file cannot.

### Versions and breaking changes (MA 3)

- The model has a version, and a change is classed by a script that compares two schema versions: a removed element, a narrowed range or a newly required slot is breaking; an added optional element is not.
- A breaking change sets the **BREAKING** mark in the shape’s *What Changes*, which the proposal template already provides, and names the consumers to regenerate.
- A model that lives in its own repository is consumed at a pinned version, as `conceptual-modelling` already says. The pin moves in a shape of its own.

### Validation assets become test assets

The model validation of `conceptual-modelling` produces example instances and competency questions with agreed answers, and testing rule 16 of `cosmic-python` keeps them as tests. Two uses are added: the example instances seed the `Examples:` rows of Gherkin features, and they are the first fixtures of the constraint gate.

## Architecture artefacts: the minimal set and its form

Six records are the minimum for a Standard-tier project, and a Critical-tier project adds four. Each is typed text with an identifier, names its counterpart in code, and declares how it is confirmed.

### The records

| Record | Id | Form | Counterpart in code | Confirmation |
| --- | --- | --- | --- | --- |
| Quality driver | `DR-` | A row written as a scenario: stimulus, environment, response, the measure with its number, how it is measured | A fitness test with the number as a named constant | Checked: the integration or e2e lane |
| Domain model | class IRI, `INV-` | LinkML, as the section above | Generated models, validators, ports | Generated, plus the constraint gate |
| Use case | `UC-W`, `UC-B` | The White and Blue templates | One service function per Blue use case; Gherkin features | Checked: scenario traceability |
| External contract | `CT-` | OpenAPI, AsyncAPI or JSON Schema, with failure semantics per operation | Request and response models, router or handler stubs, settings fields | Checked: contract tests against the running application |
| Component inventory | `C-` | A table: component, tier, layers, allowed dependencies, deployable unit, assurance tier | Package folders and `.importlinter` | Checked: import-linter, exhaustive |
| Decision | `ADR-` | The ADR template | Whatever its Confirmation names | The tool or reading it states |
| *Critical tier:* lifecycle | with the class | A transition table | A transition function and a stateful test | Checked |
| *Critical tier:* trust boundary | `TB-` | A row: what crosses, in which direction, the control, the paths it covers | Validation at the entrypoint; the security-surface lookup | Checked where a rule exists, else reviewed |
| *Critical tier:* failure semantics | with the contract | Per operation: errors, timeout, retry rule, idempotency, ordering | Port contract tests on fake and real | Checked |
| *Critical tier:* deployment view | with the inventory | Which component runs where | The infra templates | Reviewed |

A Script-tier project needs none of these beyond one sentence stating what done means.

### Five rules of form

1. **Records are the source; diagrams and pages are views.** The index page of `architecture-index-page.md` keeps its shape, and its tables are rendered from the records. An agent reads the index first, then loads only the records its task names.
2. **Every record has a stable identifier.** `DR-`, `UC-`, `ADR-`, `DEC-`, `INV-` and `N-` exist. `CT-` for contracts, `C-` for components and `TB-` for trust boundaries are added.
3. **Normative statements are end states with a strength.** “The order service MUST reject a second request with the same idempotency key” can be tested. The clarity gate already rejects “gracefully” and “as usual” in a PLAN; the same check applies to records.
4. **Each statement is marked present or planned.** Nobody builds against what does not exist yet.
5. **Each record states its Confirmation at one of three strengths** (MA 5): generated, checked or reviewed. *Reviewed* needs a reason. The `design` lens already treats an automatable Confirmation that is not automated as a finding for ADRs; the rule extends to every record.

### The records have a schema of their own (MA 4)

The architecture records are data, and Meaningfy’s method for data is a model. A small LinkML schema defines the record types (driver, use case, contract, component, boundary, decision, invariant) and their relations (shapes, refines, realises, crosses, confirms). Three things follow at no extra design cost:

- **Validation.** A record with a missing field, a dangling reference or an unknown identifier fails `linkml-validate`.
- **Generation.** The index page tables, the component diagram and `.importlinter` are rendered from the records.
- **A queryable graph.** Rendered as RDF, the records answer the walkthrough’s questions as queries: which driver has no decision, which use case step has no component, which code path realises `DR-1`. This is the golden thread of MA 7, and it is the same explainability Meaningfy sells to clients under DORA and the AI Act.

### Enterprise Architect models become a view

`architecture` names Enterprise Architect models as a deliverable. They stay where a client or an ArchiMate audience needs them. They cannot be the source for builders, because an agent cannot read or compare them. The text records are the source, and the Enterprise Architect model is drawn from them. `project-setup` already works this way for dependencies: the specification is written first in `code-anatomy.md` and the import contracts are translated from it.

## What exists today

The foundation is strong: the model-centric rule, deterministic generation and the validation of meaning are all in place. The table lists what each skill already provides and where it stops.

| Skill | What it provides | Where it stops |
| --- | --- | --- |
| `conceptual-modelling` | The model is the single living definition; every artefact is generated from it outside the agent’s path. Model validation by example instances, competency questions with agreed answers and a domain-expert review, kept as tests. The model is the glossary. The source decision is recorded | Marked provisional pending a first engagement. Speaks of aggregates in validation but gives no way to mark one. States no behaviour |
| `linkml-engineering` | Derive, author, generate, guard. Complete OWL and SHACL even when only Python ships. A strict Pydantic base through a template. One schema file per aggregate. Gates: lint without muting, codegen freshness, example round-trip. Constraints belong in the schema, not in Python | The per-constraint valid and invalid instance is advice in a mistakes table, not a gate. Gates are chosen per project by conversation, with no link to a tier |
| `modelling-conventions` | Reusable properties, stable implicit URIs, a definition on every element, closed sets as enumerations, every constraint declared in the model | Covers structure and identity only |
| `architecture` | Driver-first and contract-first. A drivers table with ids, sources and the ADRs each shapes. White and Blue use cases with a mapping to Gherkin. ADRs with a Confirmation. A walkthrough and spikes before an ADR is accepted. Consumer needs for a library | Drivers become no test. Contracts specify shape; idempotency and failure paths live in the Blue use case prose. No trust boundaries. Enterprise Architect models as the deliverable |
| `formal-reasoning` | Competency questions and rule sets run in clingo or SWI-Prolog, tests written first, each rule paraphrased back | Not connected to rule tables in a PLAN |
| `epic-planning` | The shaping session orders the work: architect, model, validate, sort by owner, slice, order. A proposal with why, appetite, decisions, rabbit-holes and no-gos. A PLAN with invariants and an error matrix. Tasks with files, test-first steps, what to keep and a done check. An attack and a gate before any build | One template for every kind of work. The hand-over check asks for a success measure the template has no section for. Model and contract changes have no declared place |
| The golden thread (`epic-planning/references/golden-thread.md`) | A chain from decision package to commit; author-minted ids; the PLAN must cite its EPIC | Coarse and provisional by its own statement, waiting for an architecture documentation standard. The upper rungs are convention only |
| `test-strategy` (`meaningfy-core`) | A matrix of checks for modelling, architecture and shaping | Risk checks for modelling and robustness checks for architecture are recorded as not surveyed |

### Strengths to keep

- **Generation never passes through the agent.** Every transformation is a `make` target, and a stale output fails a gate.
- **Meaning is validated by people, and the validation is kept as tests.** Agents verify; a domain expert validates.
- **OWL and SHACL completeness is required even when not shipped.** It keeps identity and definitions honest.
- **Use cases are the source for Gherkin.** A scenario with no use case is a catalogue gap, fixed in the use case first.
- **The shaping session already runs architecture, then modelling, then slicing.** MA 8 gives each of those steps a shape of its own.

## What is missing

Nine gaps, ranked by how much guessing each leaves to the builder.

| Gap | Evidence | What the builder has to guess today | Closed by |
| --- | --- | --- | --- |
| G1 The model states no behaviour | No aggregate marker, no invariant, no lifecycle in any modelling skill; `INV-` rows first appear in an EPIC’s `design.md` | Which class owns consistency, what must always hold, which changes are legal | MA 1 |
| G2 One template for three kinds of work | `proposal.md` has no kind; `epic-planning` is scoped to software development, yet the shaping session produces architecture and model changes | What an architecture or modelling shape must deliver and when it is done | MA 8 |
| G3 Architecture is not machine-readable | Drivers and scope are tables on an index page; structure is a diagram; the deliverable is an Enterprise Architect model | Which component a task belongs to and what it may depend on, until `code-anatomy.md` is written by hand | MA 4 |
| G4 Rendered targets are not proven to agree | No gate runs one instance through Pydantic, JSON Schema and SHACL | Nothing; the builder trusts all three, and one may be wrong | MA 2 |
| G5 Only ADRs are confirmed | The index page’s drivers carry a number and no test | Whether the latency or load target is met | MA 5 |
| G6 Contracts are silent on failure | Idempotency and failure paths are prose in Blue use cases | Timeouts, retries, ordering, what to return on a duplicate | MA 6 |
| G7 The thread breaks above the EPIC | `golden-thread.md` calls the upper rungs convention only | Which driver or use case a piece of code serves | MA 7 |
| G8 The shape lacks sections its own check asks for | The hand-over table asks for a success measure with inputs and baseline; the template has none. No section declares model or contract deltas | What success is measured by, and whether the shape may touch the model | MA 9 |
| G9 A model change gives no signal | No version rule or breaking-change classification in the modelling skills | Whether regenerating will break a consumer | MA 3 |

### Why G1 comes first

Every package of the coding handover that deals with correctness needs a home for its invariants: contracts on ports, model validators, traceability of `INV-` ids. Without aggregates in the model, the planner invents that home anew in every EPIC. With them, an invariant is stated once, generated into every target, and carried by its identifier into the PLAN, the test and the code.

### Why G2 comes second

A shape is the unit of delegation to an agent. A shape that does not say what kind of work it is cannot say what done means, and an agent that does not know what done means will define it.

## Work shapes

A shape states one bet for one kind of work. Three kinds have a defined content and exit: architecture, modelling and development. A fourth kind, general, stays free for all other work. The shape template keeps its Shape Up core for all four and gains a kind.

### What every shape contains

### A shape is the business view

A shape is written from the side of the value it creates: who gains what, why now, how much it is worth, and how success will be seen. It holds no technical design. The template’s own comment already says so: why and what, never how. The technical view is the PLAN derived from the shape, and the kind decides what that PLAN must hold.

|  | The shape (`proposal.md`) | The PLAN (`design.md` and `tasks.md`) |
| --- | --- | --- |
| **View** | Business | Technical |
| **Answers** | Why, for whom, how much it is worth, what is out, how success is seen | How, from which records, in which order, proven by what |
| **Written with** | The owner of the value | The architect, the modeller or the planner |
| **Read by** | Whoever decides to place the bet | Whoever builds and checks |
| **Judged by** | The readiness check | The clarity gate |

Every kind of shape states its value in business terms, including the kinds whose work is technical:

| Kind | The value it creates | Success is seen when |
| --- | --- | --- |
| Architecture | A risk retired or an option opened: the organisation can commit to a direction | The decisions are taken, and the people who must build on them confirm that they can |
| Modelling | Shared meaning: a question the business asks can be answered from its data, or two parties mean the same thing by a term | The domain expert gets the agreed answers to the agreed questions |
| Development | A capability in someone’s hands | The person it is for does the thing, in the demo |
| General | Stated by the author | Stated by the author |

A shape that can only state its value in technical terms is a task of some other shape, not a bet of its own.

### What every shape contains

The proposal template already has the first six sections. Three are added (MA 9), all in the business view.

| Section | Purpose | Status |
| --- | --- | --- |
| Parents, Starts after | The golden thread upwards and the order between shapes | Exists |
| Why | The problem or opportunity, who has it, and why now, judged from the first fifteen lines | Exists |
| Appetite | How much the bet is worth, as one of six sizes of depth | Exists |
| Solution outline | The approach, as outcomes | Exists |
| Key decisions | Each a `DEC-` with because and so | Exists |
| Rabbit-holes, No-gos | The traps and what is out of scope | Exists |
| **Kind** | Architecture, modelling, development or general. It selects what the PLAN must hold and how the shape ends | New |
| **Success measure** | What is measured, from which inputs, against which baseline, and what must not be used to reach it. The hand-over check already asks for this | New section for an existing rule |
| **Demo** | What the beneficiary will see or be able to do at acceptance, in one or two sentences | New |

### What opens every PLAN

Three technical facts are needed before any task is written. They belong at the top of `design.md`, not in the shape.

| Section | Purpose |
| --- | --- |
| **Assurance tier** | Script, Standard or Critical, taken from the project profile (WP 10) or from the component touched |
| **Records touched** | The identifiers this work reads: drivers, use cases, model classes, contracts, components. Cited, never restated |
| **Protected changes** | The model, contract and scenario changes this work is allowed to make, each marked breaking or not; or “none” |

*Records touched* lets the planner build each brief from a few records by identifier. *Protected changes* tells the integrity guard what this work may alter, so any other change to a protected artefact fails.

### What each kind adds

The first row is the bet the shape places. The rows below it describe the PLAN and the delivery that follow from a shape of that kind.

|  | Architecture shape | Modelling shape | Development shape |
| --- | --- | --- | --- |
| **The bet** | A set of decisions will meet the drivers | A model change will answer the domain’s questions | Code will deliver a use case |
| **The PLAN states going in** | The drivers in question, each with its number. The decisions to take, as questions. The use cases in scope. The constraints | The competency questions the model must answer, and who agreed the answers. The source texts, standards and vocabularies. The aggregates in scope. The consumers a breaking change would reach | The use case ids and scenarios. The model version and contracts consumed. The invariants and the error matrix. The component and its tier |
| **Produces** | Records: drivers, use cases, contracts, component inventory, ADRs with their Confirmation. Walkthrough evidence. Spike results | The model delta. Regenerated artefacts. Example instances, competency-question tests, constraint fixtures. The expert review. A version with its breaking mark | Code and tests. No model or contract change beyond *Protected changes* |
| **Never produces** | Production code | Hand-written code beyond templates | A silent change to the model or a contract |
| **Done when** | The walkthrough passes every use case step. Every driver has a decision and a Confirmation. The records validate against their schema | `make generate-models` is clean. The constraint gate passes on every shipped target. Competency questions give the agreed answers. The domain expert’s review is in `evidence/` | The gates of the tier pass. The scenarios trace to tests. The acceptance demo is accepted |
| **Who validates** | The developer, at the walkthrough | The domain expert | The developer, at the demo |
| **Run by** | `system-architect` | `conceptual-modeller` | `epic-planner`, then the delivery team |
| **Feeds** | Modelling and development shapes, by slicing | Development shapes, through a pinned model version | The as-built views |

### The general shape

A general shape is for work that is none of the three: documentation, a change to the method or a skill, research, an operations task, a commercial or internal deliverable. It keeps the common core and adds nothing, so its author supplies what a kind would otherwise fix.

|  | General shape |
| --- | --- |
| **The bet** | Stated by the author in *Why* |
| **The PLAN states going in** | The inputs it reads, under *Records touched*, or “none” |
| **Produces** | Whatever the *Solution outline* names |
| **Never produces** | A change to the model, a contract, an architecture record or production code, beyond what *Protected changes* declares |
| **Done when** | Written by the author as a check someone can run or observe. This line is mandatory, because no kind supplies it |
| **Who validates** | Named by the author |
| **Run by** | The agent whose activity fits, or the main session |

Three rules keep it from becoming the default:

- **The kind is always chosen, never assumed.** A shape with no kind fails the readiness check. General is a deliberate answer.
- **A general shape that turns out to decide architecture, change the model or deliver code is re-kinded.** The ride-along rule below applies to it as to a development shape.
- **A recurring general shape becomes a kind.** When three general shapes end on the same proof, that proof and its inputs are proposed as a new kind, with its own column in the table above.

### Rules between kinds

1. **One kind per shape.** A shape that needs a decision, a model change and code is three shapes, linked by *Starts after*. The shaping session of `epic-planning` already runs them in that order.
2. **A small additive change may ride along.** A development shape at TINY or SMALL may add an optional slot or a contract field, if it is declared under *Protected changes* and is not breaking. A breaking change always gets its own modelling or architecture shape.
3. **A builder who finds the model or a contract wrong stops.** The finding becomes a decision or a new shape. Editing the code to disagree with the source is the specification’s version of weakening a test.
4. **Appetite means depth in every kind.** For an architecture shape it bounds how many decisions and levels are opened; for a modelling shape, how many aggregates; for a development shape, how many capabilities.
5. **A spike is not a shape.** It answers one question for a shape, ends with yes or no and evidence, and its code is not kept, as `architecture-index-page.md` already says.

### How the gates differ by kind

| Check | Architecture shape | Modelling shape | Development shape |
| --- | --- | --- | --- |
| Readiness check on the shape | Yes | Yes | Yes |
| Full clarity gate on a PLAN | On the decisions and their Confirmations | On the model delta and its validation plan | On `design.md` and `tasks.md`, as today |
| Attack | The engineer who must build on it (the adversarial read already defined) | The domain expert about to review it (already defined) | The plan attacker, as today |
| Proof at the end | Walkthrough | Model validation | Gates and acceptance demo |

### What this buys in efficiency

- **Shorter development shapes.** Decisions and model questions are settled before the shape is written, so its elicitation rounds are about behaviour only.
- **Smaller briefs.** A task cites records; the planner pastes the slices. No builder reads an architecture document.
- **Fewer stops in delivery.** The closing decision round of `epic-planning` already aims for delivery to ask nothing. Declaring protected changes removes the commonest remaining stop: a builder discovering mid-task that the model must change.

## Work packages

Each package is a seed for one Skillery EPIC. Paths are relative to `meaningfy-architecture/skills/` unless a bundle is named.

| MA | Files to change | Change | Done when |
| --- | --- | --- | --- |
| 1 Behaviour in the model | `modelling-conventions/SKILL.md` (a third principle: state where consistency lives) and `references/anti-patterns.md`; `linkml-engineering/references/authoring-mechanics.md` (the annotation vocabulary for aggregate root, value object, invariant, lifecycle, classification); `linkml-engineering/references/generation-and-templates.md` (templates for validator stubs, frozen models, port stubs, the transition function); `conceptual-modelling/SKILL.md` (elicit aggregates and invariants; lift the provisional banner or restate it) | The five model elements, after a spike on generator support for class-level rules | On a sample schema with one aggregate, one invariant and one lifecycle, `make generate-models` produces the port stub, the validator stub with its `INV-` id and the transition function, and `make check-models` passes |
| 2 Constraint ladder and fixtures | `linkml-engineering/SKILL.md` (the ladder in *Rules*); `linkml-engineering/references/quality-gates.md` (the constraint gate, enabled by default); `meaningfy-building` `project-setup` Makefile template (`check-constraints`) | The five rungs; one valid and one invalid instance per constraint, run through every shipped target | A schema whose SHACL and Pydantic disagree on one bound fails `make check-constraints` and names the constraint |
| 3 Versions and breaking changes | `conceptual-modelling/references/ontology-practices.md` (the version rule); `linkml-engineering/references/quality-gates.md` (the schema-diff check); a new script beside the Neo4j generators | The classification of a schema change; the BREAKING mark in the shape | Removing a slot between two versions reports a breaking change and lists the classes affected |
| 4 Architecture records | `architecture/SKILL.md` (records as the deliverable; Enterprise Architect as a view); `architecture/references/architecture-index-page.md` (tables rendered from records); a new `architecture/assets/records-schema/` in LinkML with templates per record type; `business-requirements-to-architecture.md` (the driver as a scenario) | The record types, their identifiers and their schema | A sample record set validates; a record with a dangling reference fails; the index page tables and `.importlinter` render from it |
| 5 Confirmation on every record | `architecture/SKILL.md` (*Rules*: the three strengths); `architecture/assets/ADR_TEMPLATE.md` (the strength and the command); `meaningfy-building` `meaningfy-code-review/SKILL.md` (the `design` lens finding extended from ADRs to all records); `meaningfy-core` `test-strategy/references/architecture.md` | Generated, checked or reviewed on each record; a fitness test per driver with a number | Each driver of a sample project has a test that fails when its threshold constant is tightened beyond what the system does |
| 6 Failure semantics and trust boundaries | `architecture/SKILL.md` (step 3, *Contracts*); `architecture/references/use-cases-cockburn.md` (failure rules move from Blue prose to the contract record, and the use case cites them); a trust boundary record template | Per operation: errors, timeout, retry, idempotency, ordering. Boundaries with the paths they cover | The security-surface line of a stage can be derived from the diff and the boundary records alone |
| 7 The golden thread as a graph | `meaningfy-building` `epic-planning/references/golden-thread.md` (the chain made exact; the provisional note retired); a trace check script in `project-setup`’s quality templates; `spec-stewardship` where the roadmap is kept | Each record and each code element cites its parent; one script reports records with no realisation and code no record claims; the graph is queryable | The queries “which driver has no decision” and “which use case has no service function” return the seeded gaps on a sample project |
| 8 Kinds of shape | `meaningfy-building` `epic-planning/SKILL.md` (kind in step 4; the gate per kind in steps 5 to 8) and `references/plan-shapes.md`; `architecture/SKILL.md` and `conceptual-modelling/SKILL.md` (each names its shape, its exit and its agent); the workflow files of the three skills; `clarity-gate` (the checklist rows per kind) | The general shape, the table of *What each kind adds* and the five rules between kinds | Shaping one sample initiative yields three linked shapes, and each ends on its own proof |
| 9 Shape template | `meaningfy-building` `project-setup/assets/openspec-schema/meaningfy/templates/proposal.md` and `schema.yaml`; `design.md` template (the invariant row gains *Kind* and *Home*, as the coding handover asks) | Three new sections in the shape, all business view: kind, success measure, demo. Three at the top of the PLAN: tier, records touched, protected changes | `openspec validate --strict` rejects a proposal without a kind or with an empty success measure |

### Order

1. **MA 9 and MA 8** first. They change templates and method only, and every later package is delivered as a shape of the right kind.
2. **MA 1 and MA 2** next, after the generator spike. They are what the coding handover’s WP 3 depends on.
3. **MA 4**, then **MA 5 and MA 6**, which add fields to its records.
4. **MA 7** last, since it joins what the others produce.
5. **MA 3** when a model first has a second consumer.

### How the two handovers meet

| This handover | Coding handover | The join |
| --- | --- | --- |
| MA 1 behaviour in the model | WP 3 contracts in code | The model supplies the home and the id of each invariant; the code carries the validator or contract |
| MA 2 constraint gate | WP 8 rules to checks | Both move a rule from a reader to a script |
| MA 4 component inventory | WP 10 assurance profile | The tier is recorded per component |
| MA 5 Confirmation | WP 11 conformance check | The profile check runs each record’s Confirmation |
| MA 6 trust boundaries | The stage loop’s security surface | A lookup replaces a judgement in every stage |
| MA 8 protected changes | WP 2 integrity guard | The shape declares what may change; the guard fails anything else |

### Constraints every package keeps

- Generation stays outside the agent’s path, through `make`.
- A principle is stated once, in `modelling-conventions` or the `cosmic-python` catalogue, and cited elsewhere.
- Each new gate prints only failures, one line each.
- Skill files stay short; detail goes into `references/`.

## Decisions, risks and limits

### Decisions for the owner

- [ ] **Behaviour in the model.** Accept that aggregates, invariants and lifecycles are modelled, not only structure. This widens what an ontologist is asked to elicit.
- [ ] **The source of architecture.** Text records become the source and Enterprise Architect models a view. Confirm, or name the audiences for whom the Enterprise Architect model must stay primary.
- [ ] **A schema for the records.** A LinkML schema for architecture records, rendered to RDF, or plain tables checked by a script. Recommendation: the schema, because it reuses the practice Meaningfy already sells.
- [ ] **The shape kinds.** Architecture, modelling and development, plus a general kind for other work; one kind per shape, with the ride-along rule for small additive changes.
- [ ] **The golden thread.** `golden-thread.md` keeps the chain coarse on purpose until an architecture documentation standard exists. MA 4 to MA 7 are a proposal for that standard; accepting them retires the provisional note.
- [ ] **The provisional banner on `conceptual-modelling`.** It awaits a first engagement. Decide whether the engagements since then lift it.

### Risks

| Risk | Mitigation |
| --- | --- |
| LinkML generators do not render class-level rules into Pydantic or SHACL | The spike that opens MA 1; a custom template renders the stub and the rule stays an annotation |
| The model grows heavy with behaviour and becomes hard for a domain expert to read | Behaviour is added per aggregate and only where an invariant or lifecycle exists; the expert review reads generated diagrams and examples, as today |
| Annotations invented per project drift | One vocabulary of annotations, defined once in `authoring-mechanics.md`, checked by the schema lint |
| Records become a second bureaucracy | The tier decides which records a project needs; a Script project needs none; a record with no counterpart in code is removed |
| Three shape kinds multiply ceremony for small work | The ride-along rule; TINY and SMALL development shapes stay as they are |
| The pinned OpenSpec schema cannot require a new section | A lint script in the quality templates checks the section, as `repo_lint` is planned to do for parents |
| Constraint fixtures double the modelling effort | One valid and one invalid instance per constraint, and the example instances of model validation count towards them |

### Limits of this analysis

- **Read in full:** the skills `conceptual-modelling`, `linkml-engineering`, `modelling-conventions`, `architecture`, `formal-reasoning` and `epic-planning`; the references on ontology practices, authoring mechanics, generation and templates, quality gates, OWL and SHACL completeness, deriving LinkML, drivers, use cases and the index page; the ADR template; the proposal, design and tasks templates; the golden-thread and plan-shapes references; the modelling, shaping and architecture matrices of `test-strategy`.
- **Not read:** the workflow files, the diagram checklists, the terminology and naming references, the OpenSpec `schema.yaml`, the Neo4j generator scripts, `spec-stewardship` and `decision-package`.
- **Not verified:** the behaviour of LinkML generators on class-level rules and annotations. Every statement about generated behaviour is a proposal until the spike of MA 1 confirms it.
- **Not run:** nothing in this handover was executed against a repository.

### Sources

- The coding handover: [Skillery coding toolkit: contracts and verification for agentic development](https://claude.ai/artifact/7CqyeucuKbnssmRKA1iEoA), with its own source list.
- Cited by the skills themselves and relied on here through them: the [LinkML metamodel specification](https://linkml.io/linkml-model/1.11.x/docs/specification/03schemas/), the [model2owl checkers](https://docs.ted.europa.eu/M2O/latest/checkers/model2owl-checkers.html), and Cockburn, *Writing Effective Use Cases*.
- For aggregates, invariants and behavioural subtyping, the literature section of the coding handover.
