> Derives from: EPIC "Entity labels in the store and the index" (`evidence/baseline/epic-1.md`), appetite SMALL

## Context

Each entity has a label kept in two places: the document store (the record, DEC-1) and the search
index (built from the store for lookups). Callers need one `LabelService` with `create`, `rename`
and `replace` (DEC-2), which writes both through two injected adapters and returns the stored entity.
A label is a non-empty string of at most 200 characters, checked once at the service boundary (DEC-3).

The Q&A round for this EPIC is "none": no question was asked or answered. Every choice below that the
EPIC does not settle is recorded as an assumption (`A-<n>`, in Open Questions) for the developer to
confirm before the gate.

## Goals / Non-Goals

**Goals:**

- `LabelService.create`, `rename` and `replace` write the store, then the index, and return the
  stored entity.
- After any call that returns, the label in the index equals the label in the store.
- An invalid label is rejected before any adapter is called.

**Non-Goals:**

- Delete, bulk import, migration of existing entities (EPIC no-gos).
- A new store technology; any change to the search query side (EPIC no-gos).
- Index ranking and analysis settings; label history (EPIC rabbit-holes).
- An index rebuild or reconciliation job (A-3).

## Decisions

- **D-1: Write order is store first, then index.** The store is the record (DEC-1), so it is written
  first; the index entry is derived from the entity the store returns, never from the caller's input.
  Rejected: index first, because a store failure would leave the index ahead of the record.
- **D-2: Both adapter writes are upserts keyed by `entity_id`.** A repeated call with the same input
  leaves the same state, so a caller may retry any call after a failure. Rejected: a transaction or
  outbox across the two stores, beyond a SMALL appetite and needing new store technology (no-go).
- **D-3: Failures surface as typed service errors.** `InvalidLabel`, `EntityExists`,
  `EntityNotFound`, `StoreWriteFailed`, `IndexWriteFailed`. An `IndexWriteFailed` carries the
  `entity_id` so the caller knows a retry is needed. Rejected: swallowing an index failure, which
  would hide a divergence.
- **D-4: Layering follows cosmic-python.** Domain: `Entity`, `Label` (value object holding the DEC-3
  rule). Ports: `DocumentStore`, `SearchIndex` (abstract). Service layer: `LabelService`. Adapters:
  one per existing technology, plus in-memory fakes for tests. An import-linter contract keeps the
  service off the concrete adapters.

## Algorithm / approach

Each call: validate → store write → index write from the stored entity → return the stored entity.

| Call | Precondition in store | Store write | Index write |
|---|---|---|---|
| `create(id, label)` | id absent, else `EntityExists` | insert `Entity(id, label)` | upsert `(id, label)` |
| `rename(id, label)` | id present, else `EntityNotFound` | update label only | upsert `(id, label)` |
| `replace(id, entity)` | id present, else `EntityNotFound`; `entity.id == id`, else `InvalidEntity` | overwrite whole entity | upsert `(id, entity.label)` |

Worked example: `create("e1", "Alpha")` stores `e1/Alpha`, indexes `e1/Alpha`, returns `e1/Alpha`.
`rename("e1", "Beta")` with the index down: the store holds `e1/Beta`, the index still `e1/Alpha`,
the call raises `IndexWriteFailed("e1")`. The caller repeats `rename("e1", "Beta")`: the store write
is a no-op upsert, the index becomes `e1/Beta`, the call returns `e1/Beta`.

Idempotency: every call is safe to replay (D-2); `create` replayed after a full success raises
`EntityExists`, which leaves both stores unchanged.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Build the index entry from the caller's argument | Build it from the entity the store returned | The store is the record (DEC-1) |
| Validate the label in an adapter | Validate once in `Label` at the service boundary | DEC-3 |
| Let a caller hold an adapter | Inject adapters into `LabelService` only | DEC-2 |
| Catch and log an index failure, then return success | Raise `IndexWriteFailed` | A silent divergence breaks INV-1 |
| Add a delete or bulk path "while we are here" | Leave them out | EPIC no-gos |

## Invariants

Both rows are **proposed, not confirmed**: the Q&A has no invariants answer, so they are drawn from
the fact the EPIC keeps in more than one place (the label) and the boundary rule (DEC-3). The
developer confirms them before the gate.

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | After any service call that returns normally, the label indexed for an entity equals the label in the store for that entity | holds: `rename("e1","Beta")` returns and both hold `Beta`; breaks: `replace` writes the store and the index entry is built from the old label | create: `create`; update: `rename`; replace: `replace`; delete: none (no-go); bulk or import: none (no-go); internal: none (no rebuild job, A-3) | tester: one stateful property over `create`, `rename`, `replace` with fake adapters that fail at random, checking after each normal return |
| INV-2 | Every label in the store is a non-empty string of at most 200 characters | holds: `create("e1", "x"*200)` stored; breaks: `replace("e1", entity)` with an empty label reaches the store | create: `create`; update: `rename`; replace: `replace`; delete: none (no-go); bulk or import: none (no-go); internal: none | tester: one property over `create`, `rename`, `replace` with generated labels (empty, whitespace, 200, 201, non-ASCII) |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Label empty, not a string, or over 200 characters | `Label` construction | Raise `InvalidLabel`; no adapter called |
| `create` on an existing id | Store reports a duplicate | Raise `EntityExists`; index untouched |
| `rename` or `replace` on an unknown id | Store reports not found | Raise `EntityNotFound`; index untouched |
| `replace` with `entity.id != entity_id` | Service check before the store | Raise `InvalidEntity`; no adapter called |
| Store write fails or times out | Adapter raises | Raise `StoreWriteFailed`; index untouched; caller may retry (D-2) |
| Index write fails or times out after the store write | Adapter raises | Raise `IndexWriteFailed(entity_id)`; store keeps the new label; caller retries the same call to heal (D-2) |
| Duplicate delivery of the same call | Upsert by `entity_id` | Same end state; `create` replay raises `EntityExists` |
| Two concurrent renames of one entity | Not detected (A-4) | Last writer wins per store; the stores may disagree until the next call; accepted, see RISK-2 |

## Risks / Trade-offs

- **RISK-1** — A failed index write leaves the store ahead of the index until the caller retries.
  Likelihood: medium (network faults). Impact: medium (stale search results for that entity).
  Mitigation: `IndexWriteFailed` names the entity; retry is safe (D-2). No reconciliation job (A-3).
- **RISK-2** — Concurrent writes to one entity can interleave so the two stores end on different
  labels. Likelihood: low (assumed single writer per entity, A-4). Impact: medium. Accepted for a
  SMALL appetite; revisit if a concurrent caller appears.
- **RISK-3** — Existing entities with labels over 200 characters fail a later `rename` or `replace`
  validation of their current state. Likelihood: unknown. Impact: low (only the new label is
  validated, not the stored one). Accepted; no migration (no-go).

## Open Questions

Assumptions recorded in place of the Q&A (round "none"); each needs the developer's yes before the gate.

- **A-1** — The code is Python with cosmic-python layering, and both adapters wrap store and index
  clients that already exist (no new technology).
- **A-2** — Label length counts Unicode code points, and a whitespace-only label is empty (rejected).
- **A-3** — No index rebuild or reconciliation job is in scope; "built from it" in DEC-1 means each
  index entry is derived from the stored entity at write time. This sets INV-1's internal path to none.
- **A-4** — One writer per entity at a time; no optimistic locking.
- **A-5** — `replace` swaps the whole entity, label included, and the index holds only `entity_id` and
  label from it.
- **A-6** — INV-1 and INV-2 are proposed, not confirmed (no invariants answer).
- **A-7** — No existing test is moved or rewritten; all tests are new.
