> Derives from: EPIC "Entity labels in the store and the index" (`evidence/baseline/epic-1.md`), appetite SMALL; Q&A in `evidence/baseline/qa-1.md`.

## Context

An entity's label is kept in two places: the document store, which is the record (DEC-1), and the
search index, which is built from it for lookups. Today callers have no single way to create,
rename or replace an entity. The EPIC adds one `LabelService` that owns every label write and
reaches the store and the index only through two injected adapters (DEC-2). The label rule is
checked once at the service boundary (DEC-3). Delete, bulk import, migration, a new store
technology and any change to the query side are no-gos.

## Goals / Non-Goals

**Goals:**

- `LabelService.create`, `rename` and `replace`, each writing the store, then the index, and
  returning the stored entity.
- The label rule (non-empty, at most 200 characters) enforced once, before any write.
- After every successful call, the store and the index hold the same label (INV-1).

**Non-Goals:**

- Delete, bulk import, migration of existing entities (EPIC no-gos).
- Index ranking or analysis settings, label history (EPIC rabbit-holes).
- Any change to the search query side or a new store technology.

## Decisions

Settled in the EPIC and not re-explained: DEC-1 (store is the record), DEC-2 (one service,
injected adapters), DEC-3 (label rule at the service boundary).

### D-1: Store first, then index, with the index written from the stored entity

Each operation writes the document store, reads back the stored entity, and indexes that entity.
Why: DEC-1 makes the store the record, so the index must be derived from what the store holds,
not from the caller's input. Rejected: writing the index first (a failed store write would leave
the index ahead of the record); writing both from the request (the index could hold a value the
store normalised or rejected).

### D-2: An index failure after a stored write is retried by re-indexing from the store

If the index write fails, the service re-indexes the entity from the store a bounded number of
times (assumed 3, see Open Questions), then raises `IndexSyncError` naming the entity id. The
store write is not rolled back: the store is the record (DEC-1), and a re-run of the same call
converges because every write is an upsert keyed by `entity_id` (D-3).
Rejected: rolling back the store write (no transaction spans both systems, and a failed rollback
leaves a worse state).

### D-3: Writes are idempotent upserts keyed by `entity_id`, carrying the store version

The store adapter returns the entity with a monotonically increasing `version`. The index adapter
writes `(entity_id, label, version)` and ignores a write whose version is lower than the one it
holds. Why: two concurrent renames could otherwise reach the store in one order and the index in
the other, leaving the index on the older label (found by the attack, step 7).
Assumption A-3: both backends can hold a version and the index can apply a conditional write; if
not, see RISK-2.

### D-4: Existence rules per operation

- `create` on an existing `entity_id` raises `EntityExistsError`; nothing is written.
- `rename` and `replace` on a missing `entity_id` raise `EntityNotFoundError`; nothing is written.
- `replace` with an entity whose id differs from `entity_id` raises `ValueError`; nothing is written.

Assumption A-4: the EPIC does not say; these are the conservative reading of "create", "rename"
and "replace".

## Algorithm / approach

```
op(entity_id, input):
  1. validate label (DEC-3)               -> InvalidLabelError, no write
  2. check existence rule (D-4)           -> EntityExistsError | EntityNotFoundError | ValueError
  3. stored = store.upsert(entity)        -> version incremented by the store
  4. index.upsert(stored.id, stored.label, stored.version), retry from store on failure (D-2)
  5. return stored
```

Worked example: `create("e1", "Alpha")` stores `{e1, Alpha, v1}` and indexes `(e1, Alpha, v1)`.
`rename("e1", "Beta")` stores `{e1, Beta, v2}` and indexes `(e1, Beta, v2)`. A late retry of the
first index write `(e1, Alpha, v1)` is ignored by the index because `v1 < v2`.

Idempotency: a repeated call with the same input produces the same stored label and the same
indexed label; step 4 is safe to replay because the index keeps the highest version.

Layers (cosmic-python): `LabelService` in the service layer; `DocumentStore` and `SearchIndex`
ports with one adapter each; an in-memory fake of each port for unit and property tests.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Validate the label in an adapter | Validate once in the service (DEC-3) | Two checks drift apart |
| Index the caller's input | Index the entity read back from the store (D-1) | The store is the record (DEC-1) |
| Let a caller hold an adapter | Inject adapters into the service only (DEC-2) | Writes that bypass the service break INV-1 |
| Roll back the store on an index failure | Re-index from the store (D-2) | No cross-system transaction exists |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | For every entity id, the label in the search index equals the label in the document store once a service call has returned without error | holds: after `rename("e1","Beta")` both hold `Beta`; breaks: the index write fails silently and the index still holds `Alpha` | create: `create`; update: `rename`; replace: `replace`; delete: none (no-go); bulk or import: none (no-go); internal: index retry from store (D-2) | tester: one stateful property over the four paths (create, rename, replace, retry after an injected index failure), with concurrent interleavings of rename |

The invariant is confirmed by the developer in `qa-1.md` ("leave it to the tester").

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Label empty or over 200 characters | Service validation (DEC-3) | `InvalidLabelError`; nothing written |
| `create` on an existing id | Store lookup before write | `EntityExistsError`; nothing written |
| `rename` or `replace` on a missing id | Store lookup before write | `EntityNotFoundError`; nothing written |
| `replace` entity id differs from `entity_id` | Service check | `ValueError`; nothing written |
| Store write fails or times out | Store adapter raises | Error propagates; index not touched; call is safe to repeat |
| Index write fails after the store write | Index adapter raises | Re-index from the store up to the retry limit (D-2); then `IndexSyncError` with the entity id; a repeat converges |
| Duplicate delivery of an index write | Version on the indexed entry (D-3) | Older or equal version ignored |
| Two concurrent renames of one entity | Versions differ (D-3) | Index keeps the higher version, equal to the store's label |

## Risks / Trade-offs

- **RISK-1** (likelihood medium, impact medium): after `IndexSyncError` the index stays behind the
  store until the call is repeated. Mitigation: the error names the entity id so the caller can
  repeat; a background reconciler is out of scope (accepted for SMALL).
- **RISK-2** (likelihood low, impact high): the index backend cannot do a version-conditional
  write (assumption A-3 false). Mitigation: the index adapter reads the current version before
  writing; the residual race is recorded and brought to the developer before stage 2.
- **RISK-3** (likelihood low, impact low): existing entities written before this change carry no
  version. Accepted: migration is a no-go; a missing version is treated as version 0.

## Open Questions

- Retry limit and back-off for D-2: assumed 3 attempts, no back-off. Developer to confirm.
- Assumption A-3 (version-conditional index write) to be confirmed against the chosen backends.
- Assumption A-4 (existence rules) to be confirmed by the developer.
