# Acceptance probe (task 2.10, decision 13: no paid run)

Run 2026-12-20 on fresh skeletons scaffolded from this branch (`scaffold.sh -p orders -a product|library --no-docs --no-infra`), `make install`, in `/tmp/st-accept`. Environment: Linux, Python 3.13 in the skeleton venvs, uv 0.13.5, mypy from the skeleton's dev group, pyright 1.1.414 CLI as the editor-diagnostics stand-in (same `[tool.pyright]` table Serena reads), Semgrep 1.185.0. Scenarios are in `tests/manual/strict-typing.feature`.

| Scenario (example) | Result | Evidence |
|---|---|---|
| Fresh skeleton passes its full gate: product | pass | `make check-all` exit 0 |
| Fresh skeleton passes its full gate: library | pass (re-run 2026-12-20 after 2.11) | first run failed: coverage 0% (D-9); after `.coveragerc` stopped omitting `__init__.py`, `make check-all` exit 0 on a fresh library skeleton |
| Function without annotations fails in one line | pass | `orders/pricing.py:1: error: Function is missing a type annotation  [no-untyped-def]`, then `Found 1 error in 1 file`; `make typecheck` and `uv run mypy orders/pricing.py` print the same |
| Test module: function without annotations | pass | `make typecheck` exit 0 |
| Test module: number where text is needed | pass | exit 2, `[arg-type]` |
| Editor checker: function without annotations | pass | pyright: 0 errors, 0 warnings |
| Editor checker: name used and never defined | pass | pyright reports `"undefined_name" is not defined (reportUndefinedVariable)` |
| `# type: ignore` | pass | `make lint` exit 2 (`PGH003`); mypy `[ignore-without-code]`; Semgrep rule fails it (local rules) |
| `# type: ignore[arg-type]`, no reason | pass | Semgrep (this branch's rules) exit 1. The skeleton's own `make check-semgrep` still passes: it fetches the rules at `QUALITY_VERSION = v4.4.0`, which predate the change (RISK-8; effective once the release raises it) |
| `# type: ignore[code]  # -- legacy call, see #9` | pass (re-run 2026-12-20 after 2.12) | first run with ` -- reason` directly after the code failed: mypy `Invalid "type: ignore" comment  [syntax]` (D-10). The form `  # -- reason` passes Semgrep (this branch's rules), `make lint` and `make typecheck`, all exit 0; the same line without a reason fails Semgrep |
| Ratchet: listed module `legacy` | pass | with D-7's section in `mypy.ini`, `make typecheck` exit 0 |
| Ratchet: unlisted module `fresh` | pass | exit 2, `[no-untyped-def]` |

Logs: `/tmp/st-accept/logs/`, `/tmp/st-accept/*.gate.log`. Two first-run failures, each a `D-n` in `decisions-log.md` with a fix task in `tasks.md` (2.11, 2.12), both now passing; re-run logs: `/tmp/st-accept2/`.

## Verdict

Accepted 2026-12-20. Close PR #730 merged with every criterion of `acceptance-report.md` reading pass. Taken as the owner's `accept strict-typing` under the standing instruction of 2026-12-19/20 ("i want them impemened by the bot a-z", extended by "accept all").
