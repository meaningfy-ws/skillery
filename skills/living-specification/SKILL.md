---
name: living-specification
description: 'Use when deciding where a fact of a project lives and how it becomes true: one source the owner reads, one home per kind of fact, draft, planned and present, reading back what an agent derived, and the fit test of a new requirement. Not for archiving (spec-stewardship) or writing the EPIC (epic-planning).'
license: Apache 2.0
metadata:
  purpose: modelling
  area: coding
  subject: spec-driven
  type: methodology
  stage: design
  maturity: experimental
---

# Living Specification

Corrects two mistakes: a fact written in three places that drift apart, and an agent-derived
artefact treated as true before its owner has read it.

## Quick Start

"Customers may give a nickname", a SMALL shape. Consulted: DR-1 to DR-3, ADR-0001 to ADR-0004, the
L2 view, the `customer` schema. Questions 1 and 2 are no, question 3 is yes.

1. In `inputs/qa.md`: `fit: 3 · development, ride-along · consulted: DR-1..3, ADR-0001..0004, L2, customer`.
2. Under What Changes in `proposal.md`: `` `schema.yaml`: ride-along, optional `nickname` slot of `Customer` ``.

An architect derives UC-W1 to UC-W3 from the owner's story. No PLAN cites them before
`read-back: UC-W1, UC-W2, UC-W3 · the owner · 2026-12-21` is in the deriving change's `inputs/qa.md`.

## Rules

### One source

What the owner reads is the truth. A file nobody reads is a pointer or is generated. Cite, never
restate.

### Homes today

| Kind of fact | Home | Owner |
|---|---|---|
| Required behaviour as use cases, each named by a `use-cases.csv` row; OpenSpec reads them through `openspec/specs/` | `architecture/use-cases/` | `architecture` |
| Required behaviour as SHALL statements and scenarios that no row names as a use case | `openspec/specs/` | `spec-stewardship` |
| Stakeholders, drivers, ADRs, contracts, components, nodes, screens, standing risks, debts and threats, cross-cutting rules: the record tables, `make check-records`; C4 views | the architecture records | `architecture` |
| Terms, the model's invariants | the model | `conceptual-modelling` |
| Work in flight | `openspec/changes/` | `epic-planning` |
| A change's risks (`RISK-n`) and invariants | the PLAN | `epic-planning` |
| Orientation | `openspec/config.yaml` `context:`; a memory file is a pointer index | `spec-stewardship`, `project-setup` |

Say only what is true today; a later EPIC may move a home.

Which artefact is a source, who reads it back and what checks it: the registry `artefacts.csv` that
`project-setup` scaffolds.

### The four lifetimes

- **Story**: `inputs/`, kept, never the truth.
- **Shape**: `proposal.md`, one cycle.
- **Change**: `changes/<id>/`, until archived.
- **Source**: permanent.

### Statuses

A statement is one of draft, planned or present. Draft: derived, not read back. Planned: read back,
and names the change that realises it. Present: true now. Marking planned versus present is
`clarity-gate`'s lightweight check. At the archive a planned row replaces the present row of its id,
or becomes present; `spec-stewardship` runs the step.

### Changing the source

A change never edits a present row: it adds a planned row of the same id. It names each source file
it edits, a file a present row names included, and each its archive touches, in a decision line of
its `design.md`. A planned row replaces or becomes the present row when the change it names is
archived. A new ADR replaces a present one by `supersedes`.

### Read-back

An artefact an agent derived from the owner's story is draft until its reader has read it. Record
one line in the deriving change's `inputs/qa.md`: `read-back: <artefact or ids> · <reader> · <date>`.
A PLAN cites no draft under Records touched. For the model, `conceptual-modelling`'s domain-expert
review counts as the reading. Show the draft as `live-conversation`'s confirmation.

### Need test

Before an EPIC is written, answer four questions from the repository itself (search, and the code
index where there is one), never from memory:

1. Is it already implemented, here or in a dependency? Where?
2. Is it really needed: by whom, and where is it used?
3. Is there an abstraction, helper, pattern or check to extend or align with? Its path.
4. What is the smallest change that serves the need, and what is left out on purpose?

Record `need: implemented <path> | no · needed by <who> at <where> | no · extends <path> | new,
because <reason> · smallest: <change>; left out: <what>` in `inputs/qa.md`. "Already implemented" or
"not needed" ends the EPIC, or cuts it to the part that is neither; tell the owner. The abstraction
to extend goes in the proposal's `**Extends:**` line with its path.

### Fit test and ride-along

At intake and on each new requirement, ask in order, stopping at the first yes:

1. Does it contradict a driver or a planned or present ADR, or need a new container or external system in the
   C4 views? An architecture shape first.
2. Does it need a new or changed concept, or break an invariant or a contract? A modelling shape; an
   architecture shape for a contract.
3. Does it add only an optional field or slot? A development shape with a ride-along when the shape
   is TINY or SMALL; at MEDIUM or above, a modelling shape first.
4. Otherwise, a development shape.

Record `fit: <question> · <shape> · consulted: <ids> | none` in `inputs/qa.md`; a project with no
drivers, ADRs or C4 views writes `consulted: none`. An answer of architecture or modelling makes
that shape its own EPIC, named in `Starts after:`.

A ride-along adds an optional field, slot or contract field, removes nothing, narrows no range and
makes no slot required. Declare it under What Changes in `proposal.md` as a line
`` `<file>`: ride-along ``, then the element (`<file>`: the full path, or the path below
`architecture/model/`), with no **BREAKING** mark. Any other model or contract change gets its own shape first.

### Common mistakes

| Mistake | Why it fails | Do instead |
|---|---|---|
| Stating a target home | It may be cut or re-shaped | State today's home and its owner |
| Restating verify and validate | Two copies drift | Cite `test-strategy` |
| Making room by deleting a rule from a full skill | The rule is lost | Cut text stated twice |
| Recording a read-back as a field in the artefact (a record row's `read_by` and `read_on` excepted) | The artefact is not the record | One `read-back:` line in `inputs/qa.md`; a row's `read_by` and the page's record do not replace it |

## Before you hand over

| Question | If not | Action |
|---|---|---|
| Does each fact have one home? | Copies drift | Keep the owner's, point to it |
| Is each derived artefact read back? | It is draft | Ask the reader; record the line |
| Is there a `fit:` line for each requirement? | Intake is incomplete | Run the four questions |
| Is there a `need:` line for the EPIC? | It may exist already | Run the need test |

## Boundary & Related Skills

**Owns:** one source, the homes today, the four lifetimes, the statuses, the read-back, the need
test, the fit test and the ride-along.

**Delegates:** `architecture` (drivers, ADRs, views), `conceptual-modelling` (the model, its review).

**Related:** `test-strategy`, `clarity-gate`, `live-conversation`, `epic-planning` (the EPIC),
`spec-stewardship` (archive and grooming).
