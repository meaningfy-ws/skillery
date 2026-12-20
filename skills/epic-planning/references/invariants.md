# Invariants in the PLAN

`design.md`'s `## Invariants` sits before `## Error matrix`. One row per invariant:
*Id* `INV-<n>`, *Invariant*, *Example* (holds; breaks), *Write paths that can break it*, *Test*.
An invariant the project's model states is cited as `<schema name> INV-n` (the file's `name`),
never restated.

## The paths cell

Address all six kinds, each with its paths or "none":

| Kind | Asks |
|---|---|
| create | what makes a new one |
| update | what changes one in place |
| replace | what swaps one for another |
| delete | what removes one |
| bulk or import | what loads many at once |
| internal | what the system does by itself |

## The Test cell

- One test per path: an example each, or one property over them, never both.
- Start with `tester` when no builder test proves the row; where none runs, name the builder's test
  per path.
- When the tester runs and what it writes: `epic-delivery`'s stage loop.

## Empty and unconfirmed

- No invariant: write "None: `<why>`", not an empty heading.
- No invariants answer in `inputs/qa.md`: propose rows from facts the EPIC keeps in two places, mark each "proposed, not confirmed", and ask the developer first.

## Worked example: #143

The failed PLAN:

| Id | Invariant | Example | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | An entity's label is the same in both stores | holds: rename updates both | rename, replace | one scenario each |

Addressing all six kinds shows the missing create:

| Id | Invariant | Example | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | An entity's label is the same in both stores | holds: rename updates both; breaks: create writes one store | create; update: rename; replace; delete; bulk or import: import; internal: none | tester: one stateful property over the five paths |

The gate fails the first and passes the second.
