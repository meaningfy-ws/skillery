## Decisions

- **D-1** `discount(amount)` takes 10 off an amount above 100; `fee(amount)` adds 5.

## Invariants

| Id | Invariant | Test |
|---|---|---|
| INV-1 | An amount above 100 is discounted by 10, any other stays as it is | tester |
