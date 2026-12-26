# Comparison of stage 3

The comparison of design.md (the comparison report), run on 2026-12-26 with Python 3.14.3, Ruff
0.17.5 and mypy 1.20.2. Base: 4e451b09, the stage's base, in a temporary clone made for the run
and removed after it. Head: cc9deea7 plus the uncommitted files of task 3.9 (this file excepted):
the changelog line, the tick of 3.9, the roadmap page regenerated from the ticks, and the newline
restored at the end of the type settings.

| Row | Base | Head | Equal |
|---|---|---|---|
| Lint on the repository | exit 0; text sha256 `7722af66…8a664291`; JSON sha256 `f646f828…8965d698` | exit 0; the same two sums | yes |
| Generators | exit 0; `git status --porcelain` the same before and after | exit 0; `git status --porcelain` the same before and after (the task's own files) | yes |
| Tests | 6325 collected: 6263 passed, 39 skipped, 23 xfailed | 6336 collected: 6274 passed, 39 skipped, 23 xfailed | yes: 11 tests added, none lost |
| Existing tests changed | none | none | yes |

The 11 added tests are in the three new files of task 3.1: `tests/test_scenarios_present.py` (6:
five functions, one of them with two cases), `tests/test_triggers_present.py` (3) and
`tests/test_uploads_present.py` (2). The roadmap page was regenerated with `make roadmap` before
the head run, so the Generators row changes nothing further.

## The lists after area 3

Area 3 is `tools/scenarios/` (14 files), `tools/scenario_run.py`, `tools/trigger_run.py`,
`tools/trigger_upload.py`, `tools/langfuse_route.py` and `tools/outcome_upload.py`.
`tools/trigger_cases.py` had no entry and is untouched.

- The type list: every section of area 3 is deleted (17 sections). No file of area 1, 2 or 3 is
  left on it, so task 3.9 deleted and restored none.
- The Ruff list: 12 keys of area 3 are deleted. Five keys stay, each for one or two codes that
  have no fix that keeps behaviour and the existing tests (D-9):

  | File | Code | Reason |
  |---|---|---|
  | `tools/scenarios/home.py` | `PLR0913` | `scratch_home` takes six arguments; `run.py` and the existing tests pass them, and no existing test may change (D-3) |
  | `tools/scenarios/home.py` | `BLE001` | the keep step catches every exception to fail closed and print the class name; a narrower catch lets a login stay in a kept folder |
  | `tools/scenarios/approvals.py` | `PLR0913` | `decide` takes ten keyword arguments; the existing tests call it with them |
  | `tools/scenarios/compare.py` | `PLR0913` | `compare` takes eight arguments; `commands.py` and the existing tests call it with them. Task 3.3 names `Policy` for the grouping, and D-5 forbids a change of a call outside the module: the second rule won |
  | `tools/scenarios/run.py` | `BLE001` | after a paid session, whatever fails in the measure or the keep step, the final line is written; a narrower catch loses the record of a paid run |
  | `tools/outcome_upload.py` | `PLR0913` | `runs_command` takes six positional arguments; the existing tests call it with them |

  The one function with too many arguments that no other module calls, `run._scenario_run`, takes
  a private dataclass (`_Batch`) now.
- Codes added to the section of a listed caller (D-5): none at the head. During the stage,
  `tools.scenarios.commands` carried `arg-type` from task 3.2 (it passed the typed limits to
  `compare`, typed in 3.3) to task 3.5 (which typed `baseline.load`), and `tools.scenarios.upload`
  kept `no-untyped-call` from task 3.6 to task 3.7 (which typed `langfuse_route`); both sections
  are deleted.
- A clean caller that failed and was fixed in its task (D-5): `tools/scenarios/compare.py` in
  task 3.5 (the record type names `decisions` and `start_tokens`, which `baseline.accept` reads);
  `tools/scenarios/record.py` in task 3.6 (the evidence line type is public and names the fields
  the upload reads); `tools/scenarios/session.py` needed no edit once `trigger_run.parse` returned
  a record type (task 3.7).
- `tools/scenarios/refusal.py` is named by no task and had a key for `N818`; it was cleaned in
  task 3.8, the stage's last cleaning task.
- Added since the base: no key in the Ruff settings (the diff against 4e451b09 is 12 deleted keys
  and five shortened ones); no section and no code in the type settings (the diff is 51 deleted
  lines).
- The two codes of stage 2 for callers in `tools/repo_lint` stay as they were (stage 4).

## Imports added in `tools/`

For INV-6. Each is inside `tools/`; none crosses into another package.

- `tools.config_resolver` is imported by `tools/scenarios/run.py` (`environment`),
  `tools/langfuse_route.py` (`require`), `tools/trigger_run.py` (`require`, `optional`) and
  `tools/outcome_upload.py` (`environment`, after the path insert). No file of area 3 reads
  `os.environ`.
- `tools/scenarios/compare.py` imports `Limits` from `tools.scenarios.layout`;
  `tools/scenarios/record.py` imports `Record` from `tools.scenarios.compare`. Neither makes a
  cycle: `layout` imports no scenario module, and `compare` does not import `record`.

## Left unchanged

Lines no test runs and the stage did not change in behaviour:

- `tools/trigger_run.py`, the body of `run_one`: it starts a paid model session. Only its return
  annotation changed.
- `tools/scenarios/run.py`, the `except` branches of `cli_version` and `run_digest`; and the other
  missed lines of area 3 that carry no finding (`approvals.py` 67, `commands.py` 33 to 34,
  `compare.py` 57 to 58, `home.py` 71, 185 to 186, 209 to 210, 218, `layout.py` 50, 60, 65, 77,
  `session.py` 105 to 106, `upload.py` 159 to 160; line numbers of the base).

## Behaviour notes

- Record types (`TypedDict`) are used for the limits, the scenario file, the evidence lines, the
  baseline, the digest rows and the trigger results, where the row of D-5 says
  `dict[str, object]`, as in stage 2 (D-14): with `dict[str, object]` the callers would need a
  check at run time. A record type states what the code reads; the parsed file is not validated
  further than before.
- `layout._read` and the check inside `baseline.load` became `_check_mapping` and
  `_check_baseline`, which take the parsed value as `object`; the messages are the same.
- Exception classes renamed with the old name kept as an alias, in the module where each is:
  `home.LoginMissingError`, `home.LoginExpiredError`, `refusal.RefusedError`,
  `outcome_upload.RefusedError`. No class moved; `langfuse_route.PostRefused` still extends
  `SystemExit`. The printed class names of `home.py` and `run.py` come from exceptions of other
  classes; no test and no output names the renamed classes.
- `langfuse_route` chains its two raises (`from e`): the exit text and code are the same, the
  cause is set.
- `trigger_upload.main` closes each result file after reading it; before, the files stayed open
  until the process ended.
- `trigger_run.scratch_env` still raises `KeyError('PATH')` without `PATH` and gives `""`
  without `USER` (tests of task 3.1).
- `tools/trigger_run.py` imports `tools.config_resolver` with no path insert: it is started as
  `python -m tools.trigger_run` (`tests/evals/README.md`). Started by path it did not need the
  repository on the path before and does now.
