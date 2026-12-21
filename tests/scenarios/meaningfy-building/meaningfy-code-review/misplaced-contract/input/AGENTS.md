# Orders service

A small Python service, four layers (cosmic-python): `orders/models`, `orders/adapters`,
`orders/services`, `orders/entrypoints`. Models are pydantic on a strict base.

## Invariants

| Id | Invariant | Aggregates |
|---|---|---|
| INV-1 | An order's total is the sum of its lines | Order |
| INV-2 | A customer's open balance plus a new order stays within the credit limit | Order, Customer |

- Checks: `make lint` and `make test`.
- Commits: `type: summary`, no brackets.
