# modelling-conventions Specification

## Purpose

Define the `modelling-conventions` skill: the shared, representation-agnostic modelling-craft layer in
`meaningfy-architecture` reused by the modelling skills the way `cosmic-python` is reused by the build
skills. Governs what the catalogue SHALL ship for generic naming discipline, modelling anti-patterns, and
editor-guiding guardrails — including the two load-bearing principles (attributes decoupled into reusable
first-class properties; everything identified by a stable URI, implicit by default) — and the rule that
representation-specific mechanics stay with the consuming skill.

## Requirements

### Requirement: modelling-conventions is the shared modelling-craft layer

The catalogue SHALL provide a `modelling-conventions` skill in the `meaningfy-architecture` bundle that
owns representation-agnostic modelling best-practice: naming discipline, anti-patterns, and the
editor-guiding guardrails a modeller follows while working. It SHALL be authored as a reuse layer —
declared as a `related_skills` dependency by `conceptual-modelling` and `linkml-engineering` — in the
same way `cosmic-python` is reused by the build skills.

#### Scenario: A modelling skill needs generic conventions

- **WHEN** `conceptual-modelling` or `linkml-engineering` needs naming, anti-pattern, or guardrail
  guidance
- **THEN** it references `modelling-conventions` and does not restate that guidance inline

### Requirement: modelling-conventions holds no representation-specific mechanics

It SHALL NOT contain representation-specific
mechanics (LinkML syntax, UML profiles, OWL axioms); those belong to the consuming skills.

#### Scenario: Representation-specific detail is proposed for the shared skill

- **WHEN** LinkML-, UML-, or OWL-specific mechanics are proposed for `modelling-conventions`
- **THEN** the boundary rejects them and routes them to the consuming skill that owns that
  representation

### Requirement: Attributes are decoupled into reusable properties

The skill SHALL state, as a load-bearing generic principle, that attributes are decoupled from classes
and modelled as reusable, first-class properties, rather than redefined per class. It SHALL present this
as representation-agnostic (a property is a citeable concept), leaving the concrete mechanism (e.g.
LinkML top-level `slots:`) to the consuming skill.

#### Scenario: The same attribute recurs on several classes

- **WHEN** an attribute of the same meaning appears on more than one class
- **THEN** the principle models it once as a reusable property that classes reference

### Requirement: Everything is identified, as implicitly as possible

The skill SHALL state that every modelled element carries a stable identifier (a URI), minted at
authoring time and kept implicit by default — made explicit only when a specific value is required — so
that formal/semantic artefacts can be generated naturally. It SHALL keep this a principle and delegate
the representation-specific identifier mechanics to the consuming skills.

#### Scenario: A new class or property is introduced

- **WHEN** a class or property is added to a model
- **THEN** the convention ensures it is identifiable by a stable URI without requiring an explicit URI
  literal unless one is needed

### Requirement: Single-source shipping

The skill SHALL ship to Claude Code from its single source in `skills/` (installed from there, with
no committed per-CLI copy), and its body SHALL stay CLI-agnostic.

#### Scenario: The catalogue is validated

- **WHEN** `make validate` runs over the change
- **THEN** `modelling-conventions` resolves under `meaningfy-architecture` in `bundles.yaml`, the
  bundle renderings are in sync, and the body-agnosticism gate passes

### Requirement: State where consistency lives
`modelling-conventions` SHALL state, as a representation-agnostic principle, that a model says
where consistency lives: each aggregate has one root that owns its invariants, a value object has
no identity of its own, and an invariant across two aggregates is not a model rule. It SHALL name
no annotation syntax and no rung of the constraint ladder, which `linkml-engineering` owns.

#### Scenario: The principle has one home
- **WHEN** the skills under `skills/` are searched for "where consistency lives"
- **THEN** only `modelling-conventions/SKILL.md` states it

### Requirement: The elicit step asks where consistency lives
`conceptual-modelling`'s elicit step SHALL ask the developer for the aggregates, their roots and
value objects, and each aggregate's invariants with an example that holds and one that breaks,
citing this principle rather than restating it (`model-behaviour` DEC-2, DEC-6).

#### Scenario: Modelling an ordering domain
- **WHEN** an agent models `Order`, `OrderLine`, `Address` and `Customer` with the developer
- **THEN** it asks which class is the aggregate root, treats `Address` as a value object, and asks for at least one invariant with an example that holds and one that breaks
