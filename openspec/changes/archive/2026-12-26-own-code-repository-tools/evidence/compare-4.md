# Comparison of stage 4

The comparison of design.md (the comparison report), run on 2026-12-26 with Python 3.14.3, Ruff
0.17.5 and mypy 1.20.2. Base: e6116b21, the stage's base, in a temporary clone made for the run
and removed after it. Head: 450de95d plus the uncommitted files of task 4.8 (this file excepted):
the changelog line, the tick of 4.8 and the roadmap page regenerated from the ticks.

| Row | Base | Head | Equal |
|---|---|---|---|
| Lint on the repository | exit 0; text sha256 `89bbb45c…1abae6fb`; JSON sha256 `2b599c7c…80fc9c8e` | exit 0; the same two sums | yes |
| Generators | exit 0; `git status --porcelain` the same before and after (nothing) | exit 0; `git status --porcelain` the same before and after (nothing) | yes |
| Tests | the suite was not run at the base; the lint tests alone: 1263 passed | 6348 passed, 39 skipped, 23 xfailed (the lead's `make validate`, PASS on 06f2f60, `.gates/stage-4.log`); the lint tests alone: 1331 passed | yes: 68 tests added, none lost among the lint tests |
| Existing tests changed | none | none | yes |

The base value of the Generators row comes from the fix pass: `make bundles skill-inventory
artefact-overview roadmap` in a temporary worktree of e6116b21, with the environment of the head,
removed after the run.

The 68 added tests are in the one new file of task 4.1, `tests/test_repo_lint_present.py`: whole
lists of messages, on small trees where each check fires, written and passing on the base before
any product change. It reuses the tree builders of `tests/test_repo_lint_negative.py` by import.
The fix pass after the stage check added one more there, for `role_agent_or_reason`
(`checks/roles.py`), which no test made fire: 69 pass on the base (the file copied into a
temporary worktree of e6116b21) and at the head. The counts of the table are from before it.
The lint tests are the test files that name `repo_lint`, plus `tests/test_workflow_schema.py`.

## The lists after area 4

Area 4 is `tools/repo_lint/`: `lint.py`, `contract.py` and the modules of `checks/`. At the base,
with the entries of the area removed, Ruff reported 128 findings and mypy 71 errors in 7 files.

- The type list: every section of area 4 is deleted (7 sections, 21 lines): `lint`, `contract`,
  and `checks.agents`, `checks.contract_checks`, `checks.plan_shape`, `checks.skill_types`,
  `checks.workflow_contract`. No file of area 1, 2, 3 or 4 is left on it, so task 4.8 deleted and
  restored none. The two codes of stage 2 for callers in `tools/repo_lint` went with those
  sections.
- The Ruff list: 6 keys of area 4 are deleted. One key stays, for one code (D-9):

  | File | Code | Reason |
  |---|---|---|
  | `tools/repo_lint/contract.py` | `DTZ011` | `_run_date` reads the local day with `date.today()`, the expression task 4.5 prescribes; the day a due date is compared with is the day of the person who runs the lint, and the tests replace `contract.date` |

- Functions of `lint.py` that kept a listed finding: none. `lint.py` has no key and no section.
- The keys of area 3 stay as `compare-3.md` names them (`tools/scenarios/home.py`,
  `approvals.py`, `compare.py`, `run.py`, `tools/outcome_upload.py`).
- Codes added to the section of a listed caller (D-5): none, at the head or during the stage.
- A clean caller that failed and was fixed in its task (D-5): `tools/repo_lint/checks/roles.py`
  in task 4.4 (a test of the row's type that the typed inventory makes always true is dropped;
  the rows are objects there, because a schema error returns before); `tools/repo_lint/lint.py`
  in task 4.6 (`_appetite_of` takes the budgets as integers, as `plan_shape._budgets` gives them).
- Added since the base: no key in the Ruff settings (the diff against e6116b21 is 6 deleted keys
  and one shortened); no section and no code in the type settings (the diff is 21 deleted lines).

## Imports added in `tools/`

For INV-6. Each is inside `tools/`; none crosses into another package.

- `tools.config_resolver` is imported by `tools/repo_lint/contract.py` (`optional`). No file of
  area 4 reads `os.environ`. `contract.py` still imports no lint code
  (`tests/test_lint_contract.py`).
- `tools/repo_lint/checks/contract_checks.py` imports `ADVISORY` from
  `tools.repo_lint.contract`, beside the names it imported before.

## Left unchanged

- The lines of `tools/repo_lint` that no test runs were not measured again at the head. At the
  base the lint tests covered 96% of the package; task 4.1 added tests for the checks whose
  messages no test asserted whole, not for every missed line.
- `tools/repo_lint/checks/listing.py`, `roles.py` (but the one line above) and the other files of
  the package had no entry and are untouched.

## Behaviour notes

- Task 4.2 split the checks that were too complex into private functions of the same module; the
  statements keep their order and no message is skipped. `_pointer_errors` hands its own
  references to a small frozen dataclass (`_OwnReferences`) so that its two helpers are module
  functions. Task 4.7 did the same for `workflow_schema` with `_usable_schema`, which returns the
  schema or the one finding.
- `normalize_spec_links`: the rewriter no longer closes over the loop variable; it takes the spec
  as an argument (`functools.partial`). The files written and the fix lines are the same.
- `_adoc_entries` counts the cells with `enumerate`; the entries are the same.
- Record types (`TypedDict`) are used for a hook of `hooks.yaml` and for the role inventory once
  its schema holds, where the row of D-5 says `dict[str, object]`, as in stages 2 and 3 (D-14).
  The functions that check the schema of the inventory take `dict[str, object]`.
- Three places changed what happens on input that raised `TypeError` before, and nothing else:
  `wip_isolation` and `activity_tools_table` iterate a `skills:` or `tools:` value read from
  loose frontmatter only when it is iterable (a number gives no entries now); the `bundles` key
  of the role inventory is compared with the bundle list only when it is iterable;
  `mod_bindings_match` sorts the mod hook ids by their text, so a hook without an id beside
  others is reported as `'None'`, and ids that are all numbers, which sorted by value before,
  now sort as strings (`10` before `9`): for that input the same messages come in another
  order. Every other input that gave a list of messages before gives the same list. No tree of
  the repository has such inputs; D-19 accepts these changes and the dropped test of the row's
  type in `checks/roles.py` as recorded behaviour changes.
- `contract.Row.level` and `contract.Entry.level` are `str | None`: a registry row without a
  level loads, as before, and `check_declares_level` reports it. The JSON bytes are the same.
- `contract._run_date` reads `REPO_LINT_DATE` through `tools.config_resolver.optional`; an empty
  value still gives the local day.
- `workflow_refs_resolve` reads the reach of a file once for the exempt line instead of twice
  from the cache; `_check_loads` narrows the register it reads to a mapping, which
  `_read_externals` always returns.
