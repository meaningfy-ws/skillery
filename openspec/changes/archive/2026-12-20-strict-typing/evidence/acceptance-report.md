# Acceptance report: strict-typing

Change: `openspec/changes/strict-typing`. Date: 2026-12-20.

## 1. In short

A project scaffolded by skillery accepted a function with no type annotations, because its type-checker settings were loose and the tests were never checked. Errors also printed over several lines, and a second checker (pyright) could give a different answer. Now a new project's type check is strict, covers the tests, prints each error on one line, and rejects a bare `# type: ignore`. One checker, mypy, gives the verdict. Existing projects can adopt the same rules gradually through a shrinking list of exempt modules.

## 2. What was done

- **Stage 1, measure first ([#716](https://github.com/meaningfy-ws/skillery/pull/716)).** Took the token-cost baseline from one finished EPIC (`ui-testing-skill`) and ran a spike comparing mypy with the newer checker ty on two repositories.
- **Stage 2, the strict scaffold ([#720](https://github.com/meaningfy-ws/skillery/pull/720)).** Made the mypy template strict, type-checked `tests/`, switched pyright off (it stays only because the Serena editor tool reads its settings), added Ruff rules against bare ignores and `Any`, extended the Semgrep rule to `type: ignore`, added the narrow-check row, the ratchet asset and its step, and the docs and changelog. Ran the acceptance probe; two first-run failures were fixed in tasks 2.11 and 2.12.

The plan itself merged earlier as #709.

## 3. How it was done

The spike ran first so that the checker choice rested on evidence. Stage 2 changed templates test-first. The acceptance probe scaffolded fresh product and library projects and ran each scenario by hand, with no paid run (decision 13).

## 4. Decisions to vet

- **D-9.** A fresh library skeleton failed its full gate on 0% coverage, because `.coveragerc` omitted `__init__.py`, the only file. I removed that omission. Consequence: `__init__.py` files now count towards coverage in every scaffold. Recommendation: keep.
- **D-10.** The design's reason form `# type: ignore[code] -- reason` is rejected by mypy. The accepted form is `# type: ignore[code]  # -- reason`; design, docs and changelog follow it. Recommendation: keep.
- **D-11.** Stage 2 had one review pass (correctness and design): 0 critical, 1 major, 3 minor, all rejected under the floor and listed in issue #721. The major is that the Semgrep fixture and message still show the rejected D-10 form. Recommendation: fix it in a follow-up soon, since the message teaches the wrong form.
- **D-4, D-5.** The owner chose the spike repositories; stage 1 had a checker review only, as a small stage. Recommendation: keep.
- **Pin mypy, not ty (D-5).** ty found 4 of 5 seeded defects, missed the unannotated function, and gave a false positive in each repository. Recommendation: keep mypy; a later move to ty is your decision.

## 5. Demo and assessment

The demo was the acceptance probe in `evidence/acceptance.md` (fresh skeletons, `make install`, mypy, pyright 1.1.414, Semgrep 1.185.0). No paid run was made.

| Criterion | Result |
|---|---|
| Fresh product skeleton passes `make check-all` | pass |
| Fresh library skeleton passes `make check-all` | pass, after D-9 fix |
| Unannotated function fails `make typecheck` with one error line | pass |
| Tests: unannotated function allowed; wrong argument type fails | pass |
| Editor checker silent on missing annotations, still reports undefined names (RISK-9) | pass |
| Bare `# type: ignore` fails Ruff, mypy and Semgrep | pass |
| `# type: ignore[code]` without a reason fails Semgrep | pass |
| Reasoned ignore passes | pass, after D-10 fix |
| Ratchet: listed module passes, unlisted module fails | pass |
| Spike names the checker to pin | pass (mypy) |
| Token baseline taken | pass |

**Every criterion passes.** One caveat: a skeleton's own `make check-semgrep` fetches rules at `QUALITY_VERSION = v4.4.0`, which predate this change, so the new Semgrep rule bites only once that version is raised (RISK-8).

## 6. Measurements

| PLAN target | Measured |
|---|---|
| Fresh skeleton passes `make check-all` | product and library exit 0 |
| Unannotated function fails with one error line | `orders/pricing.py:1: error: Function is missing a type annotation  [no-untyped-def]` then `Found 1 error in 1 file` |
| Spike names the checker | mypy 5 of 5 seeded defects; ty 4 of 5, one false positive per repository; pin mypy |
| Tokens per delivery stage | baseline only: `ui-testing-skill`, 314 calls, 34 M cache-read, 1.0 M cache-write, 0.26 M output tokens, about 21 USD, 0% guessed. The "after" figure is taken later by `rules-to-checks` |
| `project-setup` prose growth (D-8) | planned net -7 bytes; not re-measured in this close |

## 7. Left open

- Issue #721: four rejected review findings, including the stale Semgrep message (see D-11).
- RISK-8: raising `QUALITY_VERSION` will fail ignores that have no reason; the changelog says so.
- Existing repositories adopt by ratchet; nothing migrates them automatically.
- The "after" token measurement belongs to a later change.

## 8. Your answer

Reply `accept strict-typing` or `reject strict-typing: <what is wrong>`.
