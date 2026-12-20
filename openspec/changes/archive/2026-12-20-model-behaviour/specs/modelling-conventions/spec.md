## ADDED Requirements

### Requirement: State where consistency lives
`modelling-conventions` SHALL state, as a representation-agnostic principle, that a model says
where consistency lives: each aggregate has one root that owns its invariants, a value object has
no identity of its own, and an invariant across two aggregates is not a model rule. It SHALL name
no annotation syntax and no rung of the constraint ladder, which `linkml-engineering` owns.
`conceptual-modelling`'s elicit step SHALL ask the developer for the aggregates, their roots and
value objects, and each aggregate's invariants with an example that holds and one that breaks,
citing this principle rather than restating it (`model-behaviour` DEC-2, DEC-6).

#### Scenario: Modelling an ordering domain
- **WHEN** an agent models `Order`, `OrderLine`, `Address` and `Customer` with the developer
- **THEN** it asks which class is the aggregate root, treats `Address` as a value object, and asks for at least one invariant with an example that holds and one that breaks

#### Scenario: The principle has one home
- **WHEN** the skills under `skills/` are searched for "where consistency lives"
- **THEN** only `modelling-conventions/SKILL.md` states it
