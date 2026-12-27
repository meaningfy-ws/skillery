# Comparison of stage 1

The comparison of design.md (the comparison report), run on 2026-12-26 with Python 3.14.3, Ruff
0.17.5 and mypy 1.20.2. Base: b1120c93, the merge base with `origin/develop`, in a clone made for
the run and deleted after it. Head: a8b1003e plus the uncommitted files of tasks 1.5, 1.6 and 1.7
(this file excepted).

| Row | Base | Head | Equal |
|---|---|---|---|
| Lint on the repository | exit 0; text sha256 `612d47a8…43db8515`; JSON sha256 `fee19277…bf39450c6` | exit 0; the same two sums | yes |
| Generators | exit 0; `git status --porcelain` the same before and after | exit 0; `git status --porcelain` the same before and after (the task's own files) | yes |
| Tests | 6309 collected: 6247 passed, 39 skipped, 23 xfailed | 6314 collected: 6252 passed, 39 skipped, 23 xfailed | yes: 5 tests added, none lost |
| Existing tests changed | none | `tests/test_own_code_gate.py`, 60 lines added: the one edit of task 1.2 that the design excepts | yes |

The 5 added tests: one in `tests/test_own_code_gate.py` (task 1.2) and four in the new
`tests/test_tools_config_resolver.py` (task 1.5).

## The lists after area 1

Area 1 is `tools/pr_trace.py` and `tools/spine_ids.py`; task 1.5 added `tools/config_resolver.py`.

- The Ruff list: the key of `tools/pr_trace.py` (`PLR2004`, `TID251`) is deleted in task 1.6;
  `tools/spine_ids.py` had none. No file of the area is left on it.
- The type list: no file of the area had a section, so task 1.7 deleted and restored none.
- Entries kept (D-9): none.
- Codes added to the section of a listed caller: none; `mypy` on the whole of `tools/` reports
  nothing after the edits, and no clean caller failed.
- Added since the base: no key in the Ruff settings (the diff against b1120c93 is the one deleted
  key); no section in the type settings (the diff against f6222825, the commit of task 1.2, is
  empty).
- The template's lasting line for `**/config_resolver.py` stays; it is no entry (A-1, A-3).

## Left unchanged

- `tools/spine_ids.py`: no finding of Ruff or mypy, so no edit.
- `tools/pr_trace.py`, line `sys.exit(main())` under `__main__`: the one line of the area no test
  runs in this process; the task does not change it, so no test of present behaviour was added and
  `tests/test_single_tools_present.py` was not created (the rule for a line with no test).
- With `GITHUB_EVENT_PATH` not set, `python -m tools.pr_trace` exits 1 with
  `KeyError: 'GITHUB_EVENT_PATH'`, as before; the traceback holds one frame more, the reader's.
- Row C-26 of `components.csv`; the new draft row is C-27, with no reader named.

## Imports added to `tools/` (INV-6)

`from tools.config_resolver import require` in `tools/pr_trace.py`, and `import os` in the new
`tools/config_resolver.py`: `tools` and the standard library only.
