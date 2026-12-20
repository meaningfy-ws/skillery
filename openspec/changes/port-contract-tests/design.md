> Derives from: `port-contract-tests` (EPIC, `proposal.md`)

## Context

Rule 5 of `testing-checklist.md` is review only (200 bytes, lines 19 to 20). `check_contracts.py`
sets the style: standard library, `file:line: entry: reason`, exit 0/1/2. `assurance-profile`'s
registry has the row `port-contract-tests method - off advisory enforced` (its D-1).

## Goals / Non-Goals

**Goals:** DEC-1 to DEC-11. **Non-Goals:** Protocol ports; whether a test class overrides a
contract test to weaken it (`integrity-guard`); the `CC-LSP` cell.

## Decisions

### D-1 Inputs and index (DEC-2)
`check_port_contracts.py PACKAGE TESTS` (the target passes `$(PACKAGE_NAME) $(TEST_PATH)`) parses
every `*.py` under both into one index: class name → file, line, base names (last dotted part,
subscript stripped), abstract flag (name ends `ABC` or a method carries `abstractmethod`), exempt
flag (DEC-5: the line above `class` or its first decorator is a comment matching
`\b(DEC|D|ADR)-\d+\b`). "Reaches X" means X is in the transitive base chain by name.

### D-2 What is checked (DEC-1, DEC-3, DEC-4)
1. A *port* is a class in PACKAGE under a folder named `adapters`, named `<Thing>ABC`, reaching
   `ABC` or declaring `metaclass=ABCMeta`. Each port needs `<Thing>Contract` in TESTS.
2. An *implementation* is a non-abstract, non-exempt class in PACKAGE or TESTS, not named `Test*`
   or `*Contract`, reaching a port. Each needs `Test<Implementation>` in TESTS reaching the port's
   contract.
3. Each name listed under a Google-style `Raises:` section of a port's abstract method (one
   `Name:` per indented line) needs a call whose function's last name is `raises`, with that name
   as first argument or tuple element, in the contract or a class it reaches.

### D-3 Help text carries the example (DEC-10)
The module docstring, printed by `--help`, holds the seed's 12-line `OrderRepositoryContract`
example, the `Raises:` form and the exemption comment. No prose file restates it.

### D-4 Wiring (DEC-6, DEC-11)
`tiers.tsv`: the row becomes `port-contract-tests make check-port-contracts off advisory enforced
Port contract tests`, moved directly after `layers`. `Makefile.tmpl`, after `check-architecture`:

```make
check-port-contracts: ## Check each port has a shared contract suite (quality-profile.toml)
	@ python3 scripts/quality/check_port_contracts.py $(PACKAGE_NAME) $(TEST_PATH)
```

`scaffold.sh` renders the script beside `check_contracts.py` (code archetypes only).

### D-5 Rule 5 (DEC-7, DEC-10)
Lines 19 to 20 become, 199 bytes against 200:

```text
5. For each own port, one fake, not mock stubs; fake and real adapter inherit one shared
   suite that proves each exception named in the port's `Raises:`.
   *Checked by:* `check_port_contracts.py`
```

Byte sums: `cosmic-python` +199 −200 = −1; `project-setup` prose 0 (the script and templates are not
counted).

## Algorithm / approach

Index (D-1) → ports → contracts → implementations → test classes → `Raises:` names; findings sorted
by file and line; read-only, safe to retry. Example: port `OrderRepositoryABC` with
`FakeOrderRepository` in `adapters/` and `MongoOrderRepository` exempt by `# DEC-4` gives one
finding, `adapters/order_repository.py:9: FakeOrderRepository: no TestFakeOrderRepository class
inheriting OrderRepositoryContract`.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Name the contract `Test…` or put it in `test_*.py` | `<Thing>Contract` in `<thing>_contract.py` | pytest runs it alone on the abstract fixture |
| Import project modules to inspect classes | `ast` only | needs the project's dependencies; runs its code |
| Assert what the fake happens to do | assert the port's signature and docstring | RISK-3 |
| Skip a real adapter's test class | the DEC-5 exemption | testing rule 14 |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | Exit 0 if and only if stdout is empty | holds: complete tree; breaks: a success message | create, update, replace, delete, bulk or import: any tree, one property over all; internal: none | `test_quiet_iff_clean` over every case of `CASES` |
| INV-2 | After exit 0, each non-exempt implementation of a port has a test class reaching its contract | breaks: a second adapter added untested, exit 0 | create: implementation added; update: test class base renamed; replace: contract module rewritten without the class; delete: test class removed; bulk or import: none; internal: none | `test_new_implementation_untested`, `test_test_class_base_renamed`, `test_contract_class_missing`, `test_test_class_removed` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| PACKAGE or TESTS missing | `is_dir` | exit 2, `cannot read <path>` on stderr |
| A module does not parse | `SyntaxError` | exit 2, `<file>:<line>: cannot parse` on stderr |
| No `adapters` folder | no port | exit 0, nothing printed |
| Port with no implementation | D-2.1 | its contract is still required |
| Abstract subclass of a port | abstract flag | not an implementation; its subclasses are |
| Fake defined under `tests/` | D-2.2 scans TESTS | needs its test class like any fake |
| `pytest.raises((A, B))` or `raises(A)` | D-2.3 | A and B count |
| Two classes with one name | by-name index | the first by sorted path wins; RISK-2 |
| Advisory finding in Standard | `check-all` | one warning, exit 0 (`assurance-profile` D-2) |

## Risks / Trade-offs

- **RISK-1** Critical projects with many ports fail at once. Medium, low. Accept: DEC-5 exemption.
- **RISK-2** Name matching misses aliases or collides on duplicates. Medium. Accept: a miss is a
  finding; a collision is rare in one package.
- **RISK-3** A suite encodes the fake's quirks. Medium. Anti-pattern row; reviewer's correctness lens.
- **RISK-4** A numpy-style `Raises` section is not read, so its exceptions go unchecked. Low.
  Accept: Google style only, stated in `--help`.
- **RISK-5** Standard's `ADVISORY` stops being empty, against `assurance-profile` INV-2's test.
  Certain. Task 2.1 updates that test's expected list.
- **RISK-6** `assurance-profile` DEC-11 says `scaffold.sh` does not change; installing a script
  adds one render line, as `integrity-guard` does. Low. Accept.

## Open Questions

None.
