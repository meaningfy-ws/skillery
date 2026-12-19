# Q&A record: port-contract-tests

Secondary, never groomed or deleted; `proposal.md` is the primary truth. Shaped on 2026-12-19 by a
planner subagent of the coding-contracts initiative, which could not ask the owner. Answers marked
**owner** come from the owner's decisions of 2026-12-19 in the shared brief; the planner's
recommendations were adopted by the lead for the owner on 2026-12-19 (brief, decision 15).

## Inputs read

- `inputs/seeds/handover.md` (verbatim seed): WP 6 section, gap G6, the WP 6 row, the Liskov and
  Wing row "Exceptions belong to the contract", the tier table, "Where each check runs".
- The initiative brief (owner decisions 1 to 9, economy rules, shared-file owners, no-gos).
- `skills/cosmic-python/references/testing-checklist.md` (rule 5 and its "Checked by" cell).
- `skills/cosmic-python/SKILL.md` (adapters hold interface, implementation and fake; the per-layer
  test table) and `references/principles-and-anti-patterns.md` (`BP-ABC-INTERFACES`,
  `BP-EXCEPTIONS-MODULE`, `CC-LSP`).
- `skills/project-setup/references/testing-setup.md`, `assets/templates/tests/` (tier folders,
  markers by path), `assets/templates/root/pytest.ini` (`pythonpath = .`, `testpaths = tests`),
  `assets/templates/root/Makefile.tmpl` (`check-architecture`, `check-quality`, `CHECKS`),
  `assets/templates/quality/check_contracts.py` (the style to follow), `scripts/scaffold.sh`
  (renders `quality/*.py` into `scripts/quality/`; layers `domain adapters services`).
- `tests/test_quality.py` (TC-07 tests `check_contracts.py` as a script) and
  `openspec/specs/quality-checks/spec.md`.

Seed references verified against the worktree: rule 5 text, `BP-ABC-INTERFACES` naming
(`<Thing>ABC` in `adapters/`), `BP-EXCEPTIONS-MODULE`, `CC-LSP` "review only", `Makefile.tmpl`
`CHECKS`. Correction: the scaffold's model layer is `domain/`, not `models/` (the seed says so too).

## Q: Which failure case does this EPIC answer?
- Asked because: failure-first (`AGENTS.md`).
- Answer (owner, brief decision 7): the seed's gap G6, "Fakes are not proven against the port".
- → DEC-8

## Q: Does the shared suite depend on icontract?
- Asked because: WP 3 and WP 6 are "two halves of `CC-LSP`" in the seed's order.
- Answer (owner, the assignment): no; plain pytest inheritance. Runtime contracts are `contracts-in-code`.
- → DEC-1

## Q: How does a tier treat the port contract check?
- Asked because: the seed's tier table sets the concept per tier.
- Answer (owner, brief decision 3): Script off, Standard advisory, Critical enforced; the check joins
  `CHECKS` through `assurance-profile`'s profile, so this EPIC starts after it is archived. It runs in
  the full gates only, per the seed's "Where each check runs" table.
- → DEC-6

## Q: How is the shared suite shaped and named?
- Asked because: the seed sketches it; pytest must not collect the base class, and the real
  adapter's test lives in another lane.
- Answer (adopted by the lead for the owner, 2026-12-19): one plain class `<Thing>Contract` per port in
  `tests/unit/<pkg>/adapters/<thing>_contract.py` (no `test_` file prefix, no `Test` class prefix, so
  pytest does not collect it), with an abstract fixture. The fake's test class `Test<Fake>` in
  `tests/unit/`, each real adapter's `Test<Adapter>` in `tests/integration/`, inherit it.
  Not: one parametrised fixture over all implementations, which would pull the real adapter into the
  unit lane.
- → DEC-1, DEC-2

## Q: How does the check find what it checks?
- Asked because: the script must be fast, standard-library and safe to run without the project's
  dependencies.
- Answer (adopted by the lead for the owner, 2026-12-19): statically, by parsing (`ast`), never importing project code; matching by class
  name, the last dotted part of a base. A port is an `abc.ABC` subclass named `<Thing>ABC` in a
  module under an `adapters/` folder of the package; an implementation is a non-abstract class that
  names the port among its bases, the fake included; its test class is `Test<Implementation>` under
  `tests/` naming `<Thing>Contract` among its bases. Output and exit codes as `check_contracts.py`.
- → DEC-2

## Q: How does a port name the exceptions it may raise?
- Asked because: the Liskov and Wing row lands in WP 6; `BP-EXCEPTIONS-MODULE` places exceptions,
  but no port declares its set.
- Options: (A) a `Raises:` section in each abstract method's docstring; (B) a class attribute tuple
  on the port; (C) the contract class alone lists them.
- Answer (adopted by the lead for the owner, 2026-12-19, recommendation A): the docstring is what a builder already reads on the port; the
  check reads it and fails a named exception that no `pytest.raises` in the `<Thing>Contract` class
  names. B adds code the builder reads for the same strength; C hides the set from the port.
- → DEC-3

## Q: Are `typing.Protocol` ports checked?
- Asked because: `BP-ABC-INTERFACES` allows a `Protocol` where structural typing fits; a Protocol has
  no subclasses a static check can find.
- Answer (adopted by the lead for the owner, 2026-12-19): no. Rule 5 still asks for the shared suite; a Protocol port stays review only.
- → DEC-4

## Q: What about a real adapter whose backend cannot run in any lane?
- Asked because: an adapter over a paid SaaS API may have no container; a test class that always
  skips would be a quarantine without an end (testing rule 14).
- Answer (adopted by the lead for the owner, 2026-12-19): a comment naming a decision (`DEC-n`, `D-n`, `ADR-n`) on the line directly
  above the adapter class exempts it, the convention `check_contracts.py` already uses.
- → DEC-5

## Q: Who sets rule 5's "Checked by" cell, and `CC-LSP`'s?
- Asked because: `rules-to-checks` owns the "Checked by" cells (brief, shared files); economy rule 3
  says a rule promoted to a check deletes its reviewer text.
- Answer (adopted by the lead for the owner, 2026-12-19): this EPIC rewrites rule 5 and sets its own cell to the script, since it lands the
  check; `CC-LSP`'s cell stays with `rules-to-checks`, which starts after this EPIC and cites it.
- → DEC-7

## Q: Does the scaffold ship an example port?
- Asked because: a fresh skeleton has empty `adapters/` packages; the check passes vacuously.
- Answer (adopted by the lead for the owner, 2026-12-19): no (YAGNI). The proof is fixture trees in skillery's `tests/test_quality.py`.
- → DEC-9

## Test-scenario interview (drafted from the seed's "Done when")

| # | Scenario | Expected |
|---|---|---|
| S1 | A port `OrderRepositoryABC` with no `OrderRepositoryContract` | the check exits 1, `file:line: OrderRepositoryABC: no contract class` |
| S2 | A fake implementing the port with no test class inheriting the contract | exit 1, naming the fake |
| S3 | A real adapter with no test class | exit 1; with a decision comment above its class, exit 0 |
| S4 | Port, contract, fake and real adapter test classes all present | exit 0, no output |
| S5 | A fake whose `list` returns orders in the wrong order | the shared suite fails on the fake's test class |
| S6 | A port method naming `OrderNotFound` under `Raises:` with no `pytest.raises(OrderNotFound)` in the contract | exit 1, naming the exception |
| S7 | A `typing.Protocol` port with no contract | exit 0 (out of scope, DEC-4) |
| S8 | An abstract intermediate subclass of the port | not counted as an implementation |
| S9 | The package path cannot be read | exit 2, a message on stderr |
| S10 | Standard tier with a finding; Critical tier with the same finding | Standard reports and passes the gate; Critical fails it |

## Invariants interview

- **INV-a, the quiet gate.** For any tree, the check exits 0 if and only if it prints nothing to
  stdout. Holds: a complete tree, exit 0, empty output. Breaks: a script that prints "all ports
  checked" on success, or exits 0 after printing a finding.
- **INV-b, complete coverage.** After the check exits 0, every non-exempt concrete subclass of a
  checked port has at least one test class inheriting the port's contract. Holds: S4. Breaks: a
  second real adapter added without a test class while the check still exits 0.
- An implementation raises only the exceptions its port names: not an invariant of this EPIC's
  code; it is what the shared suite tests in a user project, on the triggers it names.

## Risk interview

| Id | Risk | Likely | Bad | Response |
|---|---|---|---|---|
| RISK-1 | A Critical project with many ports fails at once when the check lands | medium | low | accept: Standard is advisory; Critical adopts on its next EPIC with the exemption comment where needed |
| RISK-2 | Name matching misses an aliased import or a generic base (`RepositoryABC[T]`) | medium | medium | mitigate: match the last dotted name and strip subscripts; a miss is a false finding, never a silent pass |
| RISK-3 | A shared suite asserts what the fake does, not what the port promises, and the real adapter legitimately differs | medium | medium | mitigate: rule 5 says the suite asserts only what the port's signature and docstring promise |
| RISK-4 | `assurance-profile` and `rules-to-checks` edit the same Makefile and checklist | high | low | accept: the second to land rebases |

The risk ids above are the interview's; `design.md` numbers the PLAN's risks and wins where they
differ. Decision 16 below replaces the `CC-LSP` answer above.

## Round 1, answered (brief, round 2 decisions, 2026-12-19)

- Decision 15: DEC-1 to DEC-5, DEC-7 and DEC-9 adopted as recommended.
- Decision 16: this EPIC owns how a port names its exceptions (`Raises:`); the contracts skill
  cites it. This EPIC writes rule 5's "Checked by" cell; `CC-LSP`'s cell is written by the EPIC that
  lands its check. → DEC-3, DEC-7
- Decisions 10 and 11: each edit to `cosmic-python` and `project-setup` deletes at least as many
  prose bytes as it adds; the shared-suite example goes in the script's `--help`, not in prose, so
  `testing-setup.md` is not edited. → DEC-10
- Decision 13: proof is pytest on fixture trees; no paid scenario run. → DEC-9
- Decision 14 and the lead: plan against `assurance-profile` D-10 and DEC-11: set the
  `port-contract-tests` registry row to `make check-port-contracts`, add one `Makefile.tmpl` target.
  → DEC-11
