# EPIC: Port contract tests shared by fake and real adapter

**Parents:** handover G6 and WP 6 (`inputs/seeds/handover.md`), coding-contracts EPIC 6 of 9
**Starts after:** `assurance-profile` archived

## Why

Service tests run against a fake of each port (testing rule 5); nothing runs one suite on the fake
and the real adapter, so the fake drifts and service tests stay green against behaviour the adapter
contradicts (gap G6). No port names the exceptions it may raise.

## Appetite

SMALL. One check, a few files of `project-setup` and `cosmic-python`; the profile and lanes reused.

## Kind

general

## Solution outline

- A *contract class* (`<Thing>Contract`, a plain pytest class never collected alone) holds the tests
  every implementation of `<Thing>ABC` passes; the fake's and each real adapter's test class inherit it.
- Each abstract method names its exceptions under `Raises:`; the contract proves each.
- `check_port_contracts.py` fails a port without a contract, an implementation without a test class
  inheriting it, and a named exception the contract never raises.
- `make check-port-contracts`, listed by the profile; rule 5 rewritten, checked by the script.

**Done when:** on fixture trees, a port with no contract class fails the check and a fake returning
orders in the wrong order fails the shared suite. Baseline: no port is checked. Not reached by
exempting a port, skipping a contract test or loosening a suite.

**Reading.** Builder: rule 5 is 1 byte shorter. Reviewer: rule 5 leaves review. Checker, lead: none.

## Key decisions

- **DEC-1** The suite is `<Thing>Contract` in `tests/unit/<pkg>/adapters/<thing>_contract.py`,
  inherited by `Test<Fake>` in `tests/unit/` and `Test<Adapter>` in `tests/integration/`. Because:
  plain pytest, each implementation in its own lane. Not: a fixture parametrised over all
  implementations, which pulls the real adapter into the unit lane.
- **DEC-2** The check parses source with `ast`, never imports project code, and matches classes by
  the last dotted name of a base. Because: fast and safe without the project's dependencies.
- **DEC-3** A port names its exceptions in a `Raises:` docstring section of each abstract method;
  the contract has a `pytest.raises` for each. This EPIC owns the convention; the contracts skill
  cites it. Because: Liskov and Wing, "exceptions belong to the contract".
- **DEC-4** Only `abc.ABC` ports are checked; a `typing.Protocol` port has no subclass to find.
- **DEC-5** A real adapter whose backend runs in no lane is exempt by a comment naming a decision
  on the line above its class, as `check_contracts.py` does.
- **DEC-6** Off in Script, advisory in Standard, enforced in Critical; full gates only (owner
  decision 3).
- **DEC-7** This EPIC writes rule 5's "Checked by" cell; `CC-LSP`'s is written by the EPIC that
  lands its check (owner decision 16).
- **DEC-8** The failure case is gap G6 (owner decision 7).
- **DEC-9** The scaffold ships no example port; the proof is pytest on fixture trees (decision 13).
- **DEC-10** Each of `cosmic-python` and `project-setup` changes by at most 0 prose bytes; the
  suite's example lives in the script's `--help` (owner decisions 10, 11).
- **DEC-11** The check enters through `assurance-profile`'s interface: its registry row and one
  `Makefile.tmpl` target (`assurance-profile` D-10, DEC-11).

## Rabbit-holes

Pytest collecting the base class; the cross-lane import of the contract; async ports; aliased
names; a suite that asserts what the fake happens to do. The PLAN settles each
(`design.md#anti-patterns`).

## No-gos

No icontract or runtime contract; no Protocol ports; no pytest plugin, generated suite or example
port; no catalogue edit; no narrow-check or task-gate wiring; the initiative's no-gos (TypeScript,
CI, new lens or role, cheaper checker model, mutation in a gate, formal methods, bundle moves).

---

## What Changes

- New `skills/project-setup/assets/templates/quality/check_port_contracts.py`; `scaffold.sh` installs it.
- `skills/assurance-profile/assets/tiers.tsv` row and `Makefile.tmpl` target `check-port-contracts`.
- Rule 5 of `skills/cosmic-python/references/testing-checklist.md`; `CHANGELOG.md`.

## Capabilities

### New Capabilities

### Modified Capabilities
- `quality-checks`: ports are proven by one shared suite and name their exceptions.

## Impact

Standard (advisory) and Critical (enforced) projects; skillery's tests; the `quality-checks` spec.

## Reconciliation

Delivered as shaped; no plan drift, no deviation. Rule 5's wording differs from the PLAN's block in
two places (D-2 in `evidence/decisions-log.md`); the file is still 1 byte smaller (DEC-10).

| Item | Delivered | PR |
|---|---|---|
| Stage 1, tasks 1.1 to 1.4: `check_port_contracts.py` and its tests | final | #799 |
| Stage 2, tasks 2.1 to 2.3: registry row, `make check-port-contracts`, scaffold, rule 5, CHANGELOG | final | #803 |
| Acceptance close | accepted (D-5) | #805 |
| Hand-over and acceptance record | final | #806 |
| Docs stage: no docs owed (D-6) | final | #807 |

Not got: nothing the shape promised. Review findings rejected under the floor sit in follow-up
issue #801.
