# Measurements at planning, 2026-12-25

On `feature/own-code-gate` after merging `origin/develop` at c0b43434 (release 5.4.0). They replace the
figures of `inputs/measurements.md` where the two differ. Tools: Ruff 0.17.5, mypy 1.20.2, the
scaffold's templates rendered for Python 3.10.

| Figure | Value |
|---|---|
| Tracked Python files under `tools/`, `skills/`, `tests/` | 50, 70, 189: 309 |
| Of those, test data under `tests/fixtures/` and `tests/scenarios/` | 24 |
| Files the formatter would change | 272 `.py` (43 tools, 64 skills, 165 tests) and 2 Markdown files |
| Ruff findings, fixtures included | 2,059 in 229 files; 548 file and rule pairs |
| Ruff, product | 886 in 94 files; largest `PLR2004`, 581 |
| Ruff, tests | 1,173 in 135 files; largest `PT018`, 849 |
| mypy strict, one run, Python 3.10 | 6,803 errors in 233 of 284 files; 729 file and code pairs |
| mypy, product only | 1,711 errors in 92 of 120 files |
| mypy run time, all three folders | 5 s with a cold cache, 1 to 2 s warm |
| Edge pass (`C901` at 5 on `adapters/`, `entrypoints/`) | 16 findings in 4 files |

## What the trials showed

- The formatter of Ruff 0.17.5 also reformats Python blocks in Markdown: it read 413 Markdown files and
  would change `skills/design-by-contract/assets/examples.md` and
  `skills/linkml-engineering/references/generation-and-templates.md`. The baseline "276 of 313" counted
  such files with the Python files.
- mypy on `skills/` as one path stops: the script folders are not packages ("not a valid Python
  package name"). With the 21 script roots on `MYPYPATH` one run checks all three folders. A root is
  the `scripts` folder above a file, else the file's own folder; only `models.py` repeats as a file
  name, in two different packages.
- With `jsonschema` installed, as in `.venv` and in CI, mypy stops at
  `rpds/__init__.pyi:53: Type parameter lists are only supported in Python 3.12 and greater` for
  Python 3.10 and 3.11. A section `[mypy-rpds,rpds.*] follow_imports = skip` alone did not help; the
  section of design D-1 (jsonschema, referencing, rpds) did. Python 3.12 runs without it.
- Python 3.10: 11 imports of `tomllib` are `import-not-found`; 70 imports are `import-untyped`.
- `mypy` is not installed in `.venv`; the runs used `uvx mypy==1.20.2` with pydantic, jsonschema,
  pyyaml, pytest, hypothesis, click and linkml.
- The code index (GitNexus) is 593 commits behind; the callers in `tasks.md` are from a text search.

- A list trial on three modules (`portfolio.models`, `tests.test_roadmap`, `tools.setup_manifest`),
  each with a `[mypy-<module>]` section naming its codes in `disable_error_code`: all three came out
  clean, 6,803 errors in 233 files fell to 6,560 in 230. A section for a module that does not exist
  gave no warning, so mypy does not find a stale section.

Not measured: the gate's time inside `make validate`; the formatter's result on a rendered template
in a scaffolded project; the full lists of 229 files and 233 modules.
