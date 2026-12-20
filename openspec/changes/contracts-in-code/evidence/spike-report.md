# Spike report: icontract (DEC-2)

2026-12-20 · throwaway uv project in `mktemp -d` outside the repo, deleted after the run · all
snippets below ran; the test file passed 11 of 11, `mypy` ran with `strict-typing` D-1's `mypy.ini`.

## Versions

| Package | Version | Source |
|---|---|---|
| Python | 3.12.3 | the scaffold default (`scaffold.sh`, `--python 3.12`) |
| icontract | 2.7.3 | latest on PyPI, resolved by `uv add icontract`; pulls asttokens 2.4.1 |
| icontract-hypothesis | 1.1.7 | latest on PyPI; **broken**, see DEC-6 below |
| hypothesis | 6.170.15 | the scaffold pin |
| mypy | 1.20.2 | the scaffold pin; `strict-typing` pins mypy (`evidence/ty-spike.md`: `checker to pin: mypy`) |
| pydantic | 2.13.3 | the template's example pin |
| pytest, pytest-asyncio | 9.0.3, 1.3.0 | the scaffold pins |

## (a) A port's contract reaches a fake

Yes. `@require` and `@ensure` stacked above `@abc.abstractmethod` on an `icontract.DBC` subclass
bind every subclass, with no decorator on the subclass, and the class stays abstract.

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

BrokenFake().get("o-1")   # ViolationError: INV-2 ... (result.id == order_id was False)
GoodFake().get("  ")      # ViolationError: the order id is not blank
OrderRepository()         # TypeError: abstract
```

Inheritance follows Meyer's rule, which the seed did not state:

| A subclass adds | icontract combines it | Observed |
|---|---|---|
| a postcondition (`@ensure(lambda result: True)`) | AND with the port's | the port's INV-2 still fails: a fake cannot weaken a postcondition |
| a stricter precondition (`order_id.startswith("o-")`) | OR with the port's | `get("x-1")` passes: the stricter clause is never enforced |
| a weaker precondition (`@require(lambda order_id: True)`) | OR with the port's | `get("  ")` passes: a fake **can** widen its input |

So: a fake cannot widen what the port promises on output, but it can accept input the port refuses,
and a test then passes a call the real adapter rejects. The skill's rule 5 becomes "an
implementation adds no precondition", applied by review (`CC-LSP`), because no runtime check sees it.

## (b) Contracts on async functions

Yes. On an `async def`, both conditions run when the coroutine is awaited, not when it is created.

```python
@icontract.require(lambda quantity: quantity > 0, "the quantity is positive")
@icontract.ensure(lambda order, result: result.total >= order.total, "INV-4: adding never lowers the total")
async def add_line(order: Order, quantity: int, price: int) -> Order: ...

coro = add_line(order, 0, 3)   # no error yet
asyncio.run(coro)              # ViolationError: the quantity is positive
```

## (c) Strict mypy

Passes, with no `type: ignore` on any decorator, lambda or decorated abstract method: `mypy spike
tests` under D-1's config reported no issue in 4 files. The catch: mypy does not check a lambda's
body. A typo inside a contract lambda passes; the same typo in a typed named condition fails.

```python
@icontract.ensure(lambda result: result.idd != "", "typo")   # mypy: no error
def make() -> Order: ...

def _cond(result: Order) -> bool:
    return result.idd != ""                                   # mypy: "Order" has no attribute "idd" [attr-defined]
```

So: a condition with an attribute access is a typed named function when mypy must check it; a
lambda is checked only at run time, by the tests that reach it.

## (d) The production switch

Each decorator takes `enabled=`, default `__debug__`. `icontract.SLOW` is `__debug__` and the
environment variable `ICONTRACT_SLOW` set. Measured with `python` and `python -O`:

| Run | default (`enabled=__debug__`) | `enabled=True` | `enabled=icontract.SLOW` |
|---|---|---|---|
| `python` | checked | checked | off |
| `python -O` | off (decorator returns the function, 0 µs overhead) | checked | off |
| `ICONTRACT_SLOW=1 python` | checked | checked | checked |
| `ICONTRACT_SLOW=1 python -O` | off | checked | off |

Overhead of one precondition: 1.46 µs per call on this machine (200,000 calls). pytest runs
without `-O`, so contracts are on in every test run by default (DEC-5); a project turns them off in
production by running `python -O`, or keeps one on with `enabled=True`, by its own `DEC-`.

## History invariant (DEC-9)

`@snapshot` works, inherited through `icontract.DBC` like a postcondition:

```python
class Ledger(icontract.DBC):
    @icontract.snapshot(lambda self: list(self.entries), name="entries")
    @icontract.ensure(lambda OLD, self: self.entries[: len(OLD.entries)] == OLD.entries
                      and len(self.entries) == len(OLD.entries) + 1,
                      "INV-6: append-only, history never rewritten")
    def record(self, amount: int) -> None: ...
```

A subclass that rewrites `entries` fails with INV-6. Removing the `@snapshot` and keeping the
`@ensure` that reads `OLD` fails at the first call with `TypeError: The argument(s) of the contract
condition have not been set: ['OLD']`, so a lost snapshot is never silent.

## icontract-hypothesis (DEC-6)

Broken with Hypothesis 6.170.15, and worse than unusable: it registers a Hypothesis entry point, so
once installed, `import hypothesis` itself fails, and with it every property test of the project.

```text
File ".../icontract_hypothesis/__init__.py", line 1548, in _hook_into_icontract_and_hypothesis
    hypothesis.internal.reflection.extract_lambda_source
AttributeError: module 'hypothesis.internal.reflection' has no attribute 'extract_lambda_source'
```

A plain `@given` test drives a contracted function and fails on its broken postcondition, so
contracts and property tests work together without it.

## Verdict against DEC-2's kill criterion

icontract works on ports (inherited, abstract, with Meyer's combination) and on async functions.
The kill criterion is not met: the EPIC goes on as shaped. Two findings change the PLAN, not the
bet: icontract-hypothesis is left out (DEC-6's own rule), and rule 5 reads "an implementation adds
no precondition", review only.

## Pins

- `icontract==2.7.3` in `[project] dependencies` of `pyproject.toml.tmpl`.
- icontract-hypothesis: none.
