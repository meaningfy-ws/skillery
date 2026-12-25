> Derives from: the EPIC `own-code-repository-tools` in `proposal.md`

## Records touched

Spec `lint-contract` (one requirement added, `specs/lint-contract/spec.md`); specs
`code-principles-governance` and `roadmap` are read, not changed. `own-code-gate` DEC-1, DEC-3, DEC-8
(the settings and the lists); `own-code-architecture` DEC-1, DEC-4 (the component rows; two
planned rows beside C-19 and C-26 of `components.csv`, D-10); rules
P-0009, P-0013, P-0020; issues 469, 690, 691.

## Context

Measured on this branch at 4580361c, 2026-12-25, with the scaffold's `ruff.toml.tmpl` (Ruff 0.17.5)
and strict mypy 1.20.2 for Python 3.11. The gate's lists do not exist yet, so these are findings,
not list entries; task 1.1 replaces them by the entries.

| Area (D-5) | Files | Ruff findings | Type errors |
|---|---|---|---|
| 1 Single-file tools: `pr_trace.py`, `spine_ids.py` | 2 | 2 | 0 |
| 2 Packaging and generators: `bundle_gen/`, `docs_site/`, `setup_manifest.py`, `skill_inventory.py`, `artefact_overview.py` | 8 | 36 | 112 |
| 3 Scenario tools: `scenarios/`, `scenario_run.py`, `trigger_*.py`, `langfuse_route.py`, `outcome_upload.py` | 19 | 100 | 173 |
| 4 `repo_lint/` | 13 | 129 | 69 |
| 5 `roadmap/` | 8 | 17 | 54 |
| `tools/` | 50 | 284 in 34 files | 408 in 32 files |
| Tests that name `tools/` | 66 | 479 in 54 files | not measured |
| Other tests | 123 | 695 in 81 files | not measured |

- `repo_lint/lint.py`: 2,234 lines, 110 functions, 88 Ruff findings, 33 type errors; 41 commits in
  30 days; none of the 4 open pull requests edits it.
- Test findings: 849 composite assertions (`PT018`) in 107 files; 83 environment reads (`TID251`) in
  32 files; `tools/` has 9 environment reads in 6 files.
- `tools/` imports three packages outside the standard library: `yaml`, `jsonschema`, `referencing`.
- 10 exception classes in 8 files; 4 break the naming rule `N818`; `PostRefused` extends `SystemExit`.
- 25 of the 189 Python files under `tests/` are data (`tests/fixtures/`, `tests/lint_fixtures/`,
  inputs of `tests/scenarios/`); 4 of them hold 27 of the findings, some on purpose.
- Feature files under `tests/`: 61 files, 607 scenarios, none executed.
- `tools/roadmap` is installed elsewhere as `skillery_roadmap`, for Python 3.10 and later, with
  relative imports; `lead-precheck.py` imports its `derive`.
- The code index is 593 commits behind and does not resolve the symbols of `lint.py`.

## Decisions

### D-1 The baselines and the assumptions are settled before any code changes
This PLAN was derived before `own-code-gate` and `own-code-architecture` were delivered (decisions
log, 2026-12-25), so eight points are assumed. Task 1.1 measures the baseline from the delivered
lists and checks each assumption; if one fails, delivery stops and the PLAN is revised or the EPIC
re-shaped. Because: a figure invented now would be wrong then. So: the builder fills
`evidence/baseline.md` and changes no other file in that task.

| Id | Assumed | Falsified when |
|---|---|---|
| A-1 | The baseline is the number of list entries for `tools/` and `tests/` at the archive of `own-code-gate`; the Context table is close to it | a debt entry is a wildcard or a folder (the template's own lasting lines, such as `tests/**/*.py` for `PLR2004`, are no debt and stay), or the number of files with a debt entry differs by more than a tenth from the Context table's 34 for `tools/` or 135 for `tests/` |
| A-2 | The lists are Ruff's `per-file-ignores` and mypy's per-module sections in root settings files; removing an entry needs no decision line | the guard fails on a removed entry |
| A-3 | The root Ruff settings keep the template's line that exempts `**/config_resolver.py` from `TID251` | the line is absent |
| A-4 | Test modules are on the gate's mypy list (`own-code-gate` D-6 runs mypy on `tests`) and stay there: DEC-2 names the Ruff list only, and no task here fixes a type error in a test. A test file may leave the Ruff list while its mypy section stays | the guard refuses a test file whose Ruff entry is deleted and whose mypy section stays |
| A-5 | The component rows of `own-code-architecture` follow the five areas; a new file inside a folder a row names falls under that row; a new file directly under `tools/` has no row and gets one by D-10, and a `draft` row satisfies the records test | a row cuts across two areas, or its test fails on `tools/repo_lint/reading.py` |
| A-6 | `tools/roadmap` is in this EPIC, as the last code area | the records or `own-code-shipped-scripts` claim it |
| A-7 | The gate checks `tools/roadmap` for Python 3.10 or the builder can run Ruff with `--target-version py310` on it | neither is possible |
| A-8 | One pull request per stage is accepted, the largest being the test stages (54 and 81 files) | the owner or the gate caps a pull request below that |

### D-2 The comparison report
"Behaviour unchanged" (DEC-4) needs a proof a reader can check. Each stage that changes code writes
`evidence/compare-<n>.md` from the same commands run on the stage's base commit and on its head.
Because: the outputs are exact, the commands exist, and no script has to be written. So: the first
task of a stage records the base values, the last task the head values, and the stage passes only
when every row is equal.

| Row | Command | Equal means |
|---|---|---|
| Lint on the repository | `REPO_LINT_DATE=2026-01-01 python -m tools.repo_lint --json <f>` | same exit code, same text, same JSON bytes |
| Generators | `make bundles skill-inventory artefact-overview roadmap` | `git status --porcelain` prints nothing |
| Tests | `python -m pytest tests/ -q -n auto` | collected not lower, passed not lower, skipped not higher |
| Existing tests changed | `git diff --diff-filter=MDR --stat <base> -- tests/` | none in a code stage (D-3; added files do not show); in a test stage, no product file |

The setup manifest is written by `make bundles`. `docs_site/publish.py` writes only at a release:
its row is its tests. The repository is clean, so the lint row proves the runner and not each
check. The checks are proved in stage 4 by tests of whole messages (D-4) and in stage 5 by
unchanged bodies (D-7); the lint fixtures of the success measure run in the Tests row.

### D-3 Code and its tests never change in the same pull request
A change to both leaves nothing fixed to compare against. A code stage edits no existing test, and a
test stage edits no product file. Because: the unchanged suite is then the proof of the code, and
the unchanged code the proof of the tests. So: a code stage may add test files (D-4) and nothing
else under `tests/`. The one exception is in D-7.

### D-4 A line with no test gets one before it changes
A refactored line that no test runs can change unnoticed. Before a file is edited, the builder runs
`python -m pytest <its tests> --cov=tools --cov-report=term-missing` (coverage is pinned in
`requirements-quality.txt`), reads the file's row, and writes a test of the present behaviour for
each missed line the task will change, in `tests/test_<module>_present.py`, committed first. A line
run only in a child process shows as missed: the builder names the test that starts the process,
or writes one. Because: tests are added only where evidence says one is missing. So: the test
asserts what the code does today, right or wrong; a bug found becomes an issue (DEC-4). Where the
missed line needs a paid model or the network, the task leaves the line unchanged and the file
stays listed (D-9). In `repo_lint` the existing tests mostly assert a part of a message, so for
each check function stage 4 edits, the present test asserts the whole returned list, equal, on a
tree where the check fires. The scaffold's `mutate_changed.py` is run only when a reviewer doubts
a test.

### D-5 What cleaning a file means
A finding can be removed in ways that change behaviour. The builder removes each finding by the
smallest edit that keeps behaviour. The lists hide a listed finding from Ruff and mypy, so a task
first deletes its files' debt entries from the lists (a rule-family task: the rule codes it
fixes), then fixes until `ruff check <files>` and `mypy <files>` report nothing, and commits the
deletion with the fix; `tasks.md` calls this `QA`. From that commit the gate guards the file. For
a test file `QA` is Ruff only (A-4); a file a task creates enters no list and passes both.

| Finding | Edit | Trap |
|---|---|---|
| Magic value `PLR2004` | a named constant in the same module, above its first use | no shared constants module |
| `zip` without `strict` (`B905`) | `strict=False` | `strict=True` raises where today it truncates |
| Too complex or too long (`C901`, `PLR0912`, `PLR0915`) | extract private functions; statements keep their order | no early return that skips a message |
| Too many arguments (`PLR0913`) | keyword-only arguments grouped in the dataclass that exists (`Deps`, `Policy`), else a private dataclass in the module | no caller outside the module changes its call |
| Exception name `N818` | rename to `…Error`, keep the old name as an alias | not when the class name is printed: then the file stays listed for `N818` |
| Missing generic or annotation | the real type; `dict[str, object]` for parsed YAML or JSON | no `Any`, `cast` to silence, or `type: ignore` |
| A file parsed into a dictionary whose record has a dataclass | build the dataclass at the read | none was found at planning; `contract_checks.py` reads the registry raw on purpose, to report rows the loader refuses |
| `tools/roadmap` | syntax valid on Python 3.10, imports relative | no import of another `tools` package |

### D-6 Environment reads go through one module
The rule `TID251` forbids `os.environ` outside the module that reads configuration, and 9 reads in
`tools/` and 83 in the tests can leave the list only by moving. A new module
`tools/config_resolver.py` holds three functions: `environment()` returns a copy of the
environment, `require(name)` returns `os.environ[name]`, `optional(name, default)` returns
`os.environ.get(name, default)`. Because: the scaffold's settings exempt exactly that file name
(A-3); the reads stay at call time, so a test that sets a variable still works; and the
alternative is entries that never leave. So: `require` raises the same `KeyError`; a test builds a
child environment as `{**environment(), ...}`. A file run by its path that does not put the
repository root on `sys.path` (`tests/platform/roundtrip.py`, run by `make platform-roundtrip`)
cannot import `tools`: it keeps its reads and stays listed for `TID251` (D-9). The three tools
that insert the root (`outcome_upload.py`, `scenario_run.py`, `trigger_upload.py`) are routed. Not: a typed settings class per tool, which DEC-1 declined
with the four layers.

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
  not named here goes to the module of the check defined just above it. A private helper goes
  with its only caller's module; one called from two modules goes to `reading.py`. A
  moved function reaches a helper of another module by importing it by name from that module,
  never through `lint`.
- `lint.py` re-exports every name it had, in the form `from m import name as name`, which Ruff and
  mypy read as intended. The name test of INV-2 holds the names and stays in the suite.
- That no body changed is checked once, not by a lasting test, which would forbid every later
  edit. The command below runs on the stage's base and on its head with the same Python, and
  `diff` of the two outputs is empty; both go into `evidence/compare-5.md`:
  `python -c "import ast,hashlib,inspect,textwrap,tools.repo_lint.lint as l;[print(n,hashlib.sha256(ast.dump(ast.parse(textwrap.dedent(inspect.getsource(f)))).encode()).hexdigest()) for n,f in sorted(vars(l).items()) if inspect.isfunction(f)]"`
- A patch reaches a function only in the module where the function looks the name up. The three
  patches of `lint._bundle_list` in `tests/test_repo_lint_budget.py` stay until the role inventory
  moves, and are retargeted in that task to `checks.role_inventory._bundle_list`: the only edit to
  an existing test (D-3's exception).
- The retired-name check matches its word in any case and allows listed paths. `lint.py` still
  holds the word (the tuple and the re-exports) and stays allowed; `checks/retired.py` is added to
  the allowed paths in the task that creates it; the name test writes such a name split in two, as
  `tests/test_lint_contract.py` does.
- The pull request holds nothing else and merges when no other open pull request edits `lint.py`.

### D-8 Test stages are cut by rule, not by file
The test findings sit in 135 files, and 849 of 1,174 are one rule with an automatic fix. A test
task covers one rule family over the stage's files and names its command or its edit. Because:
three files per task would make about 45 tasks of the same edit. So: the automatic fix runs as
`ruff check --select PT018 --fix --unsafe-fixes <files>`, and the task then compares, per file,
the number of test functions (equal) and the sum of `assert` statements and of `and`/`or`
operators inside their conditions (not lower: a clause lost in a split lowers it). The counts
per file, tests then clauses, come from:
`python -c "import ast,sys;[print(f,sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test') for n in ast.walk(t)),sum(1+sum(len(b.values)-1 for b in ast.walk(n.test) if isinstance(b,ast.BoolOp)) for n in ast.walk(t) if isinstance(n,ast.Assert))) for f in sys.argv[1:] for t in [ast.parse(open(f).read())]]" <files>`
Ruff offers no fix for an assertion with a message or a comment; those are split by hand in a
task of their own. Every test task is one rule family. This departs from the three-file limit
of a task, as does the deletion of list entries inside each cleaning task (D-5: the two list
files come beside the task's three); both are put to the owner in the closing round.

### D-9 What stays listed
Some findings cannot be removed inside the no-gos. A file stays on a list, for the rules named,
when removing the finding would change output, need an exemption, or need a test that needs a paid
model. The 25 data files under `tests/` (Context) are never edited: a test expects their
findings by line, and the scenario inputs are hashed into recorded runs. Because: `inputs/qa.md`
accepted that such a file does not stop its area. So: the stage's
last task writes each such file, rule and reason in `evidence/compare-<n>.md`, and the close sums
them against the success measure.

### D-10 A new file directly under `tools/` gets a planned component row
`own-code-architecture` D-2 names single files under `tools/`, so `tools/config_resolver.py` and
`tools/exceptions.py` have no row, and its D-5 lets a present cell change only by a planned row
that the owner reads back. The task that creates the file adds one `draft` row to
`components.csv`: a copy of the present row (C-26 for `config_resolver.py`, C-19 for
`exceptions.py`) with the new path added to `package`. Because: the builder may write a draft
and may not name a reader or edit a present row. So: at the close the owner reads the two rows
back and they become `planned` with `realised_by` `own-code-repository-tools`; once this change
folder is archived, the archiver runs
`python skills/project-setup/assets/templates/quality/flip_records.py own-code-repository-tools architecture/modules/architecture/examples openspec/changes`.
Trap: no agent writes `read_by` or runs `make page-read`. A new file inside `tools/scenarios`,
`tools/repo_lint` or `tools/roadmap` needs no row (A-5).

## Algorithm / approach

Nine stages, one pull request each, in DEC-5's order: (1) baseline and area 1, (2) area 2, (3) area
3, (4) `repo_lint` cleaned in place, (5) the split, (6) area 5, (7) tests that name `tools/`, (8)
other tests, (9) the sorting table and the close. A code stage runs: base values (D-2), missing
tests (D-4), cleaning with its entries deleted (D-5), exceptions module, the lists confirmed, head values. Every step is safe to
repeat: a cleaning task run twice changes nothing the second time.

Worked example, area 1: `pr_trace.py` reads `os.environ["GITHUB_EVENT_PATH"]`. Task 1.3 adds
`require` with its test; task 1.4 replaces the read by `require("GITHUB_EVENT_PATH")`, removes the
file's entries, and the comparison shows the same lint output and test counts.

The sorting table (DEC-6), `evidence/feature-sorting.md`: one row per feature file with three
counts. A scenario is `manual` when it or its feature carries `@manual`; else `agent` when its
steps state what an agent, a model or a person in a session does or says; else `code`: its steps
name a command, a file or an exit code that a test could run. A scenario outline counts once. The
check: the three columns sum to `grep -cE '^\s*(Scenario|Scenario Outline):'` over the same files.

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | Each command of `tools/` gives the same exit code, text and written bytes for the same input as at the stage's base | history | holds: `lint.py` split, messages equal; breaks: a reworded message | create: a new module; update: an edited function; replace: a moved function; delete: a removed helper; bulk or import: a Ruff fix over many files; internal: none | service | builder: the existing tests of each tool, unchanged (D-3): for the lint `tests/test_lint_contract.py` (snapshots), `tests/test_lint_fixtures.py`, `tests/test_repo_lint_negative.py`; for the generators their freshness tests; for every other tool the test files of stage 7's rule that import it; plus D-4's tests. One property, "same output as the base", covers the five paths |
| INV-2 | Every name `tools.repo_lint.lint` had before the split is still its attribute, and each check function keeps its `__name__` | state | holds: a function moved and re-exported; breaks: a renamed function | create: none; update: a rename; replace: the split; delete: a dropped re-export; bulk or import: none; internal: none | model | builder: `tests/test_repo_lint_names.py`; one property, "every recorded name is an attribute", covers the three paths |
| INV-3 | No test function is removed or skipped and no file's count of asserted clauses (D-8) falls | history | holds: one composite assertion split in two; breaks: an assertion dropped in the split | create: none; update: a hand edit of a test; replace: none; delete: a removed test; bulk or import: the `PT018` fix; internal: none | service | builder: the per-file counts of D-8 and the Tests row of D-2; one property, "no count falls", covers the three paths |
| INV-4 | `tools/` imports nothing outside the standard library except `yaml`, `jsonschema` and `referencing` | state | holds: a new module importing `dataclasses`; breaks: `import pydantic` | create: a new module; update: a new import; replace: none; delete: none; bulk or import: none; internal: none | model | builder: `tests/test_tools_imports.py`; one property, "every import is allowed", covers the two paths |

That a file which left a list stays clean is `own-code-gate`'s requirement and scenario, not
restated here.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| An assumption of D-1 fails | task 1.1 | stop; log it; revise the PLAN (change check) or re-shape; no code task starts |
| A row of the comparison differs | the last task of the stage | undo the edit that caused it; if the cause is a bug the old code hid, keep the old behaviour and open an issue |
| A check stops firing after the split (issue 469) | a negative test or a fixture pair fails | the function was changed, not moved: restore its body from the base |
| An import cycle | `python -c "import tools.repo_lint.checks.<m>"` for each module, first in a fresh interpreter | move the shared helper to `reading.py` |
| The lint flags a file that now holds the retired word | `make lint` | add the module's path in the same task, or write the name split in a test (D-7) |
| A patched name no longer reaches the moved function | the patching test fails | retarget the patch to the module that holds the function (D-7) |
| A check's message is reworded or reordered in stage 4 | the whole-message test of D-4 | restore the message |
| The `PT018` fix changes a test | the per-file counts of D-8, or a failing test | revert that file and split its assertions by hand |
| A finding has no behaviour-keeping fix | the builder, in the task | the file stays listed (D-9); never a `noqa` |
| Another pull request edits `lint.py` during the split | `gh pr list` before the merge | wait for it to merge, rebase, run the comparison again |
| `own-code-architecture`'s test fails on a new file | `make validate` | directly under `tools/`: the draft row of D-10 is missing, add it; inside a folder, or with the draft row present: A-5 failed, stop. Never edit a present row |
| The owner has not read the draft rows back at the close | the rows are still `draft` in `components.csv` | the close names them as open; the archive waits for the reading, then the flip |
| `make validate` is red for a cause outside the stage | the gate log | fixed outside the EPIC; the stage waits |

## Risks / Trade-offs

- **RISK-1** A lint check silently stops firing after the split. Possible, high. Mitigated: D-7's
  unchanged bodies, INV-1, INV-2.
- **RISK-2** The split conflicts with open work. Likely, medium. Mitigated: stage 5 is alone, short
  and merged when no other pull request edits the file; stage 4 edits it in place and conflicts as
  any change does.
- **RISK-3** A fault in `tools/roadmap` stops the unattended lead. Unlikely, high. Mitigated: last
  code area; `tests/test_lead_precheck.py` and the roadmap tests unchanged; D-5's last row.
- **RISK-4** The work outgrows LARGE (scope trap). Possible, medium. Cut: the stages are DEC-5's
  order; a stage not reached stays listed and the close names it.
- **RISK-5** The automatic split of assertions changes a test. Unlikely, medium. Mitigated: D-8.
- **RISK-6** The PLAN is stale when delivery starts, since it precedes two EPICs. Likely, medium.
  Mitigated: D-1; the lists, not the Context table, are the baseline.
- **RISK-7** Some findings stay (D-9), so "0 on the list" is missed by a few named files. Likely,
  low. Accepted if the owner agrees in the closing round.
- **RISK-8** `tools/config_resolver.py` is a module the EPIC did not name. Certain, low. For the
  owner in the closing round.
- **RISK-9** No impact analysis was run at planning (stale index). Possible, medium. Mitigated:
  task 1.1 re-indexes and runs it; a HIGH or CRITICAL result splits the task.

## Open Questions

None for the builder. The owner accepted D-6, D-8, D-9 and the risks as written in the closing
round (`inputs/closing-round.md`). D-10's read-back is the owner's act at the close.
