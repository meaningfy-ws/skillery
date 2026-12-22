# Code Principles, Best-Practices & Anti-Patterns Catalogue

> **Single source of authority:** `cosmic-python` owns this catalogue. Every other skill, agent or
> binding **cites an entry by its id** (`cosmic-python:AP-DICT-AS-MODEL`) and never restates the rule
> text.

## Principles (the named "why")

| id | Principle | Statement | Checked by |
|---|---|---|---|
| `PR-SURVEY-FIRST` | read-neighbours-before-implementing | Before writing a new file, class or function, read the sibling files in the target package and search for existing constants, enums, models, helpers. Decide **reuse / extend / refactor-to-fit** first. New code fits the existing code, never beside a near-duplicate. | review only, because it leaves no trace |
| `PR-SSOT-DRY` | single-source-of-truth-&-DRY | Any fact, constant, mapping or rule has exactly one home; everything else reads, derives or cites it, in code, config (one version source) and docs. | review only, because duplication needs a reader |
| `PR-MODELS-OVER-DICTS` | prefer-models-over-dicts | A structured payload that crosses a function or file boundary or is returned to a caller is a **Pydantic model**, not a raw dict. Raw dicts stay at an adapter's I/O edge and are converted promptly. | Semgrep `mfy-dict-as-model` (partial: report-only) |
| `PR-REUSE-COMPACT` | design-for-reuse-and-compactness | Prefer the smallest correct, reusable shape: lift shared logic to a common home; collapse near-duplicates into one parameterised form. A small enabling refactor is part of the task, not scope creep. | review only, because duplication needs a reader |
| `PR-COMPONENT-FIRST` | organise-by-component-for-larger-projects | A larger project is **component-first** (layout in `SKILL.md`), plus one **`core`/`commons`** component that every other may import (it imports none). Layers live *inside* each component, never the reverse. Import-linter enforces it (`project-setup`). | import-linter, the tier and layer contracts |
| `PR-CONFIG-DECOUPLED` | config-consumption-decoupled-from-source | Code consumes configuration **without knowing where the value comes from**: typed config classes whose fields resolve through an injected resolver, keyed by the field name. **Mandated when a project has settings**, skipped when it has none. `project-setup`'s settings pattern is the starting point; the *principle* is mandatory, not the *impl*. | Ruff `TID251` |

## Best-practices (the "do")

| id | Practice | Checked by |
|---|---|---|
| `BP-CONSTANTS-ENUMS` | Define every symbolic identifier (structural keys, status values, media types, method names) as a constant or enum **in one shared module**, in **any** layer. | Ruff `PLR2004`; Semgrep `mfy-free-string-key` (partial: report-only) |
| `BP-VALIDATE-AT-BOUNDARY` | Validate input **once** at the trust boundary (entrypoint or service entry); rely on typed contracts internally. Re-validate only for an explicit security reason. | review only, because placement is a judgement |
| `BP-COVERAGE-PER-LAYER` | Target **≥80% coverage, measured per layer** — a repo can pass overall while `models/` is under-tested. Test the branches, not the steps. Coverage reports gaps against the scenarios; never add a test only to raise the number. | make `test` (partial: per layer is reviewed) |
| `BP-IDIOMATIC-SMALL` | Prefer idiomatic small snippets; respect licences (`AP-VERBATIM-EXTERNAL`). | review only, because licence is not visible |
| `BP-DOMAIN-REVEALING-NAMES` | Name modules/classes/functions for the **domain/product thing** they hold. Pattern allusions are fine (`…_unit_of_work`), but never bare abstractions (`AP-GENERIC-MODULE-NAMES`). | ls-lint (partial: only five banned names) |
| `BP-EXCEPTIONS-MODULE` | Exceptions live in a module named **`exceptions.py`**, never `errors.py` or inside a logic module. Place per layer by *kind*: domain/invariant errors in models, I/O/operational errors in adapters, use-case/business errors in services; or one shared module for a small component. **Check `core`/`commons` first**: reuse an exception before minting a local one. | ls-lint; Semgrep `mfy-exception-outside-exceptions-module` (partial: other bases are reviewed) |
| `BP-CONSTANTS-HOME` | A couple of small reusable constants can live in the package `__init__.py`; don't manufacture a `constants.py` for them. Shared **domain vocabulary** is a *maintained resource* in `core`/`commons`, not an inline dict in an adapter (`PR-SSOT-DRY`). | review only, because placement is a judgement |
| `BP-ABC-INTERFACES` | An abstract interface is an `abc.ABC` named `<Thing>ABC`, or a `typing.Protocol` where structural typing fits, and lives in `adapters/`; each implementation is named for what it wraps (`RepositoryABC` → `MongoDBRepository`). | review only, because a judgement on responsibilities |
| `BP-INJECT-ADAPTERS` | A service takes each adapter as a parameter typed by the adapter's `<Thing>ABC`, so a test passes a fake. It may default the parameter to the production implementation (`loader = loader or PackageLoader()`), its only concrete import. | Semgrep `mfy-adapter-built-in-service` (partial: the parameter's type is reviewed) |
| `BP-STRICT-BASE-MODEL` | The shared Pydantic base in `core`/`commons` rejects unknown fields and validates on assignment (`extra="forbid"`, `validate_assignment=True`). Code reads field names through the model (`fields(Model).x`). | Semgrep `mfy-model-not-on-strict-base` (partial: the base's settings and field reads are reviewed) |

## Anti-patterns (the ❌ "don't" — smell → fix)

| id | ❌ Smell | ✅ Fix | Why | Checked by |
|---|---|---|---|---|
| `AP-DUP-CONST` | The same structural constants defined in more than one sibling module | Lift to one shared module and import everywhere | Refactoring is fragile; the copies drift | review only, because duplication needs a reader |
| `AP-DICT-AS-MODEL` | A raw dict literal that *is* a structured contract crossing a boundary — `{"head": {"vars": []}, ...}`, or an entrypoint return `return {"uid": id, "dataset_name": n}, 200` | Define a Pydantic model; build it from named fields; return the model | Hidden schema, magic keys, no validation | Semgrep `mfy-dict-as-model` (partial: report-only) |
| `AP-FREESTR-ANYLAYER` | Free/magic strings **anywhere** — dict keys, `hasattr(o,"name")`, `if kind == "resource"` — including in `adapters/` and `entrypoints/` | Constants/enums/model fields in one home | Intent hidden, refactor-fragile | Ruff `PLR2004`; Semgrep `mfy-free-string-key` (partial: report-only) |
| `AP-MISPLACED-SHARED-INFRA` | Reusable infrastructure (a connection pool) buried inside one adapter | Place it where it can be reused; import it back | New consumers re-implement or import sideways | review only, because placement is a judgement |
| `AP-VERBATIM-EXTERNAL` | Large verbatim chunks of external-library code pasted in | Prefer idiomatic small snippets; respect the licence | Licensing risk; opaque maintenance | review only, because licence is not visible |
| `AP-DUP-VALIDATION` | The same validation duplicated across many call sites | Validate once at the boundary (`BP-VALIDATE-AT-BOUNDARY`) | Drift; rules diverge silently | review only, because duplication needs a reader |
| `AP-IO-IN-MODELS` | I/O or framework imports in `models/` | Move to `adapters/`, inject via DIP | Models untestable in isolation | import-linter, a forbidden contract; Semgrep `mfy-io-in-domain` (partial: unlisted clients are reviewed) |
| `AP-LOGIC-IN-EDGES` | Business rules in `adapters/`/`entrypoints/` | Move to `services/`/`models/` | Logic scattered, untestable | Ruff `C901` (partial: ceiling 5 on edges; placement is reviewed) |
| `AP-CROSS-VARIANT-IMPORT` | Parallel variants importing each other; `core` importing outward; DAG/tools→main reversed | Share via `core`; keep `core` inward-looking; DAG/tools→main one-way only | Cycles, tangled units | import-linter, the tier and layer contracts |
| `AP-GENERIC-MODULE-NAMES` | `port.py`, `factory.py`, `utils.py`, `helpers.py`, `manager.py` — abstraction-only names | Name for the domain thing held (`graph_store.py`), per `BP-DOMAIN-REVEALING-NAMES` | Must open the file to learn it | ls-lint (partial: only five banned names) |
| `AP-OVER-FRAGMENTATION` | Many tiny single-purpose files splintering one cohesive concern | Consolidate into fewer cohesive modules (`PR-REUSE-COMPACT`) | Navigation tax | review only, because cohesion needs component names |
| `AP-PARALLEL-LAYOUTS` | One package mixing component-first **and** layer-first organisations | Pick one — component-first for larger projects (`PR-COMPONENT-FIRST`); finish the migration | Unclear where things live | review only, because cohesion needs component names |
| `AP-EXCEPTIONS-EMBEDDED` | Exceptions defined inside a logic module or in `errors.py` | Move to `exceptions.py` per `BP-EXCEPTIONS-MODULE` | Exceptions get lost | ls-lint; Semgrep `mfy-exception-outside-exceptions-module` (partial: other bases are reviewed) |
| `AP-SPARQL-FROM-STRINGS` | A SPARQL query built by f-string, `+`, `%` or `.format` from a variable or an IRI | Bind values through the store's query API, or a query builder | Injection and escaping defects | Semgrep `mfy-sparql-built-from-strings` (partial: `+=` and `join` are reviewed) |

## Clean code and SOLID

These numbers are Meaningfy's and win over the book rule sets' (function size, extraction, nesting).

| id | Rule | Checked by |
|---|---|---|
| `CC-NAMES` | Names reveal intent: `calculate_customer_tier()`, not `calc_tier()`. For modules and classes see `BP-DOMAIN-REVEALING-NAMES`. | review only, because meaning is not visible |
| `CC-SMALL-FUNCTIONS` | A function does one thing and aims to stay under 25 lines; if describing it needs "and", split it. | Ruff `C901`, `PLR0912`, `PLR0913`, `PLR0915`; make `clean-code` |
| `CC-NO-MAGIC-STRINGS` | No raw literal for a symbolic value; use a constant or an enum (`BP-CONSTANTS-ENUMS`, `AP-FREESTR-ANYLAYER`). | Ruff `PLR2004` |
| `CC-SHALLOW-NESTING` | At most three levels of nesting in a function; deeper, extract a function or return early. | review only, because the nesting rule is preview-only |
| `CC-EXTRACT-THRESHOLD` | Two or three similar lines stay; five or more are extracted into one parameterised form; four is a judgement call (`PR-REUSE-COMPACT`). | review only, because duplication needs a reader |
| `CC-SRP` | One reason to change per class or function; a second reason means a split. | review only, because a judgement on responsibilities |
| `CC-OCP` | Extend with a new class or strategy, not with a new branch in existing code. | review only, because a judgement on responsibilities |
| `CC-LSP` | A subclass keeps its base's contract; an override that breaks expected behaviour is a defect. | make `test`; make `check-port-contracts` (partial: behaviour beyond a port's contracts and suite is reviewed) |
| `CC-ISP` | Interfaces are small and cut to what each client uses; no "fat" abstract base. | review only, because a judgement on responsibilities |
| `CC-DIP` | Depend on the abstract interface and inject the implementation: the layer contract (`BP-ABC-INTERFACES`, `BP-INJECT-ADAPTERS`). | Semgrep `mfy-adapter-built-in-service` (partial: the parameter's type is reviewed) |

## Cross-links (cite, don't restate)

ADR template → `architecture`; domain model and `make generate-models` → `conceptual-modelling`; lightweight check → `clarity-gate`.
