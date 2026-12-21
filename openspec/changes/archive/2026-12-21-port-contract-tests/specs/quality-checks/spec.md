## ADDED Requirements

### Requirement: Ports are proven by one shared suite
A scaffolded project's `make check-port-contracts` SHALL run `scripts/quality/check_port_contracts.py`
over the package and `tests/`. It SHALL fail, printing one `file:line: name: reason` line per finding,
when an `abc.ABC` port named `<Thing>ABC` under an `adapters/` folder has no `<Thing>Contract` class
under `tests/`; when a concrete subclass of the port, the fake included, has no `Test<Subclass>` class
inheriting that contract, unless the line above its class names a decision; or when an exception named
under `Raises:` in a port method's docstring appears in no `pytest.raises` of the contract. It SHALL
print nothing and exit 0 otherwise, and exit 2 when a path cannot be read or parsed. The assurance
profile SHALL list the target as off in Script, advisory in Standard and enforced in Critical
(port-contract-tests DEC-2 to DEC-6).

#### Scenario: A port with no contract class
- **WHEN** `adapters/order_repository.py` defines `OrderRepositoryABC` and no `OrderRepositoryContract` exists under `tests/`
- **THEN** the check exits 1, naming the port's file and line

#### Scenario: An implementation with no test class
- **WHEN** `FakeOrderRepository` subclasses the port and no `TestFakeOrderRepository` inherits `OrderRepositoryContract`
- **THEN** the check exits 1, naming the fake

#### Scenario: An exempt real adapter
- **WHEN** the line above `class MongoOrderRepository(OrderRepositoryABC):` is `# no test backend: DEC-4`
- **THEN** the check reports nothing for it

#### Scenario: A named exception never proven
- **WHEN** `get` names `OrderNotFound` under `Raises:` and no `pytest.raises(OrderNotFound)` is in the contract
- **THEN** the check exits 1, naming the exception

#### Scenario: A complete tree
- **WHEN** every port has its contract and every implementation its test class
- **THEN** the check exits 0 and prints nothing

#### Scenario: A drifted fake
- **WHEN** the fake's `list` returns orders in reverse and the contract asserts insertion order
- **THEN** pytest fails `TestFakeOrderRepository` and passes the real adapter's test class
