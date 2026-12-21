# Testing checklist

The rules every test follows. A builder's or tester's brief points
here as a standing rule. A project adds its own beside them, never copies them.

## Where tests live

1. A test lives in the tier folder of the layer it tests (`tests/unit/`, `tests/feature/`,
   `tests/integration/`, `tests/e2e/`); the folder also gives the marker. Domain tests import no
   adapter, service or fake. *Checked by:* review only, because the layout is the project's
2. When the project has a UI, UI tests follow `ui-testing`. *Checked by:* review only, because the layout is the project's
3. Nothing outside the container and end-to-end tests touches the network. *Checked by:* Semgrep `mfy-test-network-call`

## Test doubles and data

4. For a port of one of our own libraries, use the library's fakes. Never write your own: a fake
   that is missing or wrong is an issue for the library (the dependency rule of `epic-delivery`).
   *Checked by:* review only, because it is a choice between correct options
5. For each own port, one fake, not mock stubs; fake and real adapter inherit a shared
   suite that proves each exception named in the port's `Raises:`.
   *Checked by:* make `check-port-contracts`
6. Build model objects with polyfactory factories, through the models, never bare dicts; a
   project whose validated named builders exist already meets this. Never `model_copy(update=…)`: it
   skips validation. Write a builder only where a factory cannot express the object. Shared read-only data is
   session-scoped; mutable state is function-scoped. Costly set-up is shared at the widest scope
   whose tests do not change what it builds; a mock is never shared. *Checked by:* Semgrep `mfy-model-copy-update` (partial: report-only)

## Assertions

7. When the project stores RDF: assert on it by parsing it into a graph and comparing isomorphically; on failure, print the
   graph diff. Never compare serialisations as strings. *Checked by:* Semgrep `mfy-test-rdf-string-compare`
8. Every rule of a rule table (a permission matrix, a validation rule set) gets a positive case and
   each distinct failure branch a negative case, in a parametrised table, plus a test that every
   rule has a row. Rules that fail through one branch share one negative case.
   *Checked by:* review only, because it needs the rule table
9. Assert on problem responses by status and `type`, not by message text.
   *Checked by:* review only, because it needs each response's contract
10. Property-based tests (Hypothesis) cover invariants: round trip, order independence, bounds; a
    stateful test (`RuleBasedStateMachine`) where behaviour depends on the order of calls;
    Schemathesis (`schema.parametrize()`, `case.call_and_validate()`) where the project has an
    OpenAPI contract. A property is written instead of the example cases of its invariant, never
    on top of them, and only where named equivalence classes cannot cover the input. `make test`
    derandomises. Every other random generator is seeded.
    *Checked by:* review only, because invariants are a design judgement
11. One assert per idea in unit and feature tests, each with a message. No `and` chains. Each
    Gherkin `Then` asserts one thing. *Checked by:* Ruff `PT018` (partial: messages are reviewed)

## Time and containers

12. No real sleeps and no timing-based asserts. Inject the clock or the sleep. Wait for eventual
    consistency by polling a condition with a deadline. *Checked by:* Semgrep `mfy-test-real-sleep`
13. Container tests start their containers once per session, and each test namespaces its own
    data. In CI a missing Docker is a failure, not a skip.
    *Checked by:* review only, because the layout is the project's

14. A test that both passes and fails on unchanged code is quarantined with the project's marker
    and an issue link, gets its own task or issue, and is never retried with new seeds inside a
    stage; the stage PR names it. A `skip` or `xfail` that is not a quarantine carries an issue
    link, unless it skips for a tool the machine lacks.
    *Checked by:* Semgrep `mfy-skip-without-issue` (partial: report-only)

## Traceability and validated examples

15. Every feature test names the spec scenario it covers. The full check is `bdd-gherkin`'s
    traceability check. *Checked by:* review only, because `bdd-gherkin` checks it by reading
16. The model's validated example instances and competency questions are kept as tests (see
    `conceptual-modelling`). Compare answers as sets or graphs, never as text. Change one only with
    the model change that needs it, and say why in the commit.
    *Checked by:* review only, because it needs the rule table

## Suite size and cost

17. Every test asserts something. *Checked by:* Semgrep `mfy-test-without-assert` (partial: report-only)
18. No two parametrised cases fall in the same equivalence class, beyond the cases rule 8 requires.
    *Checked by:* review only, because test-suite-care audits it
19. A behaviour proven at a lower tier is not proven again at a higher one, unless the higher test
    runs something real that the lower one fakes.
    *Checked by:* review only, because test-suite-care audits it
20. A test whose set-up and call take longer than the project's threshold carries the `slow`
    marker; the threshold is written in the marker's description.
    *Checked by:* review only, because test-suite-care audits it
21. A file of adversarial tests is named by the feature it attacks, never by the stage that wrote it.
    *Checked by:* review only, because test-suite-care audits it
22. Write the minimal necessary and sufficient set: one test per spec scenario, error-matrix row or
    rule branch, and stop; no case is added for confidence. A builder's report names, for each test
    it adds, the scenario, row or branch it covers.
    *Checked by:* review only, because it needs the PLAN's rows

`test-suite-care` audits a suite against these rules.

## Sources

| Rule | Smell it prevents | Source |
|---|---|---|
| 6 | General Fixture | Meszaros, *xUnit Test Patterns* |
| 14 | Ignored Test | Fowler, "Eradicating Non-Determinism in Tests" |
| 17 | Empty Test | testsmells.org |
| 18 | Lazy Test | testsmells.org |
| 19 | Duplication across tiers | Vocke, "The Practical Test Pyramid" |
| 20 | Slow Tests | *Software Engineering at Google*, ch. 11 |
| 21 | Tests filed by history | a recorded failure (EPIC `test-suite-care`) |
| 22 | Tests added for confidence | a recorded failure (issue #389) |
