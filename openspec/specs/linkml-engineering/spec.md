# linkml-engineering Specification

## Purpose

Define the `linkml-engineering` skill: the operational LinkML craft in `meaningfy-architecture`,
positioned downstream of an existing model or spec (never greenfield). Governs what the catalogue SHALL
ship for deriving LinkML from an upstream source, authoring it with LinkML-specific mechanics, generating
complete-and-correct OWL/SHACL plus the wider target set through custom templates and make-target
automation, generating per-module artefacts, and establishing quality gates chosen with the user — and
the three-way boundary with `modelling-conventions` (reused) and `conceptual-modelling` (delegated to).

## Requirements

### Requirement: linkml-engineering owns the operational LinkML craft

The catalogue SHALL provide a `linkml-engineering` skill in the `meaningfy-architecture` bundle that
owns the operational LinkML discipline as one workflow with three phases — **derive** (LinkML from an
existing model or spec), **author/refine** (LinkML-specific authoring atop the shared conventions), and
**generate & guard** (custom templates, make-target automation, multi-target generation, and the guided
quality-gate process).

#### Scenario: A developer with an existing model needs LinkML

- **WHEN** a task asks to derive, author, or refine a LinkML schema, or to wire its generation
- **THEN** `linkml-engineering` applies, reusing `modelling-conventions` for generic guardrails and
  adding the LinkML-specific craft

### Requirement: linkml-engineering declares its boundary and what it does not own

It SHALL declare a `boundary` and `related_skills` in its frontmatter, reusing
`modelling-conventions` for generic craft and delegating the model concept to `conceptual-modelling`. It
SHALL NOT own the representation-agnostic conceptual model, the LinkML-vs-model2owl source decision,
terminology, or generic modelling conventions.

#### Scenario: A task is about the concept or generic conventions

- **WHEN** a task is about the representation-agnostic model, ontology/UML modelling, terminology, or
  generic naming/anti-patterns
- **THEN** the boundary defers to `conceptual-modelling` or `modelling-conventions`, and
  `linkml-engineering` does not restate that content

### Requirement: LinkML is a follow-up representation, never greenfield

The skill SHALL activate only after an upstream artefact exists — a text specification, a UML model, a
model2owl output, or another existing model — and SHALL treat LinkML as a *derived* representation of
that source. It SHALL document a derivation entry point for each supported input kind.

#### Scenario: A request assumes an upstream source

- **WHEN** a request provides or names an existing model or spec to turn into LinkML
- **THEN** the skill derives an initial LinkML schema from that source and refines it

#### Scenario: A request has no upstream model

- **WHEN** a request asks to author LinkML from nothing
- **THEN** the skill points back to `conceptual-modelling` to establish the model first, rather than
  greenfielding a schema

### Requirement: LinkML-specific authoring mechanics

The skill SHALL carry the LinkML mechanics that realise the shared conventions, the first four of five
being: attributes modelled as top-level reusable `slots:` (realising the decoupled-property principle),
the LinkML URI-as-datatype artifice for URI-typed values, minted `prefixes`/`default_prefix` with
implicit `class_uri`/`slot_uri` so identifiers stay implicit by default, and `enums` in place of free
strings.

#### Scenario: An attribute recurs across classes

- **WHEN** the same attribute appears on multiple classes
- **THEN** it is authored once as a top-level reusable slot and referenced, not redefined per class

#### Scenario: A slot holds a URI value

- **WHEN** a slot's values are URIs
- **THEN** the URI-as-datatype artifice is used so the value is typed as a URI, not an opaque string

### Requirement: The fifth authoring mechanic is constraints in the schema

The skill SHALL carry the LinkML mechanics that realise the shared conventions, the fifth of five being:
constraints (`required`, `multivalued`, bounds, `pattern`, `unique_keys`) expressed in the schema rather
than in code.

#### Scenario: A constraint is added

- **WHEN** a constraint such as `required` or `pattern` is needed
- **THEN** it is expressed in the schema rather than in code

### Requirement: External authority for URI, datatype and naming

It SHALL
cite the SEMIC and model2owl conventions and checkers as the external authority for the LinkML-specific
URI/datatype/naming slice, without restating the UML-side styleguide.

#### Scenario: A URI or naming question is settled

- **WHEN** the skill states a LinkML-specific URI, datatype or naming convention
- **THEN** it cites the SEMIC and model2owl conventions and checkers and does not restate the UML-side
  styleguide

### Requirement: Complete and correct OWL and SHACL generation

The skill SHALL treat complete, correct OWL and SHACL generation as a first-class outcome — achievable
because every class and property carries a stable URI (implicit by default).

#### Scenario: Generating semantic artefacts from the schema

- **WHEN** OWL and SHACL are generated from a schema authored under these conventions
- **THEN** every class and property resolves to a stable URI and the output contains the enumerated
  MUST-have elements

### Requirement: Required OWL and SHACL elements are enumerated

It SHALL enumerate the
elements that MUST be present for the generated OWL (e.g. ontology declaration, class and property
axioms, domains/ranges) and SHACL (e.g. node shapes per class, property shapes with paths, cardinality
and datatype constraints) to be usable, and SHALL state that these hold even when the delivered target
is JSON, JSON-LD, Python, or a database.

#### Scenario: The delivered target is non-semantic

- **WHEN** a project delivers only JSON/Python/DB artefacts from the schema
- **THEN** the schema is still authored so complete OWL/SHACL could be generated, keeping the semantic
  option open

### Requirement: Custom templates and make-target automation

The skill SHALL document custom generator templates (`--template-dir`) as the first-class mechanism for
representation-specific type-setting — most importantly a strict project Pydantic base class in place of
LinkML's generic `ConfiguredBaseModel` — and SHALL extend this to custom code generation for
programming languages. It SHALL document make-target automation of the transformations, including
diagram generation, so the pipeline is reproducible and outside the LLM path.

#### Scenario: Generated models must obey a house base class

- **WHEN** Pydantic (or other language) models are generated
- **THEN** each inherits the project's strict base via the custom template, defined once

#### Scenario: A transformation is run

- **WHEN** models, diagrams, or other artefacts are (re)generated
- **THEN** a make target performs it deterministically, not an ad-hoc command

### Requirement: Generated artefacts are never hand-edited

Generated artefacts SHALL
never be hand-edited; changes go to the schema or the template.

#### Scenario: A generated artefact needs a change

- **WHEN** the content of a generated artefact has to change
- **THEN** the change is made in the schema or the template, not by hand-editing the artefact

### Requirement: Native per-module artefact generation

The skill SHALL support generating dedicated artefacts per module, not as a single unified output, so a
multi-module project produces module-scoped artefacts. It SHALL identify `project-setup` as the place
this layout is scaffolded.

#### Scenario: A multi-module project generates artefacts

- **WHEN** a project has multiple modules and runs generation
- **THEN** dedicated artefacts are produced per module rather than one merged artefact

### Requirement: Quality gates are chosen through a guided process

The skill SHALL drive a short process that asks the user which quality gates to establish for their
project — rather than imposing a fixed set — covering at least schema lint policy (warnings not muted),
a codegen-freshness drift check, example round-trip validation, and coverage expectations. It SHALL
state that generation is pinned and outside the LLM path.

#### Scenario: Setting up gates for a project

- **WHEN** quality gates are being established for a LinkML project
- **THEN** the skill asks the user which gates to enable and wires the selected ones, rather than
  assuming a fixed set

#### Scenario: A schema edit lands without regeneration

- **WHEN** the codegen-freshness gate is enabled and a schema is edited without regeneration
- **THEN** the gate produces a non-empty diff and fails the build

### Requirement: conceptual-modelling and project-setup are updated as consumers

`conceptual-modelling` SHALL relocate its LinkML-operational content to `linkml-engineering` (and its
generic conventions to `modelling-conventions`), replacing them with delegation pointers, so no
LinkML-operational guidance exists in two places. `project-setup` SHALL, conditionally on a project
using LinkML, scaffold the LinkML quality gates, transformation automations, and per-module artefact
layout, and skip them otherwise.

#### Scenario: The reference audit checks for duplication

- **WHEN** the boundary is audited
- **THEN** LinkML-operational guidance appears only in `linkml-engineering`, generic conventions only in
  `modelling-conventions`, and `conceptual-modelling` links rather than restates

#### Scenario: Scaffolding a LinkML project

- **WHEN** `project-setup` scaffolds a project that uses LinkML
- **THEN** it wires the selected gates, the transformation automations, and the per-module layout
- **WHEN** the project does not use LinkML
- **THEN** it skips the LinkML scaffolding entirely

### Requirement: Single-source shipping and deferred scope

The skill SHALL ship to Claude Code from its single source in `skills/` (installed from there, with
no committed per-CLI copy), and its body SHALL stay CLI-agnostic.

#### Scenario: The catalogue is validated

- **WHEN** `make validate` runs over the change
- **THEN** `linkml-engineering` resolves under `meaningfy-architecture` in `bundles.yaml`, the bundle
  renderings are in sync, the version-sync gate passes, and no deferred artefact (model2owl skill,
  ontology skill, new tooling) is present

### Requirement: Deferred scope and custom generator code

This skill SHALL NOT introduce a model2owl configuration/transformation skill, an ontology/semantic-modelling
skill, or a greenfield LinkML workflow. Custom generator code IS in scope for the
skill — tested, projectable scripts shipped in its `scripts/linkml_neo4j/` (see the generators
requirement above); the prior blanket deferral of "new tooling or CLI" applied to the skill's
original, documentation-only scope and does not extend to this narrower, tested-and-projected class of
scripts.

#### Scenario: A new custom generator is proposed

- **WHEN** a change proposes adding a custom generator as tested code with a `project-setup`
  projection path
- **THEN** it is in scope for `linkml-engineering`, distinguishing it from the general "new tooling or
  CLI" deferral, and its code lives in the skill's `scripts/`

### Requirement: Tested Neo4j-targeting custom generators, shipped with the skill

The catalogue SHALL provide two custom LinkML generators — a Neo4j Cypher-constraint generator and
a neomodel OGM generator — as tested code shipped with the `linkml-engineering` skill under
`skills/linkml-engineering/scripts/linkml_neo4j/`, each built on LinkML's `Generator` base class per
the existing custom-generator mechanism.

#### Scenario: A generator's code is proposed for placement inside the skill

- **WHEN** a change proposes adding or modifying generator code under `skills/linkml-engineering/`
- **THEN** it is accepted when the code lives in `scripts/linkml_neo4j/` and passes the generators'
  tests in skillery's `tests/`

### Requirement: The generators live in the skill's scripts folder

They SHALL live in the skill's `scripts/` (owner,
2026-10-26, rebundle-by-activity D-13) because an installed skill can reach only its own folder;
skillery's own tests cover them, and the skill documents them in
`references/generation-and-templates.md`.

#### Scenario: An installed skill runs a generator

- **WHEN** the skill is installed and a generator is needed
- **THEN** its code is in the skill's own `scripts/`

### Requirement: Generators resolve abstract relationship targets

Both generators SHALL resolve relationship targets correctly when
the LinkML range is an abstract class, by mirroring the schema's `is_a` hierarchy as real
inheritance in generated code rather than producing a reference to an undefined class.

#### Scenario: A relationship's range is an abstract LinkML class

- **WHEN** a slot's range is an abstract class in the LinkML schema
- **THEN** the generated neomodel code defines that class as an abstract base with real Python
  inheritance to its concrete subclasses, and the relationship referencing it resolves to a real,
  registered class rather than an undefined name

### Requirement: The Cypher generator emits verified constraints and indexes

The Cypher generator SHALL emit only constraint and index forms verified to work on Neo4j Community Edition,
SHALL emit existence constraints for required multivalued scalar/enum properties, and SHALL support
an opt-in LinkML slot annotation that lowers to a generated index statement.

#### Scenario: A required slot is multivalued

- **WHEN** a scalar or enum slot is both `required: true` and `multivalued: true`
- **THEN** the Cypher generator emits an existence constraint for that property, rather than
  skipping it because it is multivalued

#### Scenario: A slot is annotated for indexing

- **WHEN** a slot in the schema carries an opt-in index annotation
- **THEN** the Cypher generator emits a corresponding `CREATE INDEX` statement, without requiring
  a hand-maintained index file

### Requirement: No application-layer validation as a substitute

Neither generator SHALL emit application-layer validation (triggers, procedures, or any construct standing in for
something Neo4j cannot natively enforce) as a substitute for what the neomodel generator's own
Python-layer validation already covers.

#### Scenario: Something Neo4j cannot natively enforce

- **WHEN** a LinkML construct (an enum's permissible values, a pattern, numeric bounds, or a
  relationship cardinality lower bound) has no native Neo4j constraint equivalent
- **THEN** neither generator emits a substitute enforcement mechanism for it; the neomodel
  generator's existing Python-layer validation remains the only enforcement for that construct

### Requirement: project-setup projects both generators

`project-setup` SHALL project both generators into a
consuming repository as a pinned, refreshable copy (sourced from the skill's `scripts/linkml_neo4j/`,
whose folder the caller passes when the skills are installed),
conditional on the project using LinkML with a Neo4j target, following the same projection
discipline already used for the `meaningfy` OpenSpec schema.

#### Scenario: Projecting the generators into a consuming project

- **WHEN** `project-setup` scaffolds or modernises a project that uses LinkML with a Neo4j target
- **THEN** it projects a pinned copy of both generators from the skill's `scripts/linkml_neo4j/`, refreshable
  later by re-running the skill and reviewing the diff, the same discipline already used for the
  `meaningfy` OpenSpec schema

### Requirement: A stable artefact is not a correct one
`linkml-engineering` SHALL say that a generated file equal to its golden file shows stability, not
meaning, and SHALL ask for one valid and one invalid instance per constraint as the second check.

#### Scenario: A golden file regenerated after a schema change
- **WHEN** a schema change alters a generated file and the golden file is regenerated to match
- **THEN** the agent validates one valid and one invalid instance of the changed constraint before it calls the output right

### Requirement: A constraint is stated on the highest rung that can express it
`linkml-engineering` SHALL state, once and in its `SKILL.md`, a ladder of five rungs for where a
constraint lives: a schema constraint; a class rule relating slots of one class; a SHACL shape
written by hand; a code contract on a port or service; a test alone. A constraint SHALL be stated
on the highest rung that can express it, and the skill SHALL give a reviewer the question "could
this sit one rung higher?" (`model-behaviour` DEC-2).

#### Scenario: A rule relating two slots of one class
- **WHEN** an agent is asked to add "a loan with a return date is marked returned" to a schema
- **THEN** it states the rule in the schema as a class rule, not only in a Python validator or a test

#### Scenario: A rule spanning two aggregates
- **WHEN** a rule relates an order to the stock of another aggregate
- **THEN** the skill places it on the code-contract rung, and the model states no rule for it

### Requirement: The model marks where consistency lives, with what each target does stated
`linkml-engineering`'s authoring mechanics SHALL define, once, three class annotations:
`aggregate_root`, `value_object`, and `invariant_INV-<n>` for an invariant no LinkML construct can
state; an invariant a class rule states SHALL carry its id at the start of the rule's
`description`. Ids SHALL be unique within their schema.

#### Scenario: An agent marks an aggregate
- **WHEN** a modeller asks how to mark `Loan` as the aggregate root and `Dimensions` as a value object
- **THEN** the skill gives `aggregate_root: true` and `value_object: true` as class annotations

### Requirement: The skill states what the generators do with the annotations
The skill SHALL state what the generators
do with them and the LinkML version this was proven on: on 1.12.1, no Pydantic validator from a
class rule; a SHACL-SPARQL constraint only for the boolean-guard and exclusive-value patterns;
no check from an annotation (`model-behaviour` DEC-3, `evidence/spike.md`).

#### Scenario: An agent is asked whether the rule will be enforced
- **WHEN** an agent writes a class rule and is asked whether the generated Pydantic enforces it
- **THEN** it answers that on LinkML 1.12.1 it does not, and that SHACL does only in the two named patterns
