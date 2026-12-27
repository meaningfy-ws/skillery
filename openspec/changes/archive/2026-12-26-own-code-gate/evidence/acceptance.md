# Acceptance: own-code-gate

## Verdict

Accepted on 2026-12-26 by the owner, in these words: `accept own-code-gate` (Orca item 275), on close
pull request 1084.

What was shown: `evidence/acceptance-report.md`, with the lead's run of the three demo steps (a magic
value in a clean file stops `make check-own-code` with `PLR2004`; listing that file with no decision
line is refused by the guard; an unformatted file fails `make lint` in a scaffolded project), the seven
automated scenarios, and the six measures of the success measure, all pass. The owner did not repeat
the demo.

Accepted with one criterion failed and known: the manual scenario "The gate in CI is advisory" was
never run, because the `validate` workflow is disabled in the repository's settings (issue 1076).

## Measurements

Measured 2026-12-26 on `feature/own-code-gate` at 8db8a3bb, the last commit that changes a shipped file
or a page; this file is the only later change. Tool: Ruff 0.17.5 from `.venv`, the pin of
`requirements-quality.txt`. Every command runs from the repository root with `.venv` active.

## The success measure

| Measure | Baseline | At the close | Command |
|---|---|---|---|
| Files the formatter would change | 276 of 313 | 0: "623 files already formatted", exit 0 | `ruff format --check tools skills tests` |
| Files outside the list with a Ruff finding | not gated | 0: "All checks passed!", exit 0 | `ruff check tools skills tests` |
| The gate fails on one | not gated | an untracked `tools/probe_own_code_gate.py` holding `return x == 42`: `PLR2004` at line 2, `make: *** [Makefile:71: check-own-code] Error 1`, exit 2; the file was then deleted | `make check-own-code`; also `pytest tests/test_own_code_gate.py::test_an_unlisted_finding_fails`, passed |
| Files on the Ruff list | no list; 229 files have findings | 227 files, 527 file and rule pairs (at most 229) | the keys of `[lint.per-file-ignores]` in `ruff.toml` that are a path of `git ls-files`, counted with `tomllib` |
| Tests passed in the full suite, before and after the reformatting | same count | 6196 before, 6196 after | not run again here: the figures of pull request 1075 ("How it was tested") |
| An unformatted file in a scaffolded project | `make lint` passes | `make lint` fails and prints `unformatted files: run make format`; a clean scaffold passes | `pytest tests/test_project_setup_templates.py::test_lint_fails_on_an_unformatted_file`, passed |
| Time the new checks add to the gate | 0; under 5 s in a trial with cold caches | 0.19 s cold, 0.13 s warm (two warm runs, both 0.13 s) | `time make check-own-code`; cold is after `rm -rf .ruff_cache` |

## Notes

- `ruff.toml` holds 229 keys under `[lint.per-file-ignores]`: the 227 of the list and the template's own
  two, `**/config_resolver.py` and `tests/**/*.py`.
- In scope: 312 tracked Python files under `tools/`, `skills/` and `tests/`, of which 25 are test data
  under `tests/fixtures/` and `tests/scenarios/`, left out by `extend-exclude`. The formatter's 623
  files include the Markdown files it reads.
- The times are wall-clock, on a machine with 20 cores. "Cold" removes Ruff's cache only; the operating
  system's file cache was not emptied.
- `make validate` has `check-own-code` as a prerequisite (`Makefile`, line 10). The full
  `make validate` was not run for these figures; the lead runs it on the stage head.
- With `make lint` of a scaffolded project, the failing recipe line exits 1 and `make` itself exits 2.

## Not measured

- The time of the advisory step in CI.
- The full test suite on this commit.
