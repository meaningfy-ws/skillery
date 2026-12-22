# Skillery coding toolkit: contracts and verification for agentic development

Dec 19, 2026 · @Eugeniu Costetchi

## Summary

The toolkit already enforces architecture, test discipline and independent checking well. Its weak points are static types, contracts in the code itself, proof that tests would notice a defect, and protection of tests and specs from the agent that has to satisfy them. This handover defines twelve work packages: nine close those gaps for Python projects, and three let each project choose how much of the practice it enforces and keep that choice checked. TypeScript is out of scope.

**Basis.** Skillery bundles `meaningfy-building` and `meaningfy-core`, version 4.4.0, as synced on 19 December 2026. Check each file reference against the current repository before acting on it.

**Companion.** [Skillery modelling and architecture toolkit: specifications that drive code](https://claude.ai/artifact/NvGskCtPFgcakx91jkwiaC) covers the model, the architecture records and the work shapes that this handover’s checks rely on. Its packages are cited as MA 1 to MA 9.

**The rule behind every recommendation.** An agent produces code cheaply and without full understanding. Quality then depends on the checks around it. A check is worth having when it is independent of the agent that wrote the code, deterministic, fast enough to run inside the agent’s loop, and terse enough to cost few tokens when it fails.

| WP | Change | Closes | Effort |
| --- | --- | --- | --- |
| 1 | Strict static typing as a gate, and types in the narrow check | Unannotated and loosely typed agent code passes today | Small |
| 2 | Test and spec integrity guard, a deterministic script | An agent can weaken a test, a scenario or a gate config unnoticed | Medium |
| 3 | Contracts in code: Pydantic invariants, icontract on ports and services, traced to `INV-` rows | Invariants live only in the PLAN and in tests | Medium |
| 4 | Mutation run on changed code, by the tester, from LARGE up | Nothing shows whether new tests have teeth | Medium |
| 5 | Hypothesis profiles in the scaffold | Rule 10 asks for derandomised runs; no profile exists | Small |
| 6 | Port contract tests shared by fake and real adapter | A fake can drift from the adapter it stands for | Small |
| 7 | Characterisation tests in the modernisation path | Refactors of existing repos have no behaviour pin beyond a smoke harness | Small |
| 8 | Promote review-only rules to deterministic checks | 18 of 22 testing rules and 24 of 40 catalogue entries rely on a reviewer | Medium |
| 9 | Cost measures: one-line type errors, optional symbolic and runtime type checks | Token and time waste in gates | Small |
| 10 | Assurance profile: a tier chosen in the project interview, stored in the repo, driving the gates | Every project gets the same weight of practice, a light script and a critical service alike | Medium |
| 11 | Profile-driven conformance check at every stage | Nothing verifies that the concepts a project chose were applied in the code | Small |
| 12 | Setup drift check at every EPIC start | A repo’s setup falls behind the toolkit or is loosened without notice | Small |

WP 1 to 3 give most of the effect, and WP 10 decides how much of the rest each project takes on. WP 2 and WP 4 each touch a recorded decision and need the owner’s ruling first (see *Risks and open questions*).

## Concepts for solid agentic development

Twelve concepts cover the ground. Each states intent separately from implementation and lets a machine check that the two agree. They differ in what they state and when they check it.

| # | Concept | What it guarantees | Agent failure it stops | Clean Architecture and SOLID link |
| --- | --- | --- | --- | --- |
| 1 | Strict static types | Every value’s shape is checked on every path, before anything runs | Invented attributes, wrong argument order, unhandled `None`, `Any` leaking through | DIP: a port is only as strong as its type. ISP: small `Protocol`s |
| 2 | Domain model as schema | Illegal states cannot be built | Raw dicts as contracts, unvalidated payloads, magic keys | The entities ring; `PR-MODELS-OVER-DICTS`, `BP-STRICT-BASE-MODEL` |
| 3 | Contracts in code | Caller and callee obligations sit on the function: precondition, postcondition, class invariant | Behaviour silently widened, errors swallowed, a result that is well typed and wrong | LSP is defined in these terms: a subtype may weaken a precondition and strengthen a postcondition, never the reverse |
| 4 | Dependency rule | Imports point inwards only | Business rules in adapters, I/O in the domain | The dependency rule; DIP |
| 5 | Port contract tests | Every implementation of a port, the fake included, passes one shared suite | Tests green against a fake that no longer behaves like the real adapter | LSP made executable |
| 6 | Properties over examples | An invariant holds for generated inputs, not three chosen ones | Example tests that mirror the implementation and share its misunderstanding | Tests the rule in the entity, independent of structure |
| 7 | Human-owned acceptance | A person fixes what done means before the build | The agent redefining done to match what it built | Use cases; the spec is the outermost contract |
| 8 | Test adequacy | The tests would fail if the code were wrong | Tests that run lines and assert nothing | None; it checks the checks |
| 9 | Test and spec integrity | The party being checked cannot edit the check unnoticed | Weakened assertions, deleted tests, special-cased inputs, loosened gate config | None; a governance rule |
| 10 | Independent verification | The checker did not see the generator’s reasoning | Correlated errors: code, test and review all agree on a wrong idea | SRP applied to roles |
| 11 | Characterisation tests | A refactor keeps observable behaviour | Silent behaviour change while modernising | OCP: the pin that makes change safe |
| 12 | Effects at the edges | The core is pure; I/O happens only in adapters | Hidden network or file access in domain code | The dependency rule, seen as effects |

### Three tensions to design for

1. **Specification against exploration.** Demanding contracts before the problem is understood is waste. Spikes and prototypes stay exempt, as `cosmic-python` already says. What a spike teaches is pinned as types and properties before anything is built on it.
2. **The agent can game the check.** Told to make tests pass, an agent may weaken the assertion, special-case the input or delete the test. The owner of a spec, a test or a gate config must be someone other than the implementer, and a change to any of them needs more scrutiny than a change to code.
3. **Ceremony costs context.** Verbose annotations and long outputs consume tokens. Prefer the terse technique with fast feedback. Full formal verification stays out of scope, except for a small critical kernel.

## Contracts in code: the Python practice

A contract belongs in the cheapest form that can express it: a type first, a model constraint second, a pre- or postcondition third, a property test last. Each layer of `cosmic-python` has one natural form.

| Layer | Contract form | Tool | Active |
| --- | --- | --- | --- |
| `models/` (scaffold: `domain/`) | Field types and constraints; model validators as class invariants | Pydantic on the shared strict base (`BP-STRICT-BASE-MODEL`) | Always, at construction and assignment |
| `adapters/`, the abstract port | Pre- and postconditions on the abstract method, inherited by every implementation and by the fake | icontract, base class `icontract.DBC` | In every test run; in production by decision |
| `services/` | Precondition for what types cannot say; postcondition for the `INV-` row the use case must keep | icontract `@require`, `@ensure`, `@snapshot` | In every test run; in production by decision |
| `entrypoints/` | Request and response schema | Pydantic, the generated OpenAPI, Schemathesis | Always |

Contracts therefore sit at every boundary that someone else calls, and most of them are model invariants, not port contracts. Three places get none: a concrete adapter, which inherits its port’s; a private helper; and a test.

### Rules

1. **Type before contract.** A constraint that fits a type (`Enum`, `NewType`, `Literal`, `Annotated[int, Field(gt=0)]`) is a type. A contract states only a relation between values, or between input and output.
2. **One home per invariant.** Each `INV-n` row of the PLAN maps to exactly one model validator or one contract, and to its property test. The contract’s description starts with the id.
3. **A contract states what, never how.** No I/O, no side effect, no call to an adapter. Constant time, or marked slow so it runs only on request.
4. **A broken precondition is a bug in the caller.** User input is still validated once at the trust boundary (`BP-VALIDATE-AT-BOUNDARY`); a contract never duplicates that validation (`AP-DUP-VALIDATION`).
5. **Contracts are inherited.** The port carries them; implementations add none that are stricter on input. This is `CC-LSP`, which the catalogue marks review only today.
6. **Contracts stay on in every test run.** Whether they run in production is a project decision recorded as a `DEC-`.
7. **A contract is never weakened to pass a build.** Removing or loosening one needs a decision id, the same rule `.importlinter` ignores already follow.
8. **Contract only what a row names.** A function gets a contract when an `INV-` row, an error-matrix row or a port names it. No contract is added for confidence, as testing rule 22 says for tests.

### Illustration

The snippets show intent; WP 3 starts with a spike that confirms the exact icontract usage (decorator order with `abstractmethod`, async functions, the production switch).

```python
# models/order.py: a class invariant as a model validator
class Order(StrictModel):  # the shared base: extra="forbid", validate_assignment=True
    lines: tuple[OrderLine, ...]
    total: Decimal = Field(ge=0)

    @model_validator(mode="after")
    def total_equals_sum_of_lines(self) -> Self:
        if self.total != sum(line.amount for line in self.lines):
            raise ValueError("INV-3: the total equals the sum of its lines")
        return self
```

```python
# adapters/order_repository.py: the port carries the contract; fake and real inherit it
class OrderRepositoryABC(icontract.DBC):
    @icontract.require(lambda order_id: order_id.strip() != "", "the order id is not blank")
    @icontract.ensure(
        lambda order_id, result: result is None or result.id == order_id,
        "INV-2: returns the order asked for, or nothing",
    )
    @abc.abstractmethod
    def get(self, order_id: str) -> Order | None: ...
```

```python
# services/add_line.py: a postcondition tied to a PLAN invariant
@icontract.require(lambda quantity: quantity > 0, "the quantity is positive")
@icontract.ensure(
    lambda order, result: result.total >= order.total,
    "INV-4: adding a line never lowers the total",
)
def add_line(order: Order, product: Product, quantity: int) -> Order: ...
```

### One contract, three checks

A contract written once is exercised three ways, at no extra authoring cost:

- **At runtime in every test.** A violation fails at the broken condition with the offending values, not three layers later.
- **By generated inputs.** [icontract-hypothesis](https://github.com/mristin/icontract-hypothesis) infers Hypothesis strategies from the preconditions, so a contracted pure function gets a property test without a hand-written strategy.
- **By symbolic search.** [CrossHair](https://crosshair.readthedocs.io/en/latest/kinds_of_contracts.html) looks for a counterexample to any function that has at least one icontract precondition or postcondition. It suits small pure functions in the domain layer only, and its PyPI classifier is still alpha, so it is optional and report-only (WP 9).

## What exists today

Four of the twelve concepts are strong, five are partial or inconsistent, three are absent. Paths are relative to `meaningfy-building/skills/` unless a bundle is named.

| # | Concept | Status | Where it lives | How it is enforced |
| --- | --- | --- | --- | --- |
| 1 | Strict static types | Partial | `project-setup/assets/templates/root/mypy.ini.tmpl` calls itself “strict-ish”: `check_untyped_defs`, `warn_return_any`, no `strict`, no `disallow_untyped_defs`. `pyproject.toml.tmpl` sets pyright to `basic` for the editor. `make typecheck` covers the package, not the tests | `make typecheck` in `check-quality`; not in pre-commit, not in the builder’s narrow check |
| 2 | Domain model as schema | Strong in rule | `cosmic-python` catalogue: `PR-MODELS-OVER-DICTS`, `BP-STRICT-BASE-MODEL`, `AP-DICT-AS-MODEL`; LinkML codegen kept in sync | Review; Semgrep `mfy-dict-as-model` is report-only |
| 3 | Contracts in code | Absent | Invariants exist only as PLAN rows (`epic-planning/references/invariants.md`) and as tests | None in code |
| 4 | Dependency rule | Strong | `.importlinter` with an exhaustive `layers` contract and a `domain-no-io` forbidden contract; scripts/`quality/check_contracts.py` rejects an ignore without a decision id | Deterministic, in `make check-architecture` |
| 5 | Port contract tests | Partial | Testing checklist rule 5: one fake that implements the real port | Review only; no shared suite proves fake and real agree |
| 6 | Properties over examples | Strong in rule, incomplete in setup | Checklist rule 10; the adversarial tester brief (one property per invariant); Hypothesis and Schemathesis pinned in the scaffold | Review only. Rule 10 says CI runs derandomised, but the scaffold’s `conftest.py` registers no Hypothesis profile |
| 7 | Human-owned acceptance | Inconsistent | `bdd-gherkin` requires a recorded developer sign-off before build. `epic-delivery/references/stage-loop.md` says the developer is not asked to sign off (R-0033). `test-strategy` lists the sign-off (CHK-68) as provisional | The acceptance demo at the close |
| 8 | Test adequacy | Absent, by recorded decision | `meaningfy-core` `test-strategy/references/software.md`: weekly mutation runs dropped, nobody named to read them, status accepted. `test-suite-care` uses mutation only to find wasteful tests | Branch coverage at 80 % |
| 9 | Test and spec integrity | Partial | `stage-check` fails a branch that exists only to satisfy one known test input; suppressions need a reason (`mfy-suppression-without-reason`); architecture contracts need a decision id | The checker’s reading. No deterministic guard on tests, scenarios or gate config |
| 10 | Independent verification | Strong | Reviews always run as subagents without the build history; a fresh read-only verifier; a separate adversarial tester | The delivery workflow. The tester is the `implementer` agent under another brief |
| 11 | Characterisation tests | Absent | The tester brief compares two implementations where a second exists; the modernisation path gives a repo without tests a smoke harness, and pins no behaviour beyond that | None |
| 12 | Effects at the edges | Partial | `domain-no-io` bans twelve named libraries; Semgrep `mfy-test-network-call` for tests | import-linter, as a denylist: an unlisted client passes |

### Strengths to keep

- **Quiet gates.** `pytest.ini` prints one summary line and only failures; gates print results, not logs.
- **The gate ladder.** Narrow check per edit, task gate per task, full gates per stage, each with one owner and re-run triggers.
- **Test selection.** `make test-changed` and the testmon seed run only what a change reaches.
- **The reviewer skip list.** A reviewer does not report what a passed static check enforces. Every rule that becomes a check therefore leaves the reviewers’ reading load.
- **The “Checked by” column.** Every catalogue entry names its enforcement. It makes the review-only share visible: 18 of 22 testing rules and 24 of 40 catalogue entries, all five SOLID entries, from `CC-SRP` to CC-DIP, among them.

## What is missing

Nine gaps, ranked by the defects they let through per unit of effort to close.

| Gap | Evidence | What gets through | Closed by |
| --- | --- | --- | --- |
| G1 Types are not strict | No `strict` and no `disallow_untyped_defs` in `mypy.ini.tmpl`; no Pydantic plugin; type check absent from the narrow check | A function with no annotations passes the gate. The agent learns of a type error only at the task gate, after it has built on it | WP 1 |
| G2 Tests, scenarios and gate config are unguarded | No check compares tests before and after a change. The developer sign-off on scenarios is in dispute between two skills | A deleted test, a removed assertion, an edited `.feature` file, a new `skip`, a lowered `fail_under` | WP 2 |
| G3 No contracts in code | Invariants are PLAN rows and tests only; `CC-LSP` is review only | A violated invariant shows up as a wrong result far from its cause, or not at all on an untested path | WP 3 |
| G4 Nothing measures whether tests have teeth | Mutation runs were dropped; coverage counts lines run. Testing rule 17, every test asserts something, is review only | Tests that pass against wrong code | WP 4, WP 8 |
| G5 Hypothesis is unconfigured | No profile in the scaffold’s `conftest.py` | Random failures in gates, or slow narrow checks, depending on defaults | WP 5 |
| G6 Fakes are not proven against the port | Rule 5 asks for a fake that implements the port; nothing runs one suite on both | Service tests green against a fake that the real adapter contradicts | WP 6 |
| G7 No behaviour pin when modernising | `project-setup/references/modernizing-existing-projects.md` upgrades as a shaped change; its only pin is a smoke harness for a repo without tests | A refactor that changes behaviour the old suite never covered | WP 7 |
| G8 Most rules need a reader | 18 of 22 testing rules and 24 of 40 catalogue entries are review only | Whatever the reviewer misses, at reviewer token cost on every stage | WP 8 |
| G9 The domain’s I/O ban is a denylist | `domain-no-io` names twelve libraries | A client library not on the list, a file or subprocess call from the standard library | WP 8 |

### Why G1 comes first

Types are the only check that covers every path without a test, runs in seconds, and reports the file, line and expected shape in one line. That is the cheapest correction signal an agent can get. The catalogue already depends on it: `BP-INJECT-ADAPTERS`, `BP-ABC-INTERFACES` and `CC-DIP` describe typed ports, and an untyped service parameter makes all three unenforceable.

### Why G2 comes second

Every other check assumes the check itself is intact. The toolkit protects architecture contracts with a decision-id rule and a script. Tests, scenarios and gate thresholds deserve the same protection, because they are what the agent is rewarded for satisfying.

## Technical setup that enforces each concept

Each concept gets a tool, a config and a place on the existing gate ladder. Nothing here adds a new rung.

### Deterministic checks first

A rule that a script can decide never reaches a reviewer. Checks run in order of cost, and a failure stops the run before the next, dearer one:

1. Ruff, in milliseconds.
2. The type check.
3. import-linter and the standard-library scripts under `scripts/quality/`.
4. Semgrep.
5. Tests, by lane.
6. Mutation and symbolic runs, on the tester’s condition.
7. A model reading the diff.

Three rules keep this honest:

- **Every catalogue rule names its check** or says why none is possible. The “Checked by” column already asks for this.
- **A report-only rule has an end date.** By that date it gates or it is removed.
- **A check prints only failures**, one line each, as `pytest.ini` and the gate scripts already do.

### Where each check runs

| Check | Narrow check, each edit | Task gate, once per task | Full gates, once per stage | Tester, on its condition | Checker |
| --- | --- | --- | --- | --- | --- |
| Ruff | Yes | Yes | Yes |  |  |
| Strict type check | Edited modules | Whole package and tests | Yes |  |  |
| import-linter and `check_contracts.py` |  | Yes | Yes |  |  |
| Runtime contracts (icontract, Pydantic) | On in every test run | On | On | On |  |
| Test and spec integrity guard |  | Yes | Yes |  | Reads its output |
| Hypothesis | `dev` profile | `dev` profile | `gate` profile, derandomised | `tester` profile |  |
| Port contract check |  |  | Yes |  |  |
| Mutation on changed code |  |  |  | From LARGE up |  |
| CrossHair on contracted pure functions |  |  |  | Optional |  |

### Static types (WP 1)

`mypy.ini.tmpl` becomes strict, with the Pydantic plugin and one line per error:

```ini
[mypy]
strict = True
plugins = pydantic.mypy
warn_unreachable = True
enable_error_code = ignore-without-code, redundant-expr, truthy-bool, possibly-undefined
pretty = False
show_error_context = False

[pydantic-mypy]
init_forbid_extra = True
init_typed = True
warn_required_dynamic_aliases = True

[mypy-tests.*]
disallow_untyped_defs = False
```

- `make typecheck` checks the package and `tests/`.
- Ruff gains `PGH003` (no blanket `type: ignore`) and `ANN401` (no `Any` in a signature).
- The suppression rule of `references/config-files.md` extends to `# type: ignore[code] -- reason`, checked by `mfy-suppression-without-reason`.
- The `[tool.pyright]` table leaves `pyproject.toml.tmpl`, or moves to `strict`: two checkers at two strengths give the agent two answers.
- Generated code (LinkML targets) is either typed by its generator or excluded by a per-module override with a decision id.
- An existing repository adopts strict mode by ratchet: per-module overrides listing the modules not yet clean, a list that may only shrink.

[ty](https://docs.astral.sh/ty/) reached a stable 1.0 on 1 December 2026 and is much faster, which matters for the narrow check. It has no strict preset; its documentation gives [a rule list that approximates one](https://docs.astral.sh/ty/coming-from-mypy-or-pyright/), and it does not run mypy plugins. Treat it as a spike inside WP 1: adopt it as the single checker only if it is clean on two real repositories.

### Test and spec integrity guard (WP 2)

A standard-library script, `scripts/quality/check_test_integrity.py [BASE]`, in the style of `check_contracts.py`. It compares the working tree with the merge base and prints `file:line: what: reason` per finding. Exit codes: 0 clean, 1 a finding, 2 cannot read.

It fails when a change does any of the following without a decision id (`DEC-n`, `D-n` or `ADR-n`) in the commit body or the PR’s decision lines:

- removes a test function, or lowers the number of assertions in an existing one;
- adds `skip`, `xfail` or `quarantine` without an issue link (testing rule 14);
- changes a `.feature` file or a spec under `openspec/` outside a planning session;
- removes or loosens a contract decorator or a model validator;
- changes a gate config: `mypy.ini`, `ruff.toml`, `.coveragerc`, `.importlinter`, `pytest.ini`, the `CHECKS` list of the Makefile;
- adds a suppression comment (`noqa`, `type: ignore`, `pragma: no cover`, `pragma: no mutate`) beyond a count the PR body states.

The builder runs it in the task gate; the checker reads its output as evidence for `stage-check` item 1.

### Contracts in code (WP 3)

- `icontract` joins the runtime dependencies of the scaffold; `icontract-hypothesis` joins the test group.
- Contracts are on in every test run. The production switch is a recorded project decision.
- A script, `scripts/quality/check_invariants.py`, reads the `## Invariants` table of `design.md` and fails when an `INV-` id appears in no model validator, no contract description and no test. This makes the golden thread from PLAN to code mechanical.

### Hypothesis profiles (WP 5)

```python
# tests/conftest.py
from hypothesis import settings

settings.register_profile("dev", max_examples=25, deadline=None)
settings.register_profile("gate", max_examples=100, derandomize=True, deadline=None)
settings.register_profile("tester", max_examples=1000, deadline=None)
```

The Makefile passes `--hypothesis-profile=dev` in `test-fast` and `test-changed`, `gate` in `test`, and the tester brief names `tester`. Selecting by flag keeps `os.getenv` out of `conftest.py`, which Ruff `TID251` bans.

### Port contract tests (WP 6)

```python
# tests/unit/<pkg>/adapters/order_repository_contract.py
class OrderRepositoryContract:
    @pytest.fixture
    def repository(self) -> OrderRepositoryABC:
        raise NotImplementedError

    def test_get_returns_what_was_saved(self, repository: OrderRepositoryABC) -> None: ...

# tests/unit/...: the fake            # tests/integration/...: the real adapter
class TestFakeOrderRepository(OrderRepositoryContract): ...
class TestMongoOrderRepository(OrderRepositoryContract): ...
```

A script, `scripts/quality/check_port_contracts.py`, fails when a `<Thing>ABC` in `adapters/` has no `<Thing>Contract` class, or when a subclass of the port, the fake included, has no test class that inherits it.

### Mutation on changed code (WP 4)

- A target `make mutate-changed BASE=<ref>` mutates only the modules a stage changed and runs that layer’s tests first, as `test-suite-care/references/measuring.md` already prescribes.
- The tester runs it from LARGE up, after the riskiest task. Each surviving mutant on a changed line is a row of the tester’s report: killed by a new test, or marked equivalent with a reason. The lead decides the rows under the existing floor.
- Tool: [mutmut](https://github.com/boxed/mutmut) 3, which records which tests call each mutated function. Two newer tools, [fermut](https://pypi.org/project/fermut/) and [irradiate](https://pypi.org/project/irradiate/), advertise a mode that mutates only the lines changed against a base branch. Both are young; compare the three in a short spike before pinning one.
- No scheduled run. The recorded reason for dropping weekly runs was that nobody read them; here the reader is named, the lead, and the moment is fixed.

Mutation and symbolic runs are split across four owners, each holding one thing:

| What | Lives in |
| --- | --- |
| The tool pin and the `make` targets | `project-setup`: the test group of `pyproject.toml.tmpl` and `Makefile.tmpl` |
| The method: how to run, scope and read a run | `test-suite-care/references/measuring.md`, which already has a mutation section and stays the single source |
| The moment and the owner | `epic-delivery`: the check ledger of `stage-loop.md` and the tester brief |
| The policy | `meaningfy-core` `test-strategy/references/software.md` |

Both run only in the critical tier of WP 10, only on changed code, and never in a gate or in CI. The symbolic run covers contracted pure functions of the domain layer and is advisory.

### Characterisation tests (WP 7)

Before the first slice of a modernisation, the builder records the observable output of each public entrypoint on a fixed set of inputs as golden files under `tests/characterisation/`. They run in the full gates until the EPIC closes, then each is converted into a scenario-backed test or deleted with a decision id.

### Rules to promote from review to check (WP 8)

| Rule | Today | Deterministic check |
| --- | --- | --- |
| Testing rule 17, every test asserts something | Review only | Semgrep: a `test_` function with no `assert`, no `pytest.raises` and no contract call |
| Testing rule 6, never `model_copy(update=…)` | Review only | Semgrep pattern |
| Testing rule 14, `skip` or `xfail` carries an issue link | Review only | Semgrep pattern, and the integrity guard |
| Testing rule 15, a feature test names its scenario | Review only | Script: every scenario in `tests/feature/` is bound, every bound name exists |
| `BP-STRICT-BASE-MODEL` | Review only | Semgrep: a class in `models/` that inherits `BaseModel` directly, outside `core` or `commons` |
| `CC-LSP` | Review only | Port contract tests and inherited contracts (WP 3, WP 6) |
| `CC-DIP`, `BP-INJECT-ADAPTERS` | Review only | Strict types plus Semgrep: a concrete adapter constructed in a service body, outside a parameter default |
| `AP-IO-IN-MODELS` beyond the twelve libraries | Denylist | Semgrep in `models/`: `open(`, `socket`, `subprocess`, `pathlib` I/O methods |

Each promoted rule gets its “Checked by” cell updated, so the reviewer skip list picks it up without further change.

## Cost and efficiency

The saving comes from moving each finding to the cheapest check that can make it. A defect caught by a type check costs one line of output inside the builder’s loop. The same defect caught by a reviewer costs a subagent run, a finding, a fixer brief and a second run of the full gates.

| Measure | What it saves | Change |
| --- | --- | --- |
| Type check in the narrow check | A fix round per type defect that today surfaces at the task gate or in review | WP 1; the builder card names the type check on edited modules as a narrow check |
| One line per type error | `mypy.ini.tmpl` sets `pretty = True`, which prints source lines and markers under every error. With `pretty = False` an error is one line | WP 1 |
| Promote review-only rules to checks | Reviewer reading on every stage: the skip list already drops what a passed check enforces | WP 8 |
| Contracts fail at the cause | Debugging tokens: the failure names the condition and the values, so `systematic-debugging` starts from evidence | WP 3 |
| A property in place of its examples | Fewer tests to write, run and review; Hypothesis reports one minimal counterexample. Rule 10 already says this; the `dev` profile keeps it fast in the loop | WP 5 |
| A mutant list for the tester | The tester works from named survivors on changed lines, not from an open brief to break the stage | WP 4 |
| The integrity guard as evidence | The checker reads a script’s output for the gaming cases it now finds by reading the diff | WP 2 |
| One type checker | No second configuration to keep in step, no conflicting diagnostics | WP 1 |
| A faster checker for the loop | [ty’s 1.0 release notes](https://newreleases.io/project/pypi/ty/release/1.0.0) claim the fastest run on 16 of 18 benchmark projects. Worth a spike, not a commitment | WP 1 spike |

### What not to add

- **No contract on every function.** Contracts follow `INV-` rows, error-matrix rows and ports. Anything more is ceremony the agent must read on every edit.
- **No mutation or symbolic run in a gate.** Both are slow and noisy. They belong to the tester, on changed code, from LARGE up.
- **No new reviewer lens.** Every measure here is a script or a config. The review set of each appetite stays as it is.
- **No cheaper model for the checker or the tester.** Their value is independence and judgement. The saving comes from giving them less to read.
- **No formal verification.** Reserve it for a small pure kernel, such as a parser or a mapping engine, and only when a defect there is expensive.

### Independence, at a cost

The adversarial tester is the `implementer` agent on the same model as the builder. A different model for the tester would lower the chance that both share a blind spot, and would raise cost. Decide this from `session-retrospective` data on how often the tester finds what the builder missed, not in advance.

## Assurance profile per project

A project chooses one of three tiers in the setup interview, and the tier decides which concepts are off, advisory or enforced. The tier sits beside the archetype (product, library, doc-only), which keeps deciding the file layout.

### The tiers

| Concept | Script | Standard (default) | Critical |
| --- | --- | --- | --- |
| A one-sentence statement of what done means, before the agent starts | Enforced | Enforced | Enforced |
| Ruff | Enforced | Enforced | Enforced |
| Strict type check | Enforced | Enforced | Enforced |
| The `openspec/` spine and the clarity gate | Off | Enforced | Enforced |
| Layers by import-linter | Off | Enforced | Enforced |
| Test tiers and the coverage gate | Off; one smoke test, advisory | Enforced | Enforced |
| Gherkin scenarios before code | Off | Enforced | Enforced |
| Properties for `INV-` rows | Off | Enforced | Enforced |
| Test and spec integrity guard | Off | Enforced | Enforced |
| Model invariants on the strict Pydantic base | Advisory | Enforced | Enforced |
| icontract on ports and services | Off | Advisory | Enforced |
| Port contract tests | Off | Advisory | Enforced |
| Traceability of `INV-` ids to code | Off | Advisory | Enforced |
| Mutation on changed code | Off | Off | Enforced, by the tester |
| Symbolic run; `formal-reasoning` on rule tables | Off | Off | Advisory |

Advisory means the check runs and reports and never blocks.

### The interview

A new group in `project-setup/references/interview.md`, after the archetype, asks five questions with yes or no answers:

1. Will it be deployed, or run by anyone other than its author?
2. Will other code or another team depend on it?
3. Does it hold data that must stay consistent, or touch money, personal data or access control?
4. Will it live beyond one EPIC?
5. Would a wrong result be expensive to notice or to undo?

All no gives Script. A yes to 3 or 5 gives Critical. Anything else gives Standard. The developer may then move single concepts up or down, each move with a stated reason, and the echo-back shows the resulting gate profile before anything is written.

### The profile file

- The result is one root file, `quality-profile.toml`: the tier, and each override with its reason. It follows decision D2, one file per concern.
- `scaffold.sh` takes the tier as a flag and renders the Makefile’s `CHECKS` list from the profile, so the profile is what runs.
- The Checks block of `AGENTS.md` names the tier in one line.

### Rules

- **Raising a level is always allowed.** Lowering one needs a decision id; the integrity guard of WP 2 treats the profile as a gate config.
- **A Script project is re-assessed** at its second EPIC, its first dependant or its first deployment. This extends the rule of `cosmic-python` that a spike moves into the layers once it is kept.
- **No tier skips the done statement.** Without it the agent defines done.
- **Overrides are for single concepts.** A project with more than three overrides is in the wrong tier.

### Conformance at every stage (WP 11)

Whether the chosen concepts were applied is mostly decidable by script, so it adds no agent:

- `make check-all` runs the checks the profile enforces and reports the advisory ones.
- A script, `scripts/quality/check_profile.py`, fails when an enforced concept has no check in `CHECKS`, or when a check’s config is looser than the tier requires.
- The verifier reads that output as evidence, as it reads the integrity guard’s.
- The judgement that remains goes to the existing lenses: `design` judges whether a contract sits where its invariant needs it; `correctness` judges whether a property says something a wrong implementation would break.

### Setup drift at every EPIC start (WP 12)

- A target, `make check-setup`, compares the repository with its profile and with the pinned toolkit version (`QUALITY_VERSION` and the template version comment of `AGENTS.md`).
- It reports standard files that are missing (`scaffold.sh --dry-run` already lists them), pins that are behind, gate configs that are loosened, and the fan-in and fan-out of each component as an advisory figure.
- The lead runs it in Prepare of the first stage of each EPIC and whenever the toolkit pin changes. A person is asked only when it finds drift.
- It turns the one-off gap assessment of `modernizing-existing-projects.md` into a standing check, and the thirteen dimensions of that rubric gain three: type strictness, contracts in code, and test integrity.

## The review set

The number of reviewers is right; what they have to read is too much. No role is added.

| Appetite | Today | Change |
| --- | --- | --- |
| TINY, SMALL | One run with the `correctness` and `design` lenses; no checker, no tester | None now. Once WP 1, 3 and 8 are in place, the `design` lens here is a candidate for removal; decide from `session-retrospective` data |
| MEDIUM | One run per stage, the epic-end set, the checker, the tester on its condition | The checker also reads the outputs of the integrity guard and the profile check |
| LARGE | As MEDIUM; small stages skip review; the UX lens when screens changed | As MEDIUM; the tester’s report gains the surviving mutants in the critical tier |

Two lens regions grow, in `meaningfy-code-review/SKILL.md`:

- **`design`** gains contract placement: the right home for each invariant, no defensive re-check inside a contracted function, command-query separation.
- **`correctness`** gains property quality: each property would fail on a plausible wrong implementation, and each `INV-` row has its test.

## Formal methods

None is needed as a standing practice in software delivery. Three narrow uses are worth having.

- **Answer set programming and Prolog.** The `formal-reasoning` skill of `meaningfy-architecture` already runs clingo and SWI-Prolog. Use it at PLAN time when the domain logic is a rule table, such as a permission matrix or a validation rule set: it finds conflicts, dead rules and gaps before code exists, and testing rule 8 then tests each row. Critical tier, advisory.
- **Alloy and TLA+.** Only for a design with concurrency or ordering across stores, where a design error would be expensive. A stateful Hypothesis test covers most such cases at code level for far less effort. It stays an architect’s spike, recorded as an ADR.
- **Datalog.** Semgrep and import-linter already apply the idea to the code and its import graph. Building a custom engine is not justified.

## Work packages

Each package is a seed for one Skillery EPIC, sized SMALL or MEDIUM. Paths are relative to `meaningfy-building/skills/` unless a bundle is named.

| WP | Files to change | Change | Done when |
| --- | --- | --- | --- |
| 1 Strict types | `project-setup/assets/templates/root/mypy.ini.tmpl`, `pyproject.toml.tmpl`, `ruff.toml.tmpl`, `Makefile.tmpl` (`typecheck`); `project-setup/references/config-files.md`, `modernizing-existing-projects.md`; `project-setup/SKILL.md` (D4); the `AGENTS.md.tmpl` Checks block; the builder brief template in `epic-delivery` | Strict mypy with the Pydantic plugin; tests type-checked; pyright table removed or aligned; type check named as a narrow check; ratchet for existing repos; ty spike | A scaffolded skeleton passes `make check-all`. A function without annotations fails `make typecheck` with one line. The spike report names the checker to pin |
| 2 Integrity guard | New `project-setup/assets/templates/quality/check_test_integrity.py`; `Makefile.tmpl` (`check-quality`, `CHECKS`); `stage-check/SKILL.md` (Check, item 1); `epic-delivery/references/stage-loop.md` (task gate); `bdd-gherkin/SKILL.md` and `stage-loop.md` (one sign-off rule) | The script, wired into the task gate and the full gates; the checker reads its output; the sign-off conflict resolved | Replayable scenarios, by the convention of `tests/scenarios`: a deleted test, a removed assertion, an edited `.feature`, a lowered `fail_under`, each fails without a decision id and passes with one |
| 3 Contracts in code | `cosmic-python/SKILL.md` (layer contract, test table); `cosmic-python/references/principles-and-anti-patterns.md` (new `BP-CONTRACT-AT-PORT`, `BP-INVARIANT-IN-MODEL`, `AP-CONTRACT-WEAKENED`; `CC-LSP` gets a check); `epic-planning/references/invariants.md` (a *Home* cell per row); `pyproject.toml.tmpl`; new project-setup/assets/templates/`quality/check_invariants.py`; `meaningfy-code-review/SKILL.md` (`design` region) | The eight rules of *Contracts in code*; the scaffold pins icontract; every `INV-` id traced to code | The spike confirms icontract usage on an abstract port, an async service and the production switch. On a sample project, removing a contract fails the guard and an untraced `INV-` id fails `check_invariants.py` |
| 4 Mutation on changed code | `Makefile.tmpl` (`mutate-changed`); `epic-delivery/references/team-and-briefs.md` (tester brief), `stage-loop.md` (ledger row); `meaningfy-core` `test-strategy/references/software.md` (the accepted gap row) | The target; the tester’s report gains a row per surviving mutant; the tool pinned after a three-way spike | On a sample stage with one assertion-free test, the tester report lists the survivor. The run on a domain layer stays near the minute `measuring.md` reports |
| 5 Hypothesis profiles | `project-setup/assets/templates/tests/conftest.py`; `Makefile.tmpl`; `project-setup/references/testing-setup.md`; `cosmic-python/references/testing-checklist.md` (rule 10 names the profiles) | Three profiles, selected by flag per lane | `make test` twice on unchanged code gives the same examples. `make test-fast` runs 25 examples per property |
| 6 Port contract tests | `cosmic-python/references/testing-checklist.md` (rule 5); new project-setup/assets/templates/`quality/check_port_contracts.py`; `Makefile.tmpl` | One shared suite per port, inherited by the fake’s and the real adapter’s test class | A port with no contract class fails the check. A fake that returns the wrong order fails the shared suite |
| 7 Characterisation tests | `project-setup/references/modernizing-existing-projects.md`; `tests/conftest.py` marker map (a `characterisation` folder and lane) | A pinning step before slice 1; removal or conversion at the close | A modernisation EPIC’s first task is the pin; the close lists each golden file as converted or deleted |
| 8 Rules to checks | Skillery `quality/semgrep/rules`; the “Checked by” cells of the catalogue and the checklist; `.importlinter` template | The eight promotions of the table above | The review-only share falls from 18 to at most 14 testing rules and from 24 to at most 20 catalogue entries. Each new rule has a passing and a failing fixture |
| 9 Cost measures | `mypy.ini.tmpl`; the tester brief; `pyproject.toml.tmpl` (test group) | One-line type errors (with WP 1); CrossHair as an optional tester step on contracted pure functions; `beartype`’s import hook as an optional test-only runtime type check | `session-retrospective` shows tokens per stage before and after WP 1 and WP 8 on one real EPIC |

### Packages 10 to 12

| WP | Files to change | Change | Done when |
| --- | --- | --- | --- |
| 10 Assurance profile | `project-setup/references/interview.md` (a new group after the archetype; the echo-back); `project-setup/SKILL.md` (the archetype table gains the tier; D4 to D6 become tier-dependent); `project-setup/scripts/scaffold.sh` (a tier flag; `--minimal` is close to the Script tier); new root template `quality-profile.toml`; `Makefile.tmpl` (`CHECKS` rendered from the profile); `AGENTS.md.tmpl` (the tier line) | The three tiers, the five questions, the profile file and its four rules | Scaffolding each tier gives a skeleton that passes `make check-all`. The Script skeleton has no `openspec/` and no test tiers. Lowering a level without a decision id fails the integrity guard |
| 11 Conformance check | New `project-setup/assets/templates/quality/check_profile.py`; `Makefile.tmpl`; `stage-check/SKILL.md` (what the checker reads); `meaningfy-code-review/SKILL.md` (the two lens regions) | The profile check in the full gates; the lens extensions | Removing an enforced check from `CHECKS` fails `check_profile.py`. A reviewer run on a sample stage reports a misplaced contract under `design` |
| 12 Setup drift check | `Makefile.tmpl` (`check-setup`); `project-setup/references/modernizing-existing-projects.md` (sixteen dimensions; the check as the standing form of the assessment); `epic-delivery/references/stage-loop.md` (Prepare of stage 1) | The target and its report; the lead’s step in Prepare | On a repo scaffolded at an older toolkit version, the report lists each outdated pin and each missing file in one line apiece, and nothing on a current repo |

### Further changes to project-setup resources

These follow from the packages above and are easy to miss:

- **`assets/openspec-schema/meaningfy/templates/design.md`:** the invariants row gains a *Kind* cell (state or history) and a *Home* cell (the aggregate, and the validator, contract or test that carries it).
- **`references/modernizing-existing-projects.md`:** the sequence *Adopting the shared checks* gains a strict-typing step with the ratchet, and the plan gains the characterisation step before the first slice that moves code.
- **`references/testing-setup.md`:** the Hypothesis profiles, the `characterisation` lane and the port contract suites.
- **`references/config-files.md`:** the suppression rule extended to `type: ignore`, and the profile file.
- **`assets/templates/docs/modules/ROOT/pages/develop/testing.adoc`:** the project page that points to these rules.
- **`references/ci-and-infra.md` and the CI templates:** unchanged. CI stays a light lint and the local gates stay the merge gate.

### Order

1. **WP 1 and WP 5** first: config only, no method change, immediate effect.
2. **WP 2** next, once the owner has ruled on scenario sign-off. It protects everything that follows.
3. **WP 3 and WP 6** together: contracts on ports and the shared suite are two halves of `CC-LSP`.
4. **WP 8** after WP 3, since two promotions depend on contracts and strict types.
5. **WP 4** once the owner has reopened the mutation decision.
6. **WP 7 and WP 9** when convenient.

WP 10 starts in parallel with WP 1, because the tier decides which of the later packages a project receives. WP 11 and WP 12 follow WP 2, whose guard they reuse. The ideas of *Ideas from the source literature* ride with the package each row names.

### Constraints every package keeps

- Gates print results, not logs: each new script prints `file:line: what: reason` and nothing on success.
- Local gates remain the merge gate; nothing here depends on CI.
- Each new rule cites its catalogue id and never restates it (`PR-SSOT-DRY`).
- Each change to a skill ships with a replayable scenario, by the convention of `tests/scenarios`.
- No change adds bulk to a skill’s `SKILL.md`: detail goes into `references/`.

## Ideas from the source literature

Eleven ideas from four sources sharpen the work packages; none needs a package of its own. The toolkit columns come from a keyword search of `meaningfy-building` and `meaningfy-architecture`.

| Source | Idea | In the toolkit today | Change | Lands in |
| --- | --- | --- | --- | --- |
| Meyer | **Command-query separation.** A function either changes state or returns a value | Not named | New catalogue entry `BP-COMMAND-QUERY`. Contract conditions call queries only, so checking a contract never changes state | WP 3 |
| Meyer | **Non-redundancy.** A routine’s body never re-tests its own precondition | `AP-DUP-VALIDATION` covers call sites only | The `design` lens treats a defensive check inside a contracted function as a finding | WP 3 |
| Meyer | **Blame.** A broken precondition is the caller’s bug, a broken postcondition the supplier’s | Not named | The fixer brief names the side to change. A Semgrep rule bans catching a contract violation | WP 3, WP 8 |
| Meyer | **No hidden clauses.** The caller can check every precondition itself | Not named | A precondition refers only to arguments and public queries of the port | WP 3 |
| Meyer | **The contract is the documentation.** A class is read through its signatures and assertions | Ports are read as source | A target prints each port’s signatures with their contracts; a builder’s brief carries that view in place of the adapter source | WP 3, WP 9 |
| Liskov and Wing | **History constraints.** Some properties hold over sequences of states, not single states: a status only moves forward, a value object never changes | `invariants.md` lists write paths; no kind | Each `INV-` row gets a kind, state or history. A history row is tested by a stateful property and written as a postcondition over the old value. Value objects are frozen | WP 3 |
| Liskov and Wing | **Exceptions belong to the contract.** An implementation raises nothing its supertype does not allow | `BP-EXCEPTIONS-MODULE` places exceptions; no port declares its set | Each port names the exceptions it may raise; the shared contract suite of WP 6 tests them on fake and real | WP 6 |
| Martin | **Humble object.** Code that is hard to test stays too thin to need testing | `AP-LOGIC-IN-EDGES`, review only | A lower complexity ceiling for `entrypoints/` and `adapters/` than for the rest, as a second Ruff pass. A deterministic proxy for the rule | WP 8 |
| Martin | **Stable dependencies and stable abstractions.** Depend towards what changes least; what many depend on should be abstract | Layers and tiers are enforced; stability is not measured | The setup check reports fan-in and fan-out per component from the import graph, advisory only | Setup check |
| Percival and Gregory | **The aggregate is the consistency boundary.** One aggregate, one repository, one transaction | Not named; `services/` own transactions | The home of an `INV-` row is an aggregate. An invariant inside one aggregate is a model validator. One that spans two is a service postcondition or an event, never a validator. Worked example 1 of `invariants.md` is the second kind | WP 3 |
| Percival and Gregory | **High gear and low gear.** Most tests drive the service layer through fakes; domain tests are kept for the rules themselves | Testing rules 19 and 22 limit duplication across tiers | State the default in the per-layer test table: a use case is proven at the service layer, a rule in the model. Fewer tests break when an agent refactors the domain | WP 3 |

### Considered and left out

- **Event sourcing, a message bus and CQRS as defaults.** They pay off only where workflows cross aggregates. They stay architecture decisions, each with an ADR.
- **The component cohesion principles** (reuse, common closure, common reuse). They guide how to split packages; no check enforces them, and `PR-COMPONENT-FIRST` already covers the practice.
- **Unit of Work as a mandatory pattern.** The rule it carries, a use case commits once or not at all, is worth a stateful test where a project has transactions; the pattern itself is a design choice.

## Risks and open questions

### Decisions for the owner

- [ ] **Scenario sign-off.** `bdd-gherkin` requires a recorded developer sign-off before build; `stage-loop.md` says the developer is not asked (R-0033). Which stands? Recommendation: the scenarios are fixed with the developer at the PLAN gate, delivery asks for no second sign-off, as R-0033 says, and the integrity guard makes any later scenario change visible and decision-bound.
- [ ] **Mutation testing.** `test-strategy` records the dropped weekly runs as an accepted gap. WP 4 reopens it in a different form: on changed code, by the tester, read by the lead. Accept or keep the gap.
- [ ] **Contracts in production.** On, off, or preconditions only. Recommendation: on in tests always; per project in production, as a `DEC-`.
- [ ] **A different model for the tester.** Decide from retrospective data after WP 4.

* [ ] **The tiers.** Three tiers named Script, Standard and Critical, with Standard as the default and the levels of the tier table. Confirm the names, the default and any cell you would set differently.
* [ ] **The design lens on small changes.** Keep it, or drop it for TINY and SMALL once WP 1, 3 and 8 are in place. Decide from retrospective data.

### Risks

| Risk | Mitigation |
| --- | --- |
| Strict typing floods an existing repository with errors | The ratchet: per-module overrides that may only shrink; new modules strict from day one |
| LinkML-generated code is not strictly typed | Type it in the generator, or exclude the generated modules with a decision id |
| icontract details differ from the illustration (abstract methods, async, the production switch) | WP 3 starts with a spike; the snippets here are not normative |
| Contracts duplicate Pydantic validation | Rule 1 and rule 4 of *Contracts in code*; the `design` lens cites `AP-DUP-VALIDATION` |
| The integrity guard blocks legitimate test refactors | A decision id lifts it; the guard reports, the lead decides |
| Mutation runs are slow or noisy | Changed modules only, the layer’s own tests first, equivalent mutants marked with a reason |
| CrossHair is classified alpha on PyPI; fermut and irradiate are young | All three stay optional or behind a spike; nothing gates on them |
| ty reports more than mypy on the same code and runs no mypy plugins | Spike on two real repositories before any switch |

### Limits of this analysis

- **Read in full:** `project-setup`, `cosmic-python` with its catalogue and testing checklist, `bdd-gherkin`, `clarity-gate`, `stage-check`, `meaningfy-code-review`, `test-driven-development`; `epic-delivery`’s stage loop and tester brief; `epic-planning`’s invariants reference; `test-strategy`’s software matrix; the scaffold’s `mypy.ini`, `ruff.toml`, `pytest.ini`, `.importlinter`, `pyproject.toml`, `conftest.py`, `AGENTS.md` and the Makefile’s validation targets; the interview, modernisation and CI references of project-setup; and the formal-reasoning skill.
- **Searched by keyword only:** the remaining skills of both bundles.
- **Not available:** Skillery’s `quality/` folder with the Semgrep rules, so every “Checked by” claim is taken from the catalogue’s own column. `guardrails`, `scaffold.sh` and the workflow file’s full content were not read, nor were the agentic and spine references of project-setup.
- **Not run:** no configuration in this handover was executed against a repository.

### Sources

- [icontract](https://github.com/Parquery/icontract) and [icontract-hypothesis](https://github.com/mristin/icontract-hypothesis)
- [CrossHair: kinds of contracts](https://crosshair.readthedocs.io/en/latest/kinds_of_contracts.html) and its [PyPI listing](https://simple-repository.app.cern.ch/project/crosshair-tool)
- [ty 1.0.0 release notes](https://newreleases.io/project/pypi/ty/release/1.0.0), [ty: coming from mypy or pyright](https://docs.astral.sh/ty/coming-from-mypy-or-pyright/), and a [ty migration guide](https://docs.kanaries.net/topics/Python/ty-1-0-migrate-from-mypy)
- [mutmut](https://github.com/boxed/mutmut), [fermut](https://pypi.org/project/fermut/), [irradiate](https://pypi.org/project/irradiate/)
- [beartype import hooks](https://beartype.readthedocs.io/en/stable/api_claw/)
- Looked up through papers, course notes and summaries found by search, not read in full: Meyer, *Object-Oriented Software Construction* (Design by Contract); Liskov and Wing, “A Behavioral Notion of Subtyping”; Martin, *Clean Architecture*; Percival and Gregory, *Architecture Patterns with Python*.

* For the literature section: Meyer, [“Applying Design by Contract”](https://www.kth.se/social/files/59526bfb56be5b4f17000807/meyer-92-contracts.pdf) (1992) and [course slides on its principles](https://www.eecs.yorku.ca/course_archive/2014-15/F/3311/slides/15-DesignContract.pdf); Liskov and Wing, [“A Behavioral Notion of Subtyping”](https://www.cs.columbia.edu/~wing/publications/LiskovWing94.pdf) (1994) and the [Liskov substitution principle](https://en.wikipedia.org/wiki/Liskov_substitution_principle) article; a [summary of *Clean Architecture*](https://gist.github.com/ygrenzinger/14812a56b9221c9feca0b3621518635b); the [summary table of *Architecture Patterns with Python*](https://www.oreilly.com/library/view/architecture-patterns-with/9781492052197/app01.html).
