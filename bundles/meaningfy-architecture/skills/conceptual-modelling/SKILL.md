---
name: conceptual-modelling
description: "Build a living conceptual model of a product project's domain and choose its source. Use to model the domain or manage terminology. Trigger on 'model the domain', 'conceptual data model'. LinkML craft is linkml-engineering."
license: Apache 2.0
metadata:
  purpose: modelling
  area: coding
  subject: modelling
  type: methodology
  stage: design
  maturity: stable
---

# Conceptual Modelling

> **Provisional pending the first-engagement gate.** This skill's consulting-facing depth will be
> refined after the first real engagement that builds a domain model; treat the wiring as the floor.

The conceptual model is the single, living definition of the domain: entities, attributes,
relationships and their meaning. Left alone, an agent writes the domain straight into code, contracts
and docs in parallel, and they drift; here the model is the source and every artefact is generated
from it, outside the LLM path. Only product (programming) projects need it; a documentation-only repo scaffolds none.

## Quick Start

**Input:** "model the tendering domain for the new procurement service".

1. Elicit `Tender`, `Lot` and `Bid` with the developer, each defined; `Lot` is part of a `Tender`.
2. Decide the source with the team: they model in UML, so model2owl first, then the LinkML
   generators; record the decision.
3. Put the model in `architecture/model/` and run `make generate-models`.
4. Validate: instances from two real tenders, the question "which lots belong to tender t1?" with
   its agreed answer, and a domain expert's review in `evidence/`.

## Workflow

The navigator mod tracks these phases from
[`assets/workflows/modelling.workflow.json`](assets/workflows/modelling.workflow.json).

1. **Elicit** each concept with a definition for a domain reader; the developer confirms it. In
   `product-discovery` the model may instead be drafted from the narrative and corrected on its
   diagram; it stays a draft until the developer confirms its definitions. Ask for
   the aggregates, their roots, value objects and invariants (an example that holds, one that
   breaks), as `modelling-conventions` rule 3 and `linkml-engineering`'s authoring mechanics state.
2. **Model** in the chosen source, applying `modelling-conventions`; the source decision is recorded.
   External skills help here; `skill-orchestration` names them and the Meaningfy rule that wins.
3. **Generate** through `make generate-models` (the craft is `linkml-engineering`'s).
   One adversarial read (`adversarial-reader`, as the domain expert reviewing) at the exit of `generate`, on the model and its artefacts, against the criteria of `model` and `generate`; inputs: the recorded source choice, the saved generation output, the saved `git diff --stat`, the expected modules (`guardrails` `references/adversarial-reader.md` §7).
4. **Validate**, as below.

### Model validation

Validation checks that the model means what the domain means. The modeller prepares it; the domain
expert and the developer decide. It runs when the model changes; in a delivery it is `epic-delivery`'s.

1. **Example instances.** For each aggregate, instances taken from real cases, written as data of the model's classes.
2. **Competency questions.** The domain questions the model must answer, each written as a query
   over the example instances with its expected answer. How to run them as exact tests is
   `formal-reasoning`'s.
3. **Domain-expert review.** A person who knows the domain reads the diagrams and examples and
   confirms each class and property means what the domain means.
4. **Kinds of thing, on offer.** For a LinkML model, when it matters what kind of thing each class
   is, or a class's nature is disputed, offer to classify the classes with `concept-classification`.
   Its result is a question to the modeller, never a verdict.

Once validated, the instances and questions are kept as tests; the review's record goes to
`evidence/`.

## Rules

**Where the model lives: pick the mode explicitly.**
- In-project `architecture/model/` (the default `project-setup` scaffolds), for a model one product owns;
  `make generate-models` writes the artefacts into `architecture/model/generated/`.
- Its own repository, imported as a dependency (a published LinkML package or a versioned library of
  generated artefacts), for a model shared across repos; each consumer regenerates from the pinned
  version, and downstream code and specs cite the model's entity IDs across repos (the golden thread's
  cross-repo rung, `epic-planning`'s).

**The source is an explicit decision, never silently defaulted.** LinkML is the wired default;
model2owl first when the team models in UML (it generates the LinkML that drives the other
generators, a prerequisite stage, not an alternative); other OWL-first tooling as a named pattern. No source-adapter abstraction (YAGNI). Read `references/ontology-practices.md` when
deciding the source, namespace, modules or vocabularies a model aligns to: it holds the
source-decision table and the ontology policy.

**In UML, a controlled list is linked by a dependency.** Draw it from the class to the enumeration, with the property as its target role name, never an attribute typed by the enumeration (SEMIC style guide). Only when the model leaves the list open on purpose, use an attribute typed `Code` or `skos:Concept`.

**Generation is deterministic.** This skill owns that the model becomes artefacts by a reproducible,
CI-checked toolchain; the LinkML authoring, generators, templates and gates are `linkml-engineering`'s. The model owns the contract: the generated Pydantic and JSON Schema are the
contract, and a service's `entrypoints/api` consumes it, never redefines the domain.

**The modelling shape.** A shape of kind `modelling` (`epic-planning`) changes the model so it answers the domain's questions. Its PLAN states the competency questions and who agreed their answers, the source texts and vocabularies, the aggregates in scope and the consumers a breaking change would reach; it produces the model change, regenerated artefacts, example instances and question tests, never hand-written code. Done when `make generate-models` is clean, the questions give the agreed answers and the domain expert's review is in `evidence/`; the domain expert validates it; `conceptual-modeller` runs it.

**Diagrams beside the model.** Generate or keep Mermaid (and other) diagrams from or beside the
model; architecture's C4 and UML diagrams consume the same concepts, but the model is the source of
truth. Once the model is LinkML, the diagrams shown for inspection and in the docs are generated
from it, never hand-drawn. A model change updates the architecture docs (model page, glossary, ADRs)
in the same change.

**The model is the glossary.** Every class is a term with a definition, and OpenSpec specs reference
model classes as ubiquitous language. Read `references/terminology-management.md` when defining,
disambiguating or renaming a term, or when a spec uses an unmodelled term: it holds the definition
and ubiquitous-language rules.

## Before you hand over

| Question | If not | Action |
|---|---|---|
| Does every class and property have a definition the developer confirmed? | the elicit phase is not done; a model drafted in `product-discovery` is still a draft | confirm with the developer |
| Is the source decision recorded? | the source was defaulted | decide with the team, record it |
| Does `make generate-models` exit cleanly, the diff only where expected? | the model does not generate | fix the model, not the output |
| Do example instances and competency questions with agreed answers exist? | the model is unvalidated | write them |
| Is the domain expert's review in `evidence/`? | meaning is unconfirmed | get the review |

## Boundary & Related Skills

**Owns:** the living conceptual model; conceptual data modelling in UML; the concept-level ontology
policy (stable-IRI policy, modularity, which vocabularies to reuse); the model-source decision
(LinkML-direct or model2owl-first); terminology, definitions and glossary management; model
validation.

**Reuses:** the representation-agnostic craft (reusable-property and URI-everywhere principles,
naming, anti-patterns, guardrails) from `modelling-conventions`, never restated here.

**Delegates:**
- the LinkML craft (authoring, generation, templates, quality gates, per-module output) →
  `linkml-engineering`;
- system and solution architecture (C4, ADRs, which contracts exist) → `architecture`;
- competency-question tests and exact reasoning over the model's facts → `formal-reasoning`;
- normative requirements → the OpenSpec specs (`openspec/specs/`): model classes are the ubiquitous
  language specs reference, specs state the rules.

**Related:** `cosmic-python`, `epic-delivery`.

Answers `VAL, ADQ` in `test-strategy`'s matrix (`references/modelling.md`).
