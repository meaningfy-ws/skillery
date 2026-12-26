# Comparison: stage 4

## The rows of D-4

`<base>` is `git merge-base origin/develop HEAD` = 7ec0b408, which is `origin/develop`; the head is
d14fe8ae with this commit on top. The base values were taken on 2026-12-26 before the first edit,
on 0c920c37, which differs from the base only in the hand-over note of stage 3 and the roadmap
page made from it.

| Row | Base | Head | Holds |
|---|---|---|---|
| Tests | 6,590 collected: 6,509 passed, 55 skipped, 26 xfailed | 6,688 collected: 6,599 passed, 59 skipped, 30 xfailed | yes: see below |
| Existing tests | | prints nothing | yes |
| Shipped paths | | 8 lines, each starts with `M` | yes |
| Imports | | one added, `from dataclasses import dataclass` in `adapters/appsmith.py`, the standard library; `import tomllib` removed and added again in `cli.py`, `secrets.py` and `services.py`, a reorder | yes |
| Help text | exit 0 | same exit code and bytes for `python -m platform_state.cli --help` and for `capture --help`, `drift --help`, `load --help` and `demo --help`, the four subcommands its parser defines; `cli.py` is the one changed file that builds an argument parser | yes |
| Generated | | `make bundles`: `rendered 115 file(s)/copies from bundles.yaml.`; `git status --porcelain` names no generated file | yes |
| List and silencers | 44 keys under `skills/` | 42 keys: 2 removed, 6 with fewer codes; the second command prints nothing | yes |
| What stays | | the table below | yes |

Tests: the 48 distinct skip lines of the base are all among the 52 of the head, so no test the base
ran is skipped. The four new skip lines are in the new file `tests/platform_contracts.py`: the test
of `Refused` for `_NoScanner`, which D-6 names, and three that delivery decisions D-20 and D-21
record (`FakeTool` has no id and no address and its `version` cannot fail; the test `Scanner` can
always run). `gitleaks` is installed on this machine, so `TestGitleaks` ran. The head has 98 tests
more: 96 in `tests/test_platform_contracts.py` (88 pass, 4 skip, and the four wrong-kind tests fail
as expected, `xfail`, strict) and 2 in `tests/test_platform_state_appsmith_present.py`. The head run
itself gave 6,597 passed and 2 failed: `test_committed_html_page_is_fresh` and its twin in
`tests/test_roadmap_page.py`, because `docs/development/roadmap.html` was older than the ticked
boxes of `tasks.md`; after `make roadmap`, which this commit holds, both pass. Both runs used their
own `--basetemp`.

After these values were taken the tester added `tests/test_platform_state_adversarial.py`, 57
cases that all pass (D-24), so the suite of the pull request's head holds 6,745 tests.

The base moved before the merge: `develop` went to 2247fb1f, with a fix of other work, and was
merged into the branch (D-26). The Tests row taken again on both sides: the base, in a checkout of
2247fb1f without the docs toolchain, has 6,590 tests (6,503 passed, 61 skipped, 26 xfailed); the
head, with that merge, has 6,745 (6,656 passed, 59 skipped, 30 xfailed). The 155 more are the 96,
the 2 and the 57 named above. The base's skip lines are all among the head's but four of
`tests/test_docs_site.py`, which the checkout skips for the missing toolchain and the head runs;
the head's four new ones are those of `tests/platform_contracts.py`. The other rows are diffs
against the merge base and read the same after the merge: 8 shipped paths, each `M`; no existing
test changed; 42 keys under `skills/`.

Imports: the other two lines the command prints are no imports: the docstring of the dataclass
`_Import` in `adapters/appsmith.py` holds the word `import`, and one comparison in
`adapters/nocodb.py` has a comment that holds the word `from`.

What stays in the keys of the stage's 8 files:

| File under `skills/platform-realisation/scripts/platform_state/` | Code | Reason |
|---|---|---|
| `adapters/appsmith.py` | `TID251` | stays by D-5: an environment read; no module is added to a shipped package |
| `adapters/n8n.py` | `TID251` | stays by D-5: the same |
| `adapters/nocodb.py` | `TID251` | stays by D-5: the same |
| `secrets.py` | `TID251` | stays by D-5: the environment read of `Gitleaks._run` |
| `cli.py` | `BLE001` | stays by D-5: the last clause of `main`; a narrower clause lets through what is caught today |
| `services.py` | `PLR0913` | stays by D-5: `load` takes seven arguments, and `cli.py` and `tests/test_platform_state_load.py` call it, so its signature is kept |

`N818` leaves the key of `models.py`: the exception is `RefusedError` and `Refused` is its alias.
No path prints the name: `main` of `cli.py`, the package's only entry, catches it first and prints
its text; the two `type(error).__name__` of `cli.py` cannot see it (`read_target` catches four
built-in types, and the last clause of `main` comes after the one for `Refused`); the three
`{error!r}` of `secrets.py`, `services.py` and `adapters/nocodb.py` catch built-in types only.

The keys of `demo.py` and `models.py` leave the list. `PLR0913` is fixed for `_import` of
`adapters/appsmith.py` and for `_refuse_load` and `_apply` of `services.py`, each called only
inside its own file. `C901` is fixed for `_removals` of `adapters/nocodb.py`: its three refusals
move, in their order, to `_refuse_removals` below it.

Files a scaffold copies: none of the eight; a search of `skills/project-setup` and
`skills/product-discovery/assets` for `platform_state` and `platform-realisation` finds nothing,
and the `CHANGELOG.md` line says so.

## The contract suites (D-6)

| Port | Suite in `tests/platform_contracts.py` | Tests | Classes in `tests/test_platform_contracts.py` | Wrong-kind test |
|---|---|---|---|---|
| `PlatformTool` | `PlatformToolContract` | 14 | `TestNocodbTool`, `TestAppsmithTool`, `TestN8nTool`, `TestFakeTool` (2 skipped, D-20) | one, on a tool written in the test file |
| `ReferenceSource` | `ReferenceSourceContract` | 6 | `TestNocodbToolReferenceSource`, `TestIds`, `TestNocoDB` | one |
| `RowStore` | `RowStoreContract` | 3 | `TestNocodbToolRowStore`, `TestFakeRows` | one |
| `Scanner` | `ScannerContract` | 4 | `TestGitleaks`, `TestNoScanner` (1 skipped, D-6), `TestScanner` (1 skipped, D-21) | one |

The real adapters run on the fake servers that their own test files build, and each fake is
imported from the file where it is. No live system is called.

## Coverage and mutation runs (D-3)

Coverage saw the package, which the tests import in their own process; no mutation run took
coverage's place.

| Task | File | Lines missed | Of which in lines the task changes |
|---|---|---|---|
| 4.3 | `adapters/appsmith.py` | 19 of 218 | 1: line 130, the `XSRF-TOKEN` cookie |
| 4.3 | `adapters/n8n.py` | 13 of 270 | 0 |
| 4.4 | `adapters/nocodb.py` | 22 of 445 | 0 |
| 4.5 | `cli.py` | 3 of 125: 14-15, 203 | 0 |
| 4.5 | `demo.py` | 0 of 29 | 0 |
| 4.5 | `models.py` | 1 of 105: 140 | 0 |
| 4.6 | `secrets.py` | 1 of 139: 94 | 0 |
| 4.6 | `services.py` | 8 of 199: 236-237, 310, 313-314, 316, 355-356 | 0 |

One test file of the present behaviour was added, `tests/test_platform_state_appsmith_present.py`,
with two tests of the missed line: the `XSRF-TOKEN` cookie goes back as a header, and no other
cookie does. It is committed before the cleaning of task 4.3 and passes on the adapter as it was
at f2480681, in a checkout of that commit (D-22). The line numbers are those of the base.
