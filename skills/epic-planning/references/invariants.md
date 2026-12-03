# Invariants in the PLAN

The `## Invariants` section of `design.md` sits before `## Error matrix`. One row per invariant:
*Id* `INV-<n>`, *Invariant*, *Example* (holds; breaks), *Write paths that can break it*, *Test*.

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

- One test per path: an example per path, or one property over them, never both.
- Start with `tester` when no builder test proves the row.
- Where no tester runs, the cell names the builder's test per path.
- When the tester runs, and what it writes per row, is `epic-delivery`'s: the tester's brief and
  the stage loop's Prepare.

## Empty and unconfirmed

- No invariant: write "None: `<why>`", never an empty heading.
- No invariants answer in `inputs/qa.md`: propose rows from facts the EPIC keeps in more than
  one place, mark each "proposed, not confirmed", and ask the developer before the gate.

## Worked example 1: #143

The PLAN that failed:

| Id | Invariant | Example | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | An entity's label is the same in both stores | holds: rename updates both | rename, replace | one scenario each |

Addressing all six kinds makes the missing create show:

| Id | Invariant | Example | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | An entity's label is the same in both stores | holds: rename updates both; breaks: create writes one store | create; update: rename; replace; delete; bulk or import: import; internal: none | tester: one stateful property over the five paths |

The gate fails the first and passes the second.
