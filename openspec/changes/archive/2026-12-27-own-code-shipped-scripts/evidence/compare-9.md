# Comparison: stage 9

## The rows of D-4

`<base>` is `git merge-base origin/develop HEAD` = 42f20722, which is `origin/develop`; the head is
0bc1ff7c with this commit on top. The base values were taken on 2026-12-26 before the first edit,
on 42f20722 itself. No pull request was open when the stage started, so no script is held back
(D-7).

| Row | Base | Head | Holds |
|---|---|---|---|
| Tests | 7,142 collected: 7,053 passed, 59 skipped, 30 xfailed | 7,162 collected: 7,073 passed, 59 skipped, 30 xfailed | yes: see below |
| Existing tests | | prints nothing | yes |
| Shipped paths | | 5 lines, each `M` | yes |
| Imports | | see below | yes |
| Help text | 2 calls, each exit 0 | 2 calls, each exit 0, the same bytes | yes |
| Generated | | `make bundles`: `rendered 115 file(s)/copies from bundles.yaml.`; `git status --porcelain` names nothing | yes |
| List and silencers | 24 keys under `skills/` | 22 keys: two keys gone, three with fewer codes; the second command prints nothing | yes |
| What stays | | four rows, below | yes |

Tests: the 52 distinct skip lines of the base are the 52 of the head, so no test the base ran is
skipped and there is no new skip. The head has 20 tests more, all passing, all in the four new
files. The base run kept its temporary folder under `/home`, where one test,
`test_exit_2_with_one_stderr_line_when_git_cannot_be_read`, failed: outside a repository on a
second filesystem `git` prints a second line. It passes on the base with the temporary folder on
the root filesystem, where the head run kept its own, and is counted as passed. The four new test
files were also run in a copy of the base: 20 passed.

Imports, per file:

- `stage-feed.py`: none.
- `stop-gate.py`: `import contextlib` added, the standard library (`SIM105`).
- `branch_state.py`: `from typing import Callable, Optional` becomes `from collections.abc import
  Callable`, the standard library (`UP035`, `UP045`).
- `census.py`: `from typing import Callable` becomes `from collections.abc import Callable`; the
  imports from `branch_state` and `worktree_claim`, its own folder, lose an unused `noqa`
  (`RUF100`) and stay below the `sys.path` insert.
- `closeout.py`: the same change of `Callable`; the imports from `branch_state`, `census` and
  `worktree_claim`, its own folder, lose an unused `noqa`; the first also imports `Worktree`, for
  an annotation. The import from `worktree_claim` spans several lines and was read: its names are
  unchanged.

Help text: `python skills/meaningfy-git-workflow/scripts/census.py --help` and the same for
`closeout.py`, the two scripts of the stage that build an argument parser; neither defines a
subcommand. `branch_state.py` has no command line; `stage-feed.py` and `stop-gate.py` read
`sys.argv` themselves and are covered by their tests (INV-3). The base's outputs and exit codes
were written to files before the first edit; `diff -r` of the two folders prints nothing.

What stays:

| File | Code | Reason (D-5) |
|---|---|---|
| `meaningfy-git-workflow/scripts/closeout.py` | `PLR0913` | `plan` takes eleven arguments and the tests call it by keyword, in `tests/test_branch_closeout.py`, `tests/test_branch_closeout_adversarial.py` and `tests/test_closeout_present.py`: its signature is kept |
| `epic-delivery/scripts/stage-feed.py` | `BLE001` | `except Exception` in `main`: a narrower clause lets through what is caught today |
| `epic-delivery/scripts/stage-feed.py` | `TID251` | `os.environ.get` in `census_line`: a single-file script has no module to read the environment through |
| `epic-delivery/scripts/stop-gate.py` | `BLE001` | `except Exception` in `main`: a narrower clause lets through what is caught today |

The keys of `branch_state.py` and `census.py` are gone.

What changed, by code:

- `UP035`, `UP045` (the three branch scripts): `Callable` from `collections.abc`, `Optional[X]` as
  `X | None`. None of the three states a lowest Python, so 3.10 holds (A-4); no file under
  `skills/` or `tests/` takes `Optional` or `Callable` through these modules.
- `RUF100`: five unused `# noqa: E402` removed, two in `census.py` and three in `closeout.py`.
  Ruff reports no `I001` after it.
- `PLR2004`: named constants, values unchanged. `census.py`: `_WINDOWS = "nt"`. `closeout.py`:
  `_WINDOWS`, and `_WORKTREE`, `_LOCAL`, `_REMOTE` for the three kinds of action.
  `stage-feed.py`: `OPTIONAL_SECTION = "Held until"`, `MERGED = "MERGED"`, `ARGUMENTS = 2`,
  `REPO_FLAG = "--repo"`. `stop-gate.py`: `SCRIPT_NAME = "merge-ready.sh"`, `TOOL_USE = "tool_use"`,
  `BASH = "Bash"`, `WINDOWS = "nt"`, `ARGUMENTS = 2`, `REPO_FLAG = "--repo"`.
- `B023`: in `census.py` the loop variable is bound as a default argument of the closure, which
  runs inside the comprehension. In `closeout.py` the closure moved with the split into
  `_tree_refusals`, outside any loop, and still runs at once.
- `SIM105` (`stop-gate.py`): the `try` with `except FileExistsError: pass` around the marker
  folder's `mkdir` is `with contextlib.suppress(FileExistsError):`, call and comment unchanged.
- `C901`, `PLR0912` (`closeout.py`): private functions extracted in the same file, statements in
  their order, no early return added.

| Function | `C901` before, after | `PLR0912` before, after | Extracted |
|---|---|---|---|
| `plan` | 14, 7 | 13, 6 | `_Facts` (a private frozen dataclass built inside `plan`), `_is_own`, `_tree_refusals`, `_branch_refusals` |
| `main` | 12, 5 | under, 4 | `_show`, `_delete`, both called inside `main`'s `try` |

Files a scaffold copies: none; `quality/setup-manifest.json` names none of the five scripts, so
`CHANGELOG.md` gets no line.

## Coverage and mutation (D-3)

By the builders on the unedited scripts (42f20722), with `patch = subprocess` in coverage's
settings file (D-27). The line numbers are the base's.

The test files that use each script, by reading, not by name: `branch_state.py` is used by
`tests/test_branch_state.py` and imported by the four below; `census.py` by
`tests/test_branch_census.py` and `tests/test_branch_tools_adversarial.py`; `closeout.py` by
`tests/test_branch_closeout.py` and `tests/test_branch_closeout_adversarial.py`.
`tests/test_stage_feed.py` names "census" but runs a stub.

| Task | File | Lines missed | Of which in lines the task changes |
|---|---|---|---|
| 9.1 | `branch_state.py` | 72-73, 118-119, 180 | none |
| 9.1 | `census.py` | 215, 247, 253-254 | none |
| 9.1 | `closeout.py` | 307-308 | none |
| 9.2 | `stage-feed.py` | 87 of 87: started with `python -I` | the mutation run takes coverage's place |
| 9.2 | `stop-gate.py` | 161 of 161: started with `python -I` | the mutation run takes coverage's place |

Mutation, `fermut` 0.10.0, one run at a time, `.fermut/` removed after each. The command is D-3's
as D-11 amends it, with `--max-time 1500` (D-33), and takes the mutants of the lines that change by
`--mutant '<file name>:<line>@'` in place of the whole run (D-33 (3), D-40): the lines of Ruff's
eleven findings with the two codes lifted, `stage-feed.py` 53, 69, 112 and `stop-gate.py` 46, 50,
133, 168, 259.

| Run | Script, test file | Mutants selected | Killed | Survived | Skipped | Time |
|---|---|---|---|---|---|---|
| feed 1 | `stage-feed.py`, `tests/test_stage_feed.py` | lines 53, 69, 112 | 22 | 3 | 319: 318 not selected, 1 by the type check | 14 s |
| feed 2 | `stage-feed.py`, `tests/test_stage_feed_present.py` alone | two places of the survivors | 7 | 1 | 336 not selected | 4 s |
| gate 1 | `stop-gate.py`, `tests/test_stop_gate.py` | lines 46, 50, 133, 168, 259 | 34 | 6 | 482: 476 not selected, 6 by the type check | 44 s |
| gate 2 | `stop-gate.py`, `tests/test_stop_gate_present.py` alone | five places of the survivors | 13 | 0 | 509 | 4 s |
| gate 3, after the edit | `stop-gate.py`, both test files | the rewritten `mkdir` line | 7 | 0 | 522 | 23 s |

The one survivor of feed 2 is killed in feed 1 by the existing tests; the new file ran alone
there. Each of the nine survivors of the first runs is in a line that changes and is killed by a
new test:

| Mutant | Killed by |
|---|---|
| `stage-feed.py:53` condition reduced to `(text)` | `test_an_empty_required_section_keeps_its_heading` |
| `stage-feed.py:112` `==` for `!=`, twice | `test_a_wrong_command_line_prints_the_usage_and_nothing_else` (2 cases) |
| `stop-gate.py:46` `"merge-ready.sh"` as `""` | `test_a_call_with_an_escaped_script_name_does_not_arm_the_gate` |
| `stop-gate.py:50` `and` dropped | `test_a_call_by_another_tool_does_not_arm_the_gate` |
| `stop-gate.py:133` `"nt"` as `""` and as `"XXntXX"` | `test_the_owner_check_takes_the_windows_path_by_the_name_nt` |
| `stop-gate.py:168` `mode=0o700` dropped, and as `0o701` | `test_the_marker_folder_is_made_private_whatever_the_umask` |

### Tests added

All pass on the unedited scripts and were committed before the cleaning (33d2ed7d, 6b6a74a6).
The tester's two files, `tests/test_closeout_stage9_adversarial.py` and
`tests/test_hooks_stage9_adversarial.py`, came after the Tests row was taken (D-42); the full gates
run them.

| File | Tests | Pins | By |
|---|---|---|---|
| `tests/test_closeout_present.py` | 12 | `plan`: its fourteen refusals at once with text and order, the worktree each dead claim is asked with, the actions sorted inside each kind; `main`: nothing to do, a dry run, refused with and without `--dry-run`, a full run in order, stopped after one deletion, a `git` failure showing its first line (3 cases), exit 2 | reading |
| `tests/test_census_present.py` | 1 | the stale-claim check asks with each claim's own worktree, in path order (`B023`) | reading |
| `tests/test_stage_feed_present.py` | 3 | an empty `Open` keeps its bare heading; a wrong command line, in two forms, prints the usage on stderr and calls no `gh` | mutation |
| `tests/test_stop_gate_present.py` | 4 | an escaped script name and a call by another tool do not arm the gate; the marker folder is `0o700` under umask 0; the owner check by the name `nt` | mutation |

Oddities the builders pinned and did not fix: `closeout.py` prints `stopped after 1 deletions`;
`_tree_refusals` asks the real `agent_at_work` for a dead claim unless a test stubs it, so one
existing test depends on the machine's processes; `stop-gate.py` searches a transcript line as text
before it parses it, so a call whose script name is JSON-escaped does not arm the gate.
