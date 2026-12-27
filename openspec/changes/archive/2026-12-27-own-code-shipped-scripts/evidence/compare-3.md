# Comparison: stage 3

## The rows of D-4

`<base>` is `git merge-base origin/develop HEAD` = 9bbed02c, which is `origin/develop`; the head is
10e5b776 with this commit on top. The base values were taken on 2026-12-26 from a temporary clone
checked out at 9bbed02c, after the cleaning and not before the first edit: the commit is fixed, so
the values are the same (as D-16 settled for stage 2).

| Row | Base | Head | Holds |
|---|---|---|---|
| Tests | 6,516 collected: 6,432 passed, 61 skipped, 23 xfailed | 6,585 collected: 6,504 passed, 55 skipped, 26 xfailed | yes: see below |
| Existing tests | | prints nothing | yes |
| Shipped paths | | 8 lines, each starts with `M` | yes |
| Imports | | none added and none removed: the five imports of `portfolio_facts.py` lose their unused `noqa` and keep their names and their order below the `sys.path` insert | yes |
| Help text | exit 0 | same exit code and bytes for `portfolio_facts.py --help`, the one changed script that builds an argument parser; it defines no subcommand | yes |
| Generated | | `make bundles`: `rendered 115 file(s)/copies from bundles.yaml.`; `git status --porcelain` names no generated file | yes |
| List and silencers | 50 keys under `skills/` | 44 keys: 6 removed, 2 with fewer codes; the second command prints nothing | yes |
| What stays | | the table below | yes |

Tests: the 48 skip lines of the head are all among the 52 of the base, so no test the base ran is
skipped and there is no new skip; D-6 names none for these three ports. The base ran in a temporary
clone without the docs toolchain, which skipped 6 tests of `tests/test_docs_site.py` that the head
runs. The head has 69 tests more, those of the one added test file,
`tests/test_portfolio_contracts.py`: 66 pass in its six classes, and the three wrong-kind tests
fail as expected (`xfail`, strict). The head ran after `make roadmap`, with the ticked boxes of
`tasks.md` in `docs/development/roadmap.html`. Both runs used their own `--basetemp`.

Imports: the one other line the command prints is the alias `Unavailable = UnavailableError` in
`models.py`, whose comment holds the word `import`, and is no import.

Beyond the rows: the base's and the head's `portfolio_facts.py` wrote the same bytes to the output
and to the error stream, with exit 0, on this checkout (`--repo .`), as Markdown (2,554 bytes) and
with `--json` (14,992 bytes).

What stays in the keys of the stage's 8 files:

| File under `skills/` | Code | Reason |
|---|---|---|
| `epic-portfolio-review/scripts/portfolio/adapters/git.py` | `TID251` | stays by D-5: the environment read of `_run`, which hands git the caller's environment; no module is added to a shipped package |
| `epic-portfolio-review/scripts/portfolio/adapters/roadmap.py` | `BLE001` | stays by D-5: `position` turns whatever `skillery_roadmap` raises into `Unavailable`; a narrower clause lets through what is caught today |

`N818` leaves the key of `models.py`: the exception is `UnavailableError` and `Unavailable` is its
alias. No path prints the name: every `Unavailable` is caught in `services/report.py` or
`services/status.py`, so none leaves the command uncaught, and the one `type(x).__name__` of the
package, in `adapters/roadmap.py`, names the exception of `skillery_roadmap`, not this one.

`SpineReaderContract` holds no test of `Unavailable`: delivery decision D-18 in
`evidence/decisions-log.md`.

Files a scaffold copies: none of the eight; a search of `skills/project-setup` and
`skills/product-discovery/assets` for `epic-portfolio-review`, `portfolio_facts` and `portfolio/`
finds nothing, and the `CHANGELOG.md` line says so.

## The contract suites (D-6)

| Port | Suite in `tests/portfolio_contracts.py` | Tests | Classes in `tests/test_portfolio_contracts.py` | Wrong-kind test |
|---|---|---|---|---|
| `SpineReader` | `SpineReaderContract` | 20 | `TestSpineAdapter`, `TestFakeSpine` | `changes` returns a tuple |
| `GitHistory` | `GitHistoryContract` | 10 | `TestGitAdapter`, `TestFakeHistory` | `trace_count` returns a list |
| `RoadmapReader` | `RoadmapReaderContract` | 3 | `TestRoadmapAdapter`, `TestFakeRoadmap` | `issues` returns mappings |

The real adapters run on the replayed repository that the fixture `repo` of
`tests/test_portfolio_adapters.py` builds, and the fakes are those of
`tests/test_portfolio_services.py`; both are imported.

## Coverage and mutation runs (D-3)

No test of the present behaviour was added: no line the tasks change was missed.

Coverage with the five `tests/test_portfolio_*.py` files of the base and the suites of 3.1 saw the
package, which the tests import in their own process:

| Task | File under `skills/epic-portfolio-review/scripts/` | Lines missed | Of which in lines the task changes |
|---|---|---|---|
| 3.2 | `portfolio/adapters/git.py` | 0 of 63 | 0 |
| 3.2 | `portfolio/adapters/roadmap.py` | 0 of 22 | 0 |
| 3.2 | `portfolio/adapters/spine.py` | 2 of 77: 23, 102 | 0 |
| 3.3 | `portfolio/models.py` | 0 of 39 | 0 |
| 3.3 | `portfolio/services/references.py` | 0 of 51 | 0 |
| 3.3 | `portfolio/services/status.py` | 1 of 62: 34 | 0 |
| 3.4 | `portfolio/services/tickets.py` | 0 of 14 | 0 |
| 3.4 | `portfolio_facts.py` | 23 of 23 | the mutation run below |

Coverage reported every line of `portfolio_facts.py` as missed while its tests pass: they start it
as a child process. The mutation run took its place, D-3's command with
`tests/test_portfolio_facts.py`, in 1 min 43 s:

| Script | Mutants | Killed | Survived | Skipped | In lines 14 to 18, which task 3.4 changes |
|---|---|---|---|---|---|
| `portfolio_facts.py` | 73 | 38 | 22 | 13 | 0: the tool mutates no import line |

The 22 survivors are in lines 12, 22, 24, 27, 29, 31 and 36, which the task does not change, and
are left (D-3). The line numbers are those of the base.
