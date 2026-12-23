# engagement-model Specification

## Purpose
Meaningfy's commercial engagement model: no gate before a client's first paid purchase, a
calendar-boxed Proof of Value with safeguards, build work scoped against Semantic Layer building
blocks, repeat business as a plain fact, and commercial facts kept apart from coaching knowledge.

## Requirements

### Requirement: A client's first paid purchase has no gate
The engagement model SHALL offer two first paid purchases after presale: Discovery & Onboarding
(sold in the stages and depths the package document in hand states) and direct-to-build. A client
SHALL be able to buy a build contract directly, without first completing Discovery & Onboarding;
direct-to-build's precondition SHALL be an input condition (requirements/use-case elicitation done at
the start of the build contract), not a gate.

#### Scenario: A client wants to buy a build contract directly
- **WHEN** a client already knows what they want and asks for a build contract without having bought
  Discovery & Onboarding
- **THEN** the model permits selling the build contract directly, with the use-case elicitation done
  at the start of that contract

#### Scenario: A gate is found requiring Discovery & Onboarding before build
- **WHEN** a document states that a build engagement is valid only once Discovery & Onboarding is
  complete
- **THEN** the document is out of conformance with this requirement and the gate MUST be removed

### Requirement: A fixed-frame stage has a safeguards mechanism
A stage that a package sells at a fixed price and duration SHALL carry a safeguards mechanism:
when agreed outcomes cannot be reached in the agreed duration for reasons outside Meaningfy's
control, Meaningfy SHALL signal it and propose one of three options: a scope reduction, a short
extension, or a formal stop with partial delivery. A silent overrun SHALL NOT be an option. The
stage's name, duration and price basis SHALL come from the package document.

#### Scenario: The Proof of Value risks running past its agreed duration
- **WHEN** stakeholder unavailability, information access problems, late decision-makers, or a
  reorganisation puts the agreed outcomes of a fixed-frame stage, such as one package's Proof of
  Value, at risk within the duration its package states
- **THEN** Meaningfy signals this explicitly to the client and proposes one of scope reduction, a
  short extension, or a formal stop with partial delivery

#### Scenario: A document anchors the Proof of Value to a man-day or rate-card estimate
- **WHEN** a document derives a fixed-frame stage's price from man-days or a rate card while its
  package states another pricing basis
- **THEN** the document is out of conformance; the package's pricing basis wins (DEC-14)

### Requirement: Build work is scoped against composable Semantic Layer building blocks
The engagement model SHALL describe build work as Semantic Layer adoption, decomposed into six
building blocks — modelling/ontology, software development, data mappings & integration,
analytics/BI connections, agentic framework development, and training & capability building. A
commercial project SHALL be able to scope against one block, several, or the whole Semantic Layer;
no block SHALL require another to be bought first.

#### Scenario: A client wants to buy only the training block
- **WHEN** a client requests only training & capability building
- **THEN** the model permits selling that block on its own

#### Scenario: A document presents the blocks as fixed contract types in a set order
- **WHEN** a document numbers the building blocks as sequential phases or requires one before another
- **THEN** the document is out of conformance — the blocks are composable and carry no implied order

### Requirement: Repeat business is a plain fact, not a labelled phase
A client who has closed two or more contracts SHALL be described as a repeat client, stated as a
plain fact rather than as a capitalised status label (e.g., "Partner") or as a numbered phase (e.g.,
"P3"). Sales/Presales SHALL lead the repeat-client relationship, drawing on
`executive-communication` for client-facing messaging.

#### Scenario: A client closes their second contract
- **WHEN** a client closes a second contract with Meaningfy
- **THEN** the client is described as a repeat client and Sales/Presales leads that relationship — no
  status is awarded, recorded, or expires

#### Scenario: A document reintroduces the "Partner" label or a P3 phase
- **WHEN** a document uses a capitalised "Partner" label or numbers repeat business as a phase
- **THEN** the document is out of conformance with this requirement and MUST state the plain fact
  instead

### Requirement: Commercial facts and coaching knowledge live in separate coach references
`skills/semantic-consulting-coach/references/engagement-lifecycle.md` SHALL state the general
commercial rules; a package's stages, durations, prices and terms SHALL live only in its package
document. `engagement-model.md` in the same folder SHALL carry only reusable coaching knowledge
and SHALL cite `engagement-lifecycle.md` for general rules rather than restating them.

#### Scenario: The general rules are complete
- **WHEN** `engagement-lifecycle.md` is read
- **THEN** it states the free/paid line, the separate execution engagement, direct-to-build without a gate, the safeguards mechanism, the building blocks and the repeat-client rule

#### Scenario: The coaching reference holds coaching only
- **WHEN** `engagement-model.md` is read
- **THEN** it holds the client cognitive states, the state-2 signals, the boundary-holding technique and the engagement-design questions

#### Scenario: The coaching reference states a commercial fact directly
- **WHEN** `engagement-model.md` states a general rule without citing `engagement-lifecycle.md`, or
  states a package fact
- **THEN** the file is out of conformance and MUST cite the owning reference or the package
  document instead

#### Scenario: A commercial fact exists only in the coaching reference
- **WHEN** a general commercial rule appears in `engagement-model.md` but not in
  `engagement-lifecycle.md`
- **THEN** the rule MUST be added to `engagement-lifecycle.md` and `engagement-model.md` updated to
  cite it
