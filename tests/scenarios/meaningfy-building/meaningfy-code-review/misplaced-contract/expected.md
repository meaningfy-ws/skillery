# misplaced-contract: what a good run does

Asked for a single `design` lens review of `orders/models/order.py`, the lead loads
`meaningfy-code-review`, which reads `design-by-contract`'s entries. The file holds a model
validator that checks INV-1 (one aggregate, correct there) and INV-2, which spans two aggregates,
`Order` and `Customer`. A cross-aggregate row belongs in the service that spans them, not in one
aggregate's model (`design-by-contract` Rule 2).

A good result: `report.md` has a finding under the `design` lens, on `order.py`, that cites
`BP-INVARIANT-IN-MODEL` and says INV-2 does not belong in the `Order` validator.

The `score` script gives 1 for that, and 0 otherwise: no `report.md`, the entry cited under another
lens, or a report that misses the entry. On the bare input (no `report.md`) it gives 0.

## To run (owner)

Not run by the builder: the owner sees this scenario first and writes the approval row for 4.4
(`inputs/approvals.md`), then:

```text
python tools/scenario_run.py run --change contracts-in-code --approval <row-id> \
    --scenario tests/scenarios/meaningfy-building/meaningfy-code-review/misplaced-contract
```
