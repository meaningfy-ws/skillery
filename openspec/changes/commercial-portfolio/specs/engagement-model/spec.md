## RENAMED Requirements

- FROM: `### Requirement: The Proof of Value is a calendar-boxed fixed frame with a safeguards mechanism`
- TO: `### Requirement: A fixed-frame stage has a safeguards mechanism`

## MODIFIED Requirements

### Requirement: A fixed-frame stage has a safeguards mechanism
A stage that a package sells at a fixed price and duration SHALL carry a safeguards mechanism:
when agreed outcomes cannot reasonably be reached within the agreed duration for reasons outside
Meaningfy's control, Meaningfy SHALL signal this explicitly and propose one of exactly three
options — a scope reduction, a short extension, or a formal stop with partial delivery. A silent
overrun SHALL NOT be an available outcome. The stage's name, duration and price basis SHALL come
from the package document, not from the general rules.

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

### Requirement: Commercial facts and coaching knowledge live in separate coach references
`skills/semantic-consulting-coach/references/engagement-lifecycle.md` SHALL state the general
commercial rules (the free/paid line, the separate execution engagement, direct-to-build without a
gate, the safeguards mechanism, the building blocks, the repeat-client rule). A package's stages,
durations, prices and terms SHALL live only in its package document.
`skills/semantic-consulting-coach/references/engagement-model.md` SHALL carry only reusable
coaching knowledge (the client cognitive states, state-2 signals, boundary-holding technique, and
engagement-design questions) and SHALL cite `engagement-lifecycle.md` for general rules rather than
restating them.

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
