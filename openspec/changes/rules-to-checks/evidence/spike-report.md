# Spike report: `rules-to-checks`

Run 2026-12-20 by the planner in a scratch tree (`/tmp/r2c-spike`, a `uv` venv on Python 3.12), at
the scaffold's pins: pytest 9.0.3, pytest-bdd 8.1.0, import-linter 2.16, Ruff 0.17.5. Semgrep was not
installed; no rule was written.

## S1 pytest-bdd reports unbound scenarios (DEC-13)

Tree: the scaffold's `tests/feature/example.feature` and `test_example.py`, plus `orphan.feature`
(bound by nothing), `named.feature` with two scenarios and `test_named.py` binding one by
`@scenario`, and `test_ghost.py` binding a scenario name the feature does not hold.

Command: `pytest -q -p no:cacheprovider tests/feature --generate-missing --feature tests/feature`.

| Case | Output line | Exit |
|---|---|---|
| A scenario no test binds | `Scenario "Left out" is not bound to any test in the feature "Named" in the file <path>/named.feature:5` | 0 |
| A feature file nothing binds | `Scenario "Never bound" is not bound to any test in the feature "Orphan" in the file <path>/orphan.feature:2` | 0 |
| A binding to a missing scenario | `ERROR tests/feature/test_ghost.py - pytest_bdd.exceptions.ScenarioNotFound: S...` | 0 |
| The scaffold's example alone | no `Scenario "` line | 0 |
| Same command on pytest 9.2.0 | `INTERNALERROR ... '_arg2fixturedefs'` | 3 |

After the finding lines the command prints generated step code. `scenarios("x.feature")` binds every
scenario of the file, so a scenario added to a file bound that way is never reported.

Result: the existing tool decides rule 15, with no script. The target keeps only the lines starting
`Scenario "` or `ERROR `, and fails when any is left or when the command itself exits non-zero.

## S2 import-linter sees standard-library modules (DEC-14)

`.importlinter` with `include_external_packages = True` (as the template) and a forbidden contract
from `pkg.domain` to `socket`, `subprocess`, `urllib`, `http`, `pathlib`; `pkg/domain/model.py`
imports `socket`, `subprocess`, `pathlib.Path` and `urllib.request`.

`lint-imports --no-cache`: exit 1, `pkg.domain is not allowed to import` each of `pathlib`, `socket`,
`subprocess`, `urllib`, one line per import with its line number.

Result: standard-library modules can join `domain-no-io`. `pathlib` is left out, because a `Path`
value without I/O is legal in the domain; its I/O methods stay with Semgrep.

## S3 Ruff runs a second pass with a lower ceiling (DEC-9)

`ruff.toml` rendered from the template (placeholder lines dropped). A function with six `if` branches
in `pkg/adapters/branchy.py` and a copy in `pkg/services/branchy.py`.

| Command | Result |
|---|---|
| `ruff check --select C901 pkg` | exit 0 |
| `ruff check --select C901 --config 'lint.mccabe.max-complexity = 5' pkg/adapters` | exit 1, `pkg/adapters/branchy.py:1:5: C901 'branchy' is too complex (6 > 5)` |

Result: one inline `--config` override gives the edge ceiling; no second config file.

## Byte sums

The planned prose edits of `design.md#d-8-cells-regions-and-counts`, applied to copies of the 4.4.0
files by `/tmp/r2c-spike/bytes.py` (exact string replacements, each found once):

| File | Before | After | Sum |
|---|---|---|---|
| `skills/cosmic-python/references/testing-checklist.md` | 6,501 | 6,275 | -226 |
| `skills/cosmic-python/references/principles-and-anti-patterns.md` | 11,271 | 11,446 | +175 |
| the two `cosmic-python` files together | 17,772 | 17,721 | -51 |
| `skills/meaningfy-code-review/SKILL.md` | 10,435 | 10,393 | -42 |

`port-contract-tests` (rule 5, -1) and `contracts-in-code` (+341 in `meaningfy-code-review`) land
first. The sums above are the edits of this change alone; delivery measures them against the sizes
when it starts.
