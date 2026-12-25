# Measurements by the planner, develop at e03fd896, 2026-12-25

Scope: 122 product files (`tools/`, `skills/`) and 191 test files, tracked Python only.

| Check, with the scaffold's settings | Product | Tests |
|---|---|---|
| Ruff 0.17.5 findings | 892 in 96 files, 123 with an automatic fix | 1,175 in 136 files, 893 with an automatic fix |
| Largest rule | `PLR2004` magic value, 586 | `PT018` composite assertion, 851 |
| Size rules (`C901`, `PLR0912`, `PLR0913`, `PLR0915`) | 62 | 41 |
| Files the formatter would change | 109 of 122 (8,877 changed lines) | 167 of 191 |
| Semgrep, blocking rules | 37, all `mfy-exception-outside-exceptions-module` | not counted |
| Semgrep, report-only rules | 1,323, all `mfy-free-string-key` | not counted |
| mypy strict | about 1,700 | not measured |

- The audit says 111 of 432 files would be reformatted. This count gives 276 of 313 (290 of all 341
  tracked files). The cause of the difference was not found.
- mypy: `tools/` as a whole, each skill script folder on its own, missing stubs ignored. The total is
  a sum of those runs, so it is approximate.
- Run time: Ruff check 0.2 s, mypy on `tools/` 4 s, Semgrep on product and tests 9 s.
- Ports: 4 abstract classes and 4 protocols, in `platform_state`, `portfolio` and
  `config_resolver.py`. No use of icontract.
- Feature files under `tests/features/`: no step definitions; some files are named or read by tests.
- Architecture records: `components.csv` has 9 rows, all bundles; no row for `tools/` or a script.

`check_test_integrity.py` replayed on the last 14 commits of develop, each against its parent: 9
would stop without a decision line. Most findings are "scenario or spec changed"; the others are
removed tests in 4 commits and one lowered assertion count.
