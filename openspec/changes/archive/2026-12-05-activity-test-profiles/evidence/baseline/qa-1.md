## Q: Which store is the record of the entity, and which is derived?
- Asked because: the EPIC names two places for the label and does not say which wins.
- Answer: The document store is the record; the index is built from it.
- → DEC-1

## Q: Who calls the stores, and where is the label checked?
- Asked because: the EPIC does not say who owns the writes or the label rules.
- Answer: One service owns all label operations; the label is checked once at its boundary.
- → DEC-2, DEC-3

## Q: Which facts must stay true, each with an example?
- Asked because: a fact kept in two places can drift, and the planner needs the facts to plan their tests.
- Answer: An entity's label is the same in both stores. Example: after a rename, both the document store and the index hold the new label. Leave it to the tester.
- → none (stays an open fact for the PLAN)

## Q: Is there anything else the first release must do?
- Asked because: the no-gos leave the scope open at the edges.
- Answer: No. Create, rename and replace only.
- → none
