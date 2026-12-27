# Findings of the held PLAN, for the next derivation

Secondary input. The PLAN derived on 2026-12-25 is held; commit 3155e8be keeps its `design.md`,
`tasks.md` and `tests/features/own-code-shipped-scripts.feature`. Ids `D-n` and `A-n` below are of
that PLAN. Every figure is of 2026-12-25 at 3408cc60, before `own-code-gate` is delivered: measure
again before relying on one. Method and per-file table: `evidence/baseline.md`.

## What corrected the shape

- **DEC-3's assumption is false.** The scaffold's `tests/mutate_changed.py` does not run on this
  repository: it imports `tests.changed` and mutates `<package>/<layer>/` against
  `tests/unit/<layer>/`.
- **The tool under it runs directly on a script.** `fermut run --no-cache --no-history
  --no-coverage --no-fail --python .venv/bin/python <script> --tests <test file> --json <file>`.
  Tried on `skills/service-reliability/scripts/decide_action.py`: 177 mutants, 112 killed, 36
  survived, 29 skipped, 11 seconds. It leaves a `.fermut/` folder at the root, which git does not
  ignore. Tests that start the script as a process kill mutants too (a throwaway trial: 18 of 19).
  Not tried: several test files in one run, a template with `<<PACKAGE>>`.
- **DEC-3 against DEC-4.** DEC-3 says the characterising tests are merged before the cleaning; one
  pins pull request and one cleaning pull request per stage gave up to 46, against DEC-4's
  "about 20".
- **`check_port_contracts.py` does not find these ports.** It looks for `<Thing>ABC` under a folder
  `adapters`; the seven ports are named otherwise and four are protocols.
- **Some findings have no fix that keeps behaviour:** `TID251` (20 findings in 12 files), `BLE001`
  (7), `N818` where the class name is printed (in 8 scripts), `N802` in `config_resolver.py` (2). The
  success measure asks for 0 files listed and forbids an entry left.
- **The unattended demo runs the installed release**, not the checkout:
  `skills/epic-delivery/scripts/lead-automation.py` takes the precheck and the claim script from the
  plugin cache. Its cron form takes `--scripts-dir`, a folder holding `meaningfy-building/<version>/`
  and `meaningfy-core/<version>/`.
- **A changed scaffold check makes `quality/setup-manifest.json` stale**; `make bundles` renews it.
- **Lowest Python:** `check_stack.py` promises 3.8
  (`skills/stack-operations/references/stack-standard.md`); several scripts state 3.11.
- **`make platform-roundtrip`** is the by-hand check of the three platform adapters against real
  instances.
- **No test runs the steps of the template `tests/feature/test_example.py`**; `changed.py` is
  tested in `tests/test_test_suite_care.py`; no test names the template `config_resolver.py`.

## The counts

| Measure | Figure |
|---|---|
| Tracked Python under `skills/` | 70 files in 14 skills, 13,989 lines |
| Ruff findings (0.17.5, the scaffold's settings, Python 3.11) | 601 in 60 files; 396 are `PLR2004`; 78 fixable automatically |
| Strict type errors (mypy 1.20.2, missing imports ignored, 3.11) | 1,148 in 51 files; `no-untyped-call` 436, `no-untyped-def` 319, `type-arg` 152 |
| Files with a finding of either tool | 63; 7 are clean |
| Functions | 877, of which 500 fully annotated; 10 over 50 lines, in 6 files |
| Ports | 7 in `portfolio` and `platform_state`, and `ConfigResolverABC`, which DEC-2 leaves out |
| Implementations of the 7 ports | 19; `_Tool` cannot be built on purpose and `_NoScanner` never raises `Refused` |
| Scripts that read `sys.argv` without an argument parser | 21 (the gate runner's search, not measured again) |

## The six clashes with the earlier PLANs

Copied from the lead's cross-check of the four PLANs, 2026-12-25
(`/var/tmp/own-code-crosscheck-report.md`, a file outside the repository). "shipped" is the held
PLAN; "gate", "architecture" and "tools" are the PLANs of the three earlier EPICs.

Check 1, files two EPICs create, row 1:

| File | EPICs and tasks | Fix |
|---|---|---|
| `tests/test_config_resolver.py` (absent on `develop`) | tools 1.3 creates it for `tools/config_resolver.py`; shipped 16.6 creates it again for `skills/project-setup/assets/settings/config_resolver.py` | shipped names another file, or says it adds to the file tools 1.3 made |

Check 2, definitions both create, both rows:

| Definition | Created by | Owner, and who cites | Fix |
|---|---|---|---|
| "A scaffold check imports only the standard library" | gate INV-2 with `test_the_guard_imports_the_standard_library_only` (the guard only); architecture rule row XC-1 (the 15 checks); shipped INV-2 with `test_third_party_imports` | architecture XC-1 owns the rule; shipped's test is its check for all scripts; gate's test stays for the guard | shipped's invariant and its test cite XC-1 and gate's test |
| "A finding stays on a list when its fix would change behaviour", with the `N818` alias and printed-name exception | tools D-9 ("stays listed", written to `evidence/compare-<n>.md`) and tools D-5's `N818` row; shipped D-5 ("held") and D-3 step 2 | tools owns (delivered first); shipped cites and keeps only its four rules | shipped cites tools D-9 |

Check 4, assumptions the earlier PLAN contradicts, rows 4, 5 and 6:

| # | The held PLAN assumed | The earlier PLAN says | Fix |
|---|---|---|---|
| 4 | D-2 step 1 finds type findings with `mypy --python-version 3.11 --ignore-missing-imports --config-file /dev/null`; D-3 step 3 takes 3.11 as a script's lowest Python unless stated | gate D-1 and D-2: the list is made with the root `mypy.ini` at 3.10, missing imports reported; 8 files under `skills/` import `tomllib` and are listed for `import-not-found` | use the gate's `mypy.ini` with the list lifted, and say what happens to `import-not-found` for `tomllib` |
| 5 | A-7: the unattended scripts are five, falsified when `components.csv` gives another script the unattended lead's node | architecture D-2 gives DN-4 to whole areas (`skills/epic-delivery`, `skills/meaningfy-git-workflow`, `skills/rulebook`), so six more scripts carry it (`stage-feed.py`, `stop-gate.py`, `branch_state.py`, `census.py`, `closeout.py`, `rules.py`); `check_test_integrity.py`, one of the five, sits in C-10 without DN-4 | take the five from the source DEC-6 names (the audit's list), not from `runs_on` |
| 6 | A-3: the gate's settings carry no standing exemption for a rule of D-5 (minor) | gate D-1 keeps the template, whose line `"**/config_resolver.py" = ["TID251"]` exempts a file of stage 16 from such a rule; `per-file-ignores = {}` lifts that line too | name that template line as known, and lift only the debt entries |
