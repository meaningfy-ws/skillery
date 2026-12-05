# EPIC: Entity labels in the store and the index

## Appetite

SMALL.

## Why

Each entity has a label. The label is kept in a document store, which is the record, and in a search
index, which serves lookups. Callers need one service to create an entity, rename it and replace it.

## Solution outline

A `LabelService` offers `create(entity_id, label)`, `rename(entity_id, label)` and
`replace(entity_id, entity)`. Each call writes the document store and the search index through two
adapters. The service returns the stored entity. A caller never talks to a store or the index.

## Key decisions

- **DEC-1**: The document store is the record of the entity; the index is built from it for search.
  Rejected: the index as the record, because it cannot hold the full entity.
- **DEC-2**: One service owns all label operations; adapters are injected. Rejected: callers that
  write each store themselves.
- **DEC-3**: A label is a non-empty string of at most 200 characters, checked once at the service
  boundary. Rejected: a check in each adapter.

## Rabbit-holes

- Ranking and analysis settings of the index stay as they are.
- Label history stays out; only the current label is kept.

## No-gos

- No delete, no bulk import, no migration of existing entities.
- No new store technology.
- No change to the search query side.
