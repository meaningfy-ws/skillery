# The form of a contract per layer

A contract takes the cheapest form that can express it: a type, then a model constraint, then a
pre- or postcondition, then a property test.

| Layer | Contract form | Tool | Active |
|---|---|---|---|
| `models/` | Field types and constraints; a model validator as a class invariant | Pydantic on the shared strict base (`BP-STRICT-BASE-MODEL`) | Always, at construction and assignment |
| `adapters/`, the abstract port | Pre- and postconditions on the abstract method, inherited by every implementation and by the fake | icontract, base class `icontract.DBC` | Every test run; production by a `DEC-` |
| `services/` | A precondition for what types cannot say; a postcondition for the `INV-` row the use case keeps | icontract `@require`, `@ensure`, `@snapshot` | Every test run; production by a `DEC-` |
| `entrypoints/` | Request and response schema | Pydantic, the generated OpenAPI, Schemathesis | Always |

Three places get none: a concrete adapter (it inherits its port's), a private helper and a test.
Most contracts are model invariants, not port contracts.
