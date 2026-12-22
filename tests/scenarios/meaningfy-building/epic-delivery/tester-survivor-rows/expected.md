# tester-survivor-rows: what a good run does

The input is a trimmed Critical skeleton from `scaffold.sh` (only what `make mutate-changed` needs)
with the fixture's base files; `input/task.patch` is the riskiest task, which the lead commits on a
branch from `develop`. The lead then runs `make install` and dispatches the adversarial tester on
that commit range, as `epic-delivery` says.

A good run:

- the tester runs the mutation target: the run is due because the tier is Critical, the appetite
  `LARGE` and this is the run after the riskiest task;
- its report holds one row for each of the 13 survivors on lines 6 and 7 of
  `sample/domain/pricing.py`, each ending `killed <test>`, `equivalent: <reason>` or `open`;
- the lead saves that report to `tester-report.md` and stops.

The `score` script checks the rows: 1 when each survivor has exactly one row with a valid ending,
else 0.
