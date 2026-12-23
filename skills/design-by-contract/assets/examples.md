# Examples the spike ran

Each snippet ran on icontract 2.7.3, Python 3.12 and strict mypy
(`openspec/changes/archive/2026-12-21-contracts-in-code/evidence/spike-report.md`).

## A port's contract reaches a fake

```python
class OrderRepository(icontract.DBC):
    @icontract.require(lambda order_id: order_id.strip() != "", "the order id is not blank")
    @icontract.ensure(lambda order_id, result: result is None or result.id == order_id,
                      "INV-2: returns the order asked for, or nothing")
    @abc.abstractmethod
    def get(self, order_id: str) -> Order | None: ...

class BrokenFake(OrderRepository):          # no decorator
    def get(self, order_id: str) -> Order | None:
        return Order(id="other", total=0)
```

`BrokenFake().get("o-1")` raises `ViolationError: INV-2`. A subclass postcondition is ANDed with
the port's; a subclass precondition is ORed, so a fake can widen its input (Rule 5).

## An async function

```python
@icontract.require(lambda quantity: quantity > 0, "the quantity is positive")
@icontract.ensure(lambda order, result: result.total >= order.total, "INV-4: adding never lowers the total")
async def add_line(order: Order, quantity: int, price: int) -> Order: ...
```

The conditions run when the coroutine is awaited, not when it is created.

## A condition mypy must check

```python
@icontract.ensure(lambda result: result.idd != "", "typo")   # mypy: no error
def make() -> Order: ...

def _cond(result: Order) -> bool:
    return result.idd != ""                                   # mypy: "Order" has no attribute "idd" [attr-defined]
```

## A history invariant

```python
class Ledger(icontract.DBC):
    @icontract.snapshot(lambda self: list(self.entries), name="entries")
    @icontract.ensure(lambda OLD, self: self.entries[: len(OLD.entries)] == OLD.entries
                      and len(self.entries) == len(OLD.entries) + 1,
                      "INV-6: append-only, history never rewritten")
    def record(self, amount: int) -> None: ...
```

Without the `@snapshot`, the first call fails: the condition's `OLD` is not set.

## A plain property test

A plain `@given` test drives a contracted function and fails on its broken postcondition.
`icontract-hypothesis` is not used: with Hypothesis 6.170.15 it breaks `import hypothesis`.

## The production switch

Each decorator takes `enabled=`, default `__debug__`: `python` checks, `python -O` does not, and
`enabled=True` checks under both. `icontract.SLOW` needs the environment variable `ICONTRACT_SLOW`.
One precondition costs about 1.5 µs per call. The default is a project's own `DEC-`.
