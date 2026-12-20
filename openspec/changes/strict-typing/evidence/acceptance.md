# Acceptance probe (task 2.10, decision 13: no paid run)

Run 2026-12-20 on fresh skeletons scaffolded from this branch (`scaffold.sh -p orders -a product|library --no-docs --no-infra`), `make install`, in `/tmp/st-accept`. Environment: Linux, Python 3.13 in the skeleton venvs, uv 0.13.5, mypy from the skeleton's dev group, pyright 1.1.414 CLI as the editor-diagnostics stand-in (same `[tool.pyright]` table Serena reads), Semgrep 1.185.0. Scenarios are in `tests/manual/strict-typing.feature`.

| Scenario (example) | Result | Evidence |
|---|---|---|
| Fresh skeleton passes its full gate: product | pass | `make check-all` exit 0 |
| Fresh skeleton passes its full gate: library | **fail** | `make check-all` exit 2; types, lint, architecture pass; `make test` fails coverage 0% (D-9) |
| Function without annotations fails in one line | pass | `orders/pricing.py:1: error: Function is missing a type annotation  [no-untyped-def]`, then `Found 1 error in 1 file`; `make typecheck` and `uv run mypy orders/pricing.py` print the same |
| Test module: function without annotations | pass | `make typecheck` exit 0 |
| Test module: number where text is needed | pass | exit 2, `[arg-type]` |
| Editor checker: function without annotations | pass | pyright: 0 errors, 0 warnings |
| Editor checker: name used and never defined | pass | pyright reports `"undefined_name" is not defined (reportUndefinedVariable)` |
| `# type: ignore` | pass | `make lint` exit 2 (`PGH003`); mypy `[ignore-without-code]`; Semgrep rule fails it (local rules) |
| `# type: ignore[arg-type]`, no reason | pass | Semgrep (this branch's rules) exit 1. The skeleton's own `make check-semgrep` still passes: it fetches the rules at `QUALITY_VERSION = v4.4.0`, which predate the change (RISK-8; effective once the release raises it) |
| `# type: ignore[code] -- legacy call, see #9` | **fail** | Semgrep and lint pass, but mypy rejects the comment: `Invalid "type: ignore" comment  [syntax]`, so `make typecheck` exit 2 (D-10). `# type: ignore[assignment]  # -- legacy call, see #9` passes all three |
| Ratchet: listed module `legacy` | pass | with D-7's section in `mypy.ini`, `make typecheck` exit 0 |
| Ratchet: unlisted module `fresh` | pass | exit 2, `[no-untyped-def]` |

Logs: `/tmp/st-accept/logs/`, `/tmp/st-accept/*.gate.log`. Two failures, each a `D-n` in `decisions-log.md` with a fix task in `tasks.md`.
