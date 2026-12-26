> Derives from: the EPIC `own-code-repository-tools` in `proposal.md`

## Records touched

Spec `lint-contract` (one requirement added) and spec `quality-checks` (one requirement modified,
one added), in `specs/`; specs `code-principles-governance` and `roadmap` are read, not changed.
`own-code-gate` DEC-2 (no type check there), DEC-3 and D-2 (the Ruff list), DEC-4 and D-3 (the
guard and its decision line), D-1 (the settings), D-4 (the target); `own-code-architecture` D-1 (its
test of the rows), D-2 (the rows) and D-4 (drafts until read; one new draft row, D-10); rules P-0009,
P-0013, P-0019, P-0020; issues 469, 690, 691. The test files are `own-code-tests`, the scenario
count is `own-code-scenario-count`.

## Context

Measured on this branch at 4580361c, 2026-12-25: Ruff 0.17.5 with the scaffold's `ruff.toml.tmpl`,
and mypy 1.20.2 with the settings of D-11 and the stub package `types-PyYAML`. Neither list exists
yet, so these are findings, not entries; task 1.1 replaces the Ruff figures by the gate's entries
and task 1.2 writes the type list.

| Area (D-5) | Files | Ruff findings | Type errors |
|---|---|---|---|
| 1 Single-file tools: `pr_trace.py`, `spine_ids.py` | 2 | 2 | 0 |
| 2 Packaging and generators: `bundle_gen/`, `docs_site/`, `setup_manifest.py`, `skill_inventory.py`, `artefact_overview.py` | 8 | 36 | 112 in 5 files |
| 3 Scenario tools: `scenarios/`, `scenario_run.py`, `trigger_*.py`, `langfuse_route.py`, `outcome_upload.py` | 19 | 100 | 173 in 17 files |
| 4 `repo_lint/` | 13 | 129 | 66 in 7 files |
| 5 `roadmap/` | 8 | 17 | 53 in 3 files |
| `tools/` | 50 | 284 in 34 files | 404 in 32 files |

- Type errors by code: 163 `type-arg`, 94 `no-untyped-call`, 90 `no-untyped-def`, 14
  `no-any-return`, 11 `var-annotated`, 11 `arg-type`, 7 `union-attr`, 4 `assignment`, 10 of five
  other codes. With one section per failing module that names its codes (D-11), mypy reports
  nothing on the 50 files: tried on this commit.
- `repo_lint/lint.py`: 2,234 lines, 110 functions, 88 Ruff findings, 33 type errors; 41 commits in
  30 days; none of the 4 open pull requests edits it.
- `tools/` has 9 environment reads (`TID251`) in 6 files.
- `tools/` imports three packages outside the standard library: `yaml`, `jsonschema`, `referencing`.
  `tools/` has no `__init__.py` at its root. The stubs of `rpds`, which `jsonschema` needs, stop
  mypy below Python 3.12.
- 10 exception classes in 8 files; 4 break the naming rule `N818`; `PostRefused` extends `SystemExit`.
- `requirements-quality.txt` pins Ruff and no mypy; the scaffold pins `mypy==1.20.2`.
- `tools/roadmap` is installed elsewhere as `skillery_roadmap`, for Python 3.10 and later, with
  relative imports; `lead-precheck.py` imports its `derive`.
- The code index is 593 commits behind and does not resolve the symbols of `lint.py`.

## Decisions

### D-1 The baseline and the assumptions are settled before any code changes
This PLAN was derived before `own-code-gate` and `own-code-architecture` were delivered (decisions
log, 2026-12-25), so seven points about them are assumed. Task 1.1 measures the baseline from the
delivered gate and checks each assumption; if one fails, delivery stops and the PLAN is revised or
the EPIC re-shaped. Because: a figure invented now would be wrong then. So: the builder fills
`evidence/baseline.md`, adds a line to `evidence/decisions-log.md` only when it stops, and changes
no other file in that task.

| Id | Assumed | Falsified when |
|---|---|---|
| A-1 | The Ruff baseline is the keys of `[lint.per-file-ignores]` in the root Ruff settings that name a file of `tools/`, one key per file with its codes (`own-code-gate` D-2); the Context table is close to it | a key for `tools/` is a wildcard or a folder (the template's own lasting lines are no debt and stay), or the number of such keys differs by more than a tenth from 34 |
| A-2 | The guard run by the gate (`check_test_integrity.py --settings origin/develop`) compares the Ruff settings and the type settings, and fails on a changed, removed or added entry unless a line holds a decision id and the file's name, in a commit message since the merge base or in a file of an open change; this is the gate's fourth key decision and its third design decision | the guard ignores the type settings file; or it fails on a removed entry whose commit message holds the line; or it passes on a removed entry with no such line anywhere |
| A-3 | The root `ruff.toml` keeps the template's line that exempts `**/config_resolver.py` from `TID251` | the line is absent |
| A-4 | `make check-own-code` exists, is a prerequisite of `validate`, and runs `ruff check`, `ruff format --check` and the guard; CI runs it in one step with `continue-on-error: true` after installing the Ruff pin; `tests/test_own_code_gate.py` exists; no type check runs (`own-code-gate` D-4, DEC-2) | the target, the step or the test file is absent, or the target already runs mypy |
| A-5 | Where `own-code-architecture` is delivered, which is when `tests/test_code_records.py` exists on the task's branch: its test (D-1) fails on a Python file that no component row names and on one that two rows name; a new file inside a folder a row names (`tools/repo_lint`, `tools/scenarios`, `tools/roadmap`) is named by that row; a new file directly under `tools/` is named by none and gets a row by D-10; a `draft` row passes that test and `make check-records`. Where it is not delivered, the verdict is "not delivered" and nothing stops (D-10) | the test exists and fails on `tools/repo_lint/reading.py`, or on the draft row of D-10 |
| A-6 | `tools/roadmap` is in this EPIC, as the last area | the records or `own-code-shipped-scripts` claim it |
| A-7 | The root Ruff settings set `target-version = "py310"` (`own-code-gate` D-1), so Ruff checks `tools/roadmap` for the Python it is installed on | the key holds another version |

### D-2 The comparison report
"Behaviour unchanged" (DEC-4) needs a proof a reader can check. Each stage that changes code writes
`evidence/compare-<n>.md` from the same commands run on the stage's base commit and on its head.
Because: the outputs are exact, the commands exist, and no script has to be written. So: the lead
records the base values before the stage's first edit and the head values before its pull request,
and the stage passes only when every row is equal.

| Row | Command | Equal means |
|---|---|---|
| Lint on the repository | `REPO_LINT_DATE=2026-01-01 python -m tools.repo_lint --json <f>` | same exit code, same text, same JSON bytes |
| Generators | `make bundles skill-inventory artefact-overview roadmap` | `git status --porcelain` prints nothing |
| Tests | `python -m pytest tests/ -q -n auto` | collected not lower, passed not lower, skipped not higher |
| Existing tests changed | `git diff --diff-filter=MDR --stat <base> -- tests/` | none (added files do not show), but the two edits D-3 names |

The setup manifest is written by `make bundles`. `docs_site/publish.py` writes only at a release:
its row is its tests. The repository is clean, so the lint row proves the runner and not each
check. The checks are proved in stage 4 by tests of whole messages (D-4) and in stage 5 by
unchanged bodies (D-7); the lint fixtures of the success measure run in the Tests row.

### D-3 No existing test changes
A change to code and to its test leaves nothing fixed to compare against. A stage edits no existing
test file. Because: the unchanged suite is then the proof of the code, and cleaning the tests is
`own-code-tests`. So: a stage may add test files (D-4) and nothing else under `tests/`. Two edits
are excepted: task 1.2 adds one test to `tests/test_own_code_gate.py` (D-11), and task 5.7
retargets three patches (D-7).

### D-4 A line with no test gets one before it changes
A refactored line that no test runs can change unnoticed. Before a file is edited, the builder runs
`python -m pytest <its tests> --cov=tools --cov-report=term-missing` (coverage is pinned in
`requirements-quality.txt`), reads the file's row, and writes a test of the present behaviour for
each missed line the task will change, in the file `tests/test_<name>_present.py` that the task
names (one per module or per group of small modules), committed first. A line
run only in a child process shows as missed: the builder names the test that starts the process,
or writes one. Because: tests are added only where evidence says one is missing. So: the test
asserts what the code does today, right or wrong; a bug found becomes an issue (DEC-4). Where the
missed line needs a paid model or the network, the task leaves the line unchanged and the file
stays listed (D-9). In `repo_lint` the existing tests mostly assert a part of a message, so for
each check function stage 4 edits, the present test asserts the whole returned list, equal, on a
tree where the check fires. An added test file passes Ruff and enters no list. The scaffold's
`mutate_changed.py` is run only when a reviewer doubts a test.

### D-5 What cleaning a file means
A finding can be removed in ways that change behaviour, and the lists hide a listed finding from
Ruff and mypy. The builder removes each finding by the smallest edit that keeps behaviour.
`tasks.md` calls the following `QA`: the task first deletes its files' entries (the key in
`ruff.toml`, the section in `mypy.ini`; a task for named rules deletes those codes only), then
fixes until `ruff check <files>` reports nothing and `mypy`, run on the whole of `tools/`, reports
nothing, and commits the deletion with the fix. The commit message holds the decision line: this
decision's id and the name of each settings file the commit changes. From that commit the gate
guards the file. Because: the guard refuses a removed entry without such a line (A-2), and a line
in a commit message lifts it for that branch only.

A line in this file or in `evidence/decisions-log.md` would lift the guard for every pull request
of the repository while this change is open, so that no entry could be refused. So: neither file
holds a decision id and the name of a settings file on one line (they say "the Ruff settings" and
"the type settings" there). Task 1.1 tries it, and the lead searches both files before each
stage's pull request and rewords a line found.

A file a task creates enters no list and passes both checks. Typing a function changes what mypy
says about its callers in other files, so the whole of `tools/` is checked, not the task's files:

- A caller that is clean (it has no section) and now fails is fixed in the same task, by the
  smallest edit; its file joins the task. More than three such files: the task stops and the
  lead splits it.
- A caller that still has a section and now fails on a code it is not listed for gets that code
  added to its section, with the decision line, and a line in `evidence/compare-<n>.md`; the
  caller's own task removes the section.
- mypy does not report a listed code that no longer fails. The stage's last task deletes each
  section left for the area's files, runs `mypy`, and restores only the codes that fail.

| Finding | Edit | Trap |
|---|---|---|
| Magic value `PLR2004` | a named constant in the same module, above its first use | no shared constants module |
| `zip` without `strict` (`B905`) | `strict=False` | `strict=True` raises where today it truncates |
| Too complex or too long (`C901`, `PLR0912`, `PLR0915`) | extract private functions; statements keep their order | no early return that skips a message |
| Too many arguments (`PLR0913`) | keyword-only arguments grouped in the dataclass that exists (`Deps`, `Policy`), else a private dataclass in the module | no caller outside the module changes its call |
| Exception name `N818` | rename to `…Error` in the module where the class is, keep the old name as an alias | not when the class name is printed: then the file stays listed for `N818`; no class moves to another module (DEC-1) |
| Missing generic or annotation | the real type; `dict[str, object]` for parsed YAML or JSON | no `Any`, `cast` to silence, or `type: ignore` |
| Call of a function that a later task types (`no-untyped-call`) | none: the caller's section keeps that one code; the last task of the stage that types the callee removes it (the rule above) | never an annotation in a file of a later task |
| `tools/roadmap` | syntax valid on Python 3.10, imports relative | no import of another `tools` package |

### D-6 Environment reads go through one module
The rule `TID251` forbids `os.environ` outside the module that reads configuration, and the 9 reads
in `tools/` can leave the list only by moving. A new module `tools/config_resolver.py` holds three
functions: `environment()` returns a copy of the environment, `require(name)` returns
`os.environ[name]`, `optional(name, default=None)` returns `os.environ.get(name, default)`. Because: the
gate's settings exempt exactly that file name (A-3); the reads stay at call time, so a test that
sets a variable still works; and the alternative is entries that never leave. So: `require` raises
the same `KeyError`. The three tools that insert the repository root in `sys.path`
(`outcome_upload.py`, `scenario_run.py`, `trigger_upload.py`) import it after the insert. The
others are run as modules (`python -m tools.pr_trace` in the workflow, `python -m
tools.trigger_run` in `tests/evals/README.md`); a tool that a workflow, the `Makefile` or a page
runs by its path, with no insert, keeps its reads and stays listed (D-9): none at planning. Its
test is `tests/test_tools_config_resolver.py`, a name no other open change uses. Not: the
scaffold's `config_resolver.py` (`ConfigResolverABC`, `env_property`), which is the typed settings
class per tool that DEC-1 declined with the four layers; only its file name is reused.

### D-7 How `lint.py` is split
`lint.py` is imported by six modules of `checks/`, which call its helpers as `lint.<name>`, and
three tests replace `lint._bundle_list`. A check module that imports `lint` while `lint` imports it
back fails on whichever is imported first. The split therefore has three layers, each importing
only the one before: `tools/repo_lint/reading.py` (everything above the comment "checks" of
`lint.py`: the first constants and the read layer; a later constant moves with its check),
the check modules, and `lint.py` (re-exports, `ALL_CHECKS`, `METHOD_CHECKS`, `ADVISORY_CHECKS`,
`main`). Because: it has no cycle, `contract.py` still imports no lint code, and the six existing
modules keep working through the re-exports. So:

- A function moves with its body unchanged, in the order it has in `lint.py`; the split fixes no
  finding. Stage 4 cleaned the file first, so the new modules enter no list; a function that kept a
  listed finding (D-9) is not moved and stays in `lint.py`.
- New modules, by the section comments of `lint.py`: `checks/skill_files.py` (frontmatter,
  description, size, name, `missing_skill_dirs`, `skill_size_report`), `checks/catalogue.py`
  (facets, use cases, dependencies, folders, quality files, register, `readme_inventory_gaps`),
  `checks/bundles.py`, `checks/links.py` (AsciiDoc, broken links, spec links,
  `groomed_spec_purpose`), `checks/lean.py` (prose budget, pointers), `checks/ownership.py`
  (orphans, duplicates, Boundary, Related, `cross_skill_paths`, `agent_skill_alignment`), `checks/foundation.py` (canonical binding, hooks, mods, body, binding size,
  activity tools, orchestration, `wip_isolation`, `procedure_preload`), `checks/agent_standard.py`
  (conformance, persona, workflow lead and criteria), `checks/role_inventory.py` (also the appetite
  readers), `checks/retired.py` (the two retired-name checks, record single source). A check
  not named here goes to the module of the check defined just above it.
- A private helper or a constant goes with its only user's module. One that functions of two of
  the new modules use goes to `reading.py`, in the task that moves the read layer: found at
  planning are `_body`, `_agent_skill_lists`, `_bundle_membership`, `_primary_skill` and
  `_INSTALLED_FOLDERS`; that task searches for the others. One found later moves to `reading.py`
  in the task that finds it. So a new check module imports from `reading.py` and from no other
  new check module, and never from `lint`.
- `lint.py` re-exports every name it had, in the form `from m import name as name`, which Ruff and
  mypy read as intended. The name test of INV-2 holds the names and stays in the suite.
- That no body changed is checked once, not by a lasting test, which would forbid every later
  edit. The command below runs on the stage's base and on its head with the same Python, and
  `diff` of the two outputs is empty; both go into `evidence/compare-5.md`:
  `python -c "import ast,hashlib,inspect,textwrap,tools.repo_lint.lint as l;[print(n,hashlib.sha256(ast.dump(ast.parse(textwrap.dedent(inspect.getsource(f)))).encode()).hexdigest()) for n,f in sorted(vars(l).items()) if inspect.isfunction(f)]"`
- A patch reaches a function only in the module where the function looks the name up. The three
  patches of `lint._bundle_list` in `tests/test_repo_lint_budget.py` stay until the role inventory
  moves, and are retargeted in that task to `checks.role_inventory._bundle_list` (D-3's exception).
- The retired-name check matches its word in any case and allows listed paths. `lint.py` still
  holds the word (the tuple and the re-exports) and stays allowed; `checks/retired.py` is added to
  the allowed paths in the task that creates it; the name test writes such a name split in two, as
  `tests/test_lint_contract.py` does.
- The pull request holds nothing else and merges when no other open pull request edits `lint.py`.

### D-9 What stays listed
Some findings cannot be removed inside the no-gos. A file stays on a list, for the rules or error
codes named, when removing the finding would change output, need an exemption, or need a test that
needs a paid model. Because: `inputs/qa.md` accepted that such a file does not stop its area. So:
the stage's last task writes each such file, code and reason in `evidence/compare-<n>.md`, and the
close sums them against the success measure.

### D-10 A new file directly under `tools/` gets a component row of its own
`own-code-architecture` D-2 names single files under `tools/`, and its test fails on a file no row
names (A-5), so `tools/config_resolver.py`, the one such file this EPIC creates, needs a row. This
EPIC starts after `own-code-gate` and may run beside `own-code-architecture`, so the row is written
by the one of the two delivered second. Where `tests/test_code_records.py` does not exist when the
file is created, the task adds no row: the builder of `own-code-architecture` then finds the file
on disk, and that EPIC's own test makes them write its row. Where the test exists, the
task that creates the file adds one row to `components.csv`: the next free id, the name
"Configuration reader", `package` `tools/config_resolver.py`, `runs_on` and the other cells as row
C-26 has them, `status` `draft`. Because: a row of its own names no file twice and edits no present
row, and the builder may write a draft and may not name a reader (`own-code-architecture` D-4). So:
the close names the row, or says that `own-code-architecture` writes it, and the owner reads it as
they read the rows of `own-code-architecture`; it becomes present at that reading. Trap: no agent writes `read_by` or runs `make page-read`; the
path is not added to C-26. A new file inside `tools/scenarios`, `tools/repo_lint` or
`tools/roadmap` needs no row (A-5).

### D-11 The type check of `tools/`
The gate runs no type check (`own-code-gate` DEC-2), so a file typed here could lose its types the
next day. A root `mypy.ini` holds the settings below, then one section per module of `tools/` that
fails today, `[mypy-tools.<module>]`, holding only `disable_error_code = <the codes it fails>`.
`make check-own-code` runs `mypy` with no argument after the two Ruff commands and before the
guard. Because: a section that names codes is the form of the Ruff list (`own-code-gate` D-2), so a
listed module cannot gain an error of a code it is not listed for; and the guard already compares a
file of this name (A-2). So:

```ini
[mypy]
python_version = 3.10
files = tools
mypy_path = .
explicit_package_bases = True
namespace_packages = True
strict = True
warn_unreachable = True
enable_error_code = ignore-without-code, redundant-expr, truthy-bool, possibly-undefined

[mypy-jsonschema,jsonschema.*,referencing,referencing.*,rpds,rpds.*]
follow_imports = skip
ignore_missing_imports = True
```

- These are the scaffold's `mypy.ini.tmpl` without its Pydantic plugin and its `tests` section
  (neither applies), with `files`, the Python of `tools/roadmap` (A-7) and the one section for
  `jsonschema`, whose stubs mypy cannot read below Python 3.12. No test compares the file with
  the template: the settings are this repository's own (DEC-8).
- `requirements-quality.txt` gains `mypy==1.20.2` (the scaffold's pin) and
  `types-PyYAML==6.0.12.20261223`; the CI step that installs the Ruff pin installs both. They are
  tools of the check: `tools/` imports neither.
- The list is written from mypy's own output, one section per file with an error, never a
  wildcard or a package. The settings test `test_type_settings_are_the_planned_ones`, added to
  `tests/test_own_code_gate.py`, holds the two sections above as data and fails when the file's
  `[mypy]` section or its `jsonschema` section differs from them in a key or a value, when any
  other section is not `[mypy-tools.<module>]` for a tracked file, or when such a section holds a
  `*` or a key other than `disable_error_code`.
- `quality.adoc` and `CONTRIBUTING.md` say what the gate now runs and that the decision line names
  the type settings file for the type list.
- The commit of task 1.2 that creates the file holds the decision line, as `QA`'s commits do.

Trap: `disable_error_code` or `exclude` in the `[mypy]` section, `ignore_errors`, and `files`
widened to `tests` or `skills` are each a no-go, and the settings test fails on each.

## Algorithm / approach

Six stages, one pull request each, in DEC-5's order: (1) baseline, the type check, and area 1, (2)
area 2, (3) area 3, (4) `repo_lint` cleaned in place, (5) the split, (6) area 5 and the close. A
stage runs: base values (D-2), missing tests (D-4), cleaning with its entries deleted (D-5), the
lists confirmed, head values. Every step is safe to repeat: a cleaning task run twice changes
nothing the second time.

Worked example, area 1: `pr_trace.py` reads `os.environ["GITHUB_EVENT_PATH"]` and has one Ruff key,
`"tools/pr_trace.py" = ["TID251"]`, and no section in `mypy.ini`. Task 1.5 adds `require` with its
test; task 1.6 replaces the read by `require("GITHUB_EVENT_PATH")` and deletes the key; `ruff check`
and `mypy` on the file report nothing; the guard sees a removed key and the decision line of the commit and passes; the
comparison shows the same lint output and test counts.

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | Each command of `tools/` gives the same exit code, text and written bytes for the same input as at the stage's base | history | holds: `lint.py` split, messages equal; breaks: a reworded message | create: a new module; update: an edited function; replace: a moved function; delete: a removed helper; bulk or import: a Ruff fix over many files; internal: none | service | builder: the existing tests of each tool, unchanged (D-3): for the lint `tests/test_lint_contract.py` (snapshots), `tests/test_lint_fixtures.py`, `tests/test_repo_lint_negative.py`; for the generators their freshness tests; for every other tool the test files that import it; plus D-4's tests. One property, "same output as the base", covers the five paths |
| INV-2 | Every name `tools.repo_lint.lint` had before the split is still its attribute, and each check function keeps its `__name__` | state | holds: a function moved and re-exported; breaks: a renamed function | create: none; update: a rename; replace: the split; delete: a dropped re-export; bulk or import: none; internal: none | model | builder: `tests/test_repo_lint_names.py`; one property, "every recorded name is an attribute", covers the three paths |
| INV-5 | Every module of `tools/` passes the type check of D-11, or the type list holds it for each error code it fails | state | holds: a listed module with a `type-arg` error; breaks: an unlisted module with an error and a green gate | create: a new module; update: an edit; replace: a moved file whose section stays; delete: a deleted file whose section stays; bulk or import: none; internal: none | service | builder: `make check-own-code` for create and update; `test_type_settings_are_the_planned_ones` for replace and delete; one property, "every section is a tracked module of `tools/` and names codes only" |

| INV-6 | No change of this EPIC makes `tools/` import a package outside the standard library other than `yaml`, `jsonschema` and `referencing` (`inputs/qa.md`, Q7; a no-go) | history | holds: a new module importing `dataclasses`; breaks: `import pydantic` in a cleaned file | create: a new module; update: a new import in an edited file; replace: none; delete: none; bulk or import: none; internal: none | service | lead: before each stage's pull request, `git diff <stage base> -- tools/ \| grep -E '^\+\s*(import\|from) '` and each line read; one property, "every added import is of the standard library, of `tools` or of the three packages", covers the two paths. No lasting test: the no-go allows one new check, the type check |

That a file which left the Ruff list stays clean is `own-code-gate`'s requirement and scenario, not
restated here.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| An assumption of D-1 fails | task 1.1 | stop; log it; revise the PLAN (change check) or re-shape; no code task starts |
| mypy with D-11's settings reports an error in a module after its section is written | task 1.2, `mypy` | add the missing code to that module's section; never a code in `[mypy]` |
| mypy or the stub package is not installed | `make check-own-code` fails naming `mypy` | `make install`; the target does not skip the check |
| The guard fails on a settings file | `make check-own-code` | the commit that changed the file lacks the decision line: amend its message; if the line is there, A-2 failed: stop |
| The guard passes on a list change that has no decision line | task 1.1's trial, or the lead's search before a stage's pull request | a line of this file or of the decisions log holds a decision id and a settings file's name: reword it |
| Typing a function turns another file red | `mypy` on the whole of `tools/` | D-5: fix a clean caller in the same task; add the code to a listed caller's section, with the decision line |
| A cleaned module still fails on a call into a module of a later task | `mypy` reports `no-untyped-call` only | D-5's row: its section keeps that code; the last task of the callee's stage removes it |
| A section lists a code that no longer fails | the stage's last task deletes the section and runs `mypy` | only the codes that fail are restored |
| A row of the comparison differs | the lead, before the stage's pull request | undo the edit that caused it; if the cause is a bug the old code hid, keep the old behaviour and open an issue |
| A check stops firing after the split (issue 469) | a negative test or a fixture pair fails | the function was changed, not moved: restore its body from the base |
| An import cycle | `python -c "import tools.repo_lint.checks.<m>"` for each module, first in a fresh interpreter | move the shared helper to `reading.py` |
| The lint flags a file that now holds the retired word | `make lint` | add the module's path in the same task, or write the name split in a test (D-7) |
| A patched name no longer reaches the moved function | the patching test fails | retarget the patch to the module that holds the function (D-7) |
| A check's message is reworded or reordered in stage 4 | the whole-message test of D-4 | restore the message |
| A stage adds an import of another package to `tools/` | the lead's search of INV-6 | remove the import; the stage does not open its pull request with it |
| A finding has no behaviour-keeping fix | the builder, in the task | the file stays listed (D-9); never a `noqa` or a `type: ignore` |
| Another pull request edits `lint.py` during the split | `gh pr list` before the merge | wait for it to merge, rebase, run the comparison again |
| `own-code-architecture`'s test fails on a new file (it can arrive on `develop` during delivery) | `make validate` | directly under `tools/`: the draft row of D-10 is missing, add it in the task at hand; inside a folder, or with the draft row present: A-5 failed, stop. Never edit a present row |
| The owner has not read the draft row back at the close | the row is still `draft` in `components.csv` | the close names it as open; a draft row keeps the records checks green, so the archive does not wait |
| `make validate` is red for a cause outside the stage | the gate log | fixed outside the EPIC; the stage waits |

## Risks / Trade-offs

- **RISK-1** A lint check silently stops firing after the split. Possible, high. Mitigated: D-7's
  unchanged bodies, INV-1, INV-2.
- **RISK-2** The split conflicts with open work. Likely, medium. Mitigated: stage 5 is alone, short
  and merged when no other pull request edits the file; stage 4 edits it in place and conflicts as
  any change does.
- **RISK-3** A fault in `tools/roadmap` stops the unattended lead. Unlikely, high. Mitigated: last
  area; `tests/test_lead_precheck.py` and the roadmap tests unchanged; D-5's last row.
- **RISK-4** The work outgrows LARGE (scope trap). Possible, medium. Cut: the stages are DEC-5's
  order; a stage not reached stays listed and the close names it.
- **RISK-6** The PLAN is stale when delivery starts, since it precedes two EPICs. Likely, medium.
  Mitigated: D-1; the lists, not the Context table, are the baseline.
- **RISK-7** Some findings stay (D-9), so "0 on the list" is missed by a few named files. Likely,
  low. Accepted by the owner in the closing round.
- **RISK-8** `tools/config_resolver.py` is a module the EPIC did not name. Certain, low. Accepted
  by the owner in the closing round.
- **RISK-9** No impact analysis was run at planning (stale index). Possible, medium. Mitigated:
  task 1.1 re-indexes and runs it; a HIGH or CRITICAL result splits the task.
- **RISK-10** The type check slows `make validate` or breaks on a new mypy or stub release.
  Possible, low. Mitigated: both are pinned exactly; task 1.3 records the seconds of a cold and a
  warm run in `evidence/baseline.md`. For the owner in the closing round.
- **RISK-11** A pull request of other work that edits a listed module of `tools/` meets the type
  check from stage 1 on and may fail on a code its module is not listed for. Likely, low.
  Accepted as the purpose of the check; the changelog line of stage 1 says how to run it.
- **RISK-12** A file of another open change holds a decision id and a settings file's name on one
  line, and the guard then passes every list change in the repository. Possible, medium. This
  EPIC keeps its own files free of such a line (D-5) and cannot hold others to it; the trial of
  task 1.1 shows it, and the cause is then reported to that change's owner.

## Open Questions

None. Both rounds of `inputs/closing-round.md` are answered, and the PLAN is written on the
answers. The reading of D-10's row is the owner's act at the close.
