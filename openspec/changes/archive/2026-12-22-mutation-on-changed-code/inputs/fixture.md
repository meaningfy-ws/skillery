# The fixture: base and head files

Used by `tests/test_mutate_changed.py` and the scenario of task 2.6 (design, *Algorithm / approach*).
The counts of M-1 depend on this exact text: with fermut 0.9.3 and 0.10.0, 13 survivors on lines 6
and 7 and 5 killed on line 12 (`evidence/spike-mutation-tool.md`, *Run with a kill*).

Both commits lie on a skeleton from `scaffold.sh --assurance critical` with the package `sample`:
the base on `develop`, the head on a branch from it. `tests/unit/domain/` holds an empty
`__init__.py` as well.

## Base

`sample/domain/pricing.py`:

```python
def total(price: int, qty: int) -> int:
    return price * qty


def discount(amount: int) -> int:
    return amount
```

`tests/unit/domain/test_pricing.py`:

```python
from sample.domain.pricing import discount, total


def test_total() -> None:
    assert total(2, 1) == 2


def test_discount() -> None:
    assert isinstance(discount(120), int)
```

## Head

`sample/domain/pricing.py`:

```python
def total(price: int, qty: int) -> int:
    return price * qty


def discount(amount: int) -> int:
    if amount > 100:
        return amount - 10
    return amount


def fee(amount: int) -> int:
    return amount + 5
```

`tests/unit/domain/test_pricing.py`:

```python
from sample.domain.pricing import discount, fee, total


def test_total() -> None:
    assert total(2, 1) == 2


def test_discount() -> None:
    assert isinstance(discount(120), int)


def test_fee() -> None:
    assert fee(10) == 15
```
