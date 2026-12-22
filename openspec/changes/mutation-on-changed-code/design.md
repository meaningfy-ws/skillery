> Derives from: EPIC `mutation-on-changed-code`; spike `<S>` = `evidence/spike-mutation-tool.md`.

## Records touched

Skill `assurance-profile` (`tiers.tsv` row `mutation`: read).
Changes, archived: `integrity-guard` D-2, `contracts-in-code` D-2, `rules-to-checks`.
Also archived: `conformance-and-drift` DEC-8 (manifest), `port-contract-tests`.

## Context

No gate asks for the run: `check-profile` never fails on a `tester` row.

## Goals / Non-Goals

**Goals:** DEC-1 to DEC-12. **Non-Goals:** uncommitted source edits (they stop the run, D-2).

## Decisions

### D-1 fermut via `uv run --with`, pinned in `Makefile.tmpl` (DEC-2, DEC-10)
`FERMUT_VERSION = 0.9.3`, unless task 1.1 records a newer one. This repository's tests run fermut,
so `requirements-quality.txt` (local) and the `pip install` line of `.github/workflows/validate.yml`
(CI, Python 3.11) hold the same pin.

### D-2 The runner `tests/mutate_changed.py` (DEC-11)
Template `skills/project-setup/assets/templates/tests/mutate_changed.py`, rendered by `scaffold.sh`
beside `tests/changed.py`, in every code skeleton; `python -m tests.mutate_changed <base> <head>`.
`PACKAGE` and `_git` come from `tests.changed`. Any failure below: empty stdout, one stderr line
`mutation not run: <reason>`, exit 2.

1. fermut mutates a copy of the working tree, so a file under `<package>/`, tracked or not, that differs from
   `<head>` is a failure naming it. Tests may differ: the tester re-runs with its new ones.
2. `mb = git merge-base <head> <base>`; the `.py` files of `git diff --name-only --no-renames
   --diff-filter=d <mb> <head> -- <package>/`. Layer = the second path part. A file directly under
   `<package>/`, or in a layer without `tests/unit/<layer>/`, is *untested*.
3. Per layer, by name: `fermut run --no-cache --no-history --no-coverage --no-fail --python
   <sys.executable> <package>/<layer> --tests tests/unit/<layer> --diff-only <mb>
   --pytest-arg=--hypothesis-profile=gate --json <tmp>`. The default profile is random: a survivor
   could come and go. With `--no-fail` survivors exit 0, so any other exit (a red baseline is 3), no
   `fermut` or no readable report is a failure, with `<layer>:` and fermut's `Error:` line.
4. After all layers, stdout: per outcome with `status` `survived`, `<relative file>:<line>: survivor:
   <original> -> <replacement>`, white space runs as one space (`original` can span lines), sorted.
5. Stderr, on every completed run: `mutation: <n> changed files, <k> killed, <s> survived, <u> undecided; untested:
   <paths|none>`; undecided = timed out or errored. Exit 0.

### D-3 Two targets outside every gate (DEC-6, DEC-8)
- `mutate-changed`: `uv run --with fermut==$(FERMUT_VERSION) python -m tests.mutate_changed $(BASE)
  $(HEAD)`; `HEAD ?= HEAD`.
- `beartype-tests` (pin 0.23.1): `<S>#invocations` with `$(PACKAGE_NAME)`, `-m "$(UNIT_OR_FEATURE)"`.
  Its brief line: optional in Critical, the command, a violation becomes a test, a tool error is one
  report line, it never blocks.

`dot-gitignore`: `.fermut/`.

### D-4 The tester's brief (DEC-1, DEC-3, DEC-4, DEC-5)
- When: `tier = "critical"`, the `mutation` row not `off`, and the run is the one after the riskiest
  task, or at MEDIUM a `D-n` asks for it. No profile = Standard. `BASE`, `HEAD` = the ends of the
  brief's commit range.
- The report has the stderr line as printed, or `mutation: no, <reason>` when a condition fails or
  `make` does. Not clean, so the tester says why: undecided or untested above none, or 0 killed and
  0 survived.
- Row: `<file:line> <mutant>: killed <test>` | `equivalent: <reason>` | `open`; one per survivor.
- Rows past the report's line cap go to `.gates/<stage>-mutation.txt` (git-ignored) in the lead's
  worktree; the report gives the path, three counts and open rows. The lead reads the file and
  returns a report with a missing row, ending or reason.

At most 4 brief lines of 200 characters, 1.7's included, with `measuring.md` cited.

### D-5 Ledger, reading, reason (DEC-3, DEC-9)
`stage-loop.md`: a row after *Adversarial tester* (DEC-4 moment; tester; the lead reads all rows,
decides open ones), citing `assurance-profile`, `measuring.md`. `measuring.md` *Mutation (W-8)*:
≤ 700 bytes on the outputs, the endings, `ty`-skipped mutants. `ADQ` reason: as DEC-9.

### D-6 `SUPPRESSIONS` gains `"# fermut: ignore"` (DEC-2)
Not `# pragma: no mutate` (`<S>#marker`). The script's hash is in `quality/setup-manifest.json`:
`make bundles` in the same task.

## Algorithm / approach

Fixture: the base and head files of `inputs/fixture.md`, in `tmp_path`. Expected: 13 survivors on
lines 6 and 7, 5 killed on 12 (`<S>#run-with-a-kill`).
`tests/test_mutate_changed.py`, tests first, `PATH` led by `sys.executable`'s folder:

| Id | Checks |
|---|---|
| M-1 | SM-1: exactly the 13 survivors, no line 12; stderr `5 killed, 13 survived, 0 undecided` |
| M-2 | INV-2: each line in `git diff -U0 <mb> <head>`'s added lines; two layers; a condition over three lines gives one output line per survivor |
| M-3 | nothing changed: stdout empty, `0 changed files`, exit 0 |
| M-4 | red `domain`, even after `adapters` survivors: a failure |
| M-5 | INV-5: two layers; status, hashes equal after a run, and after SIGINT and SIGKILL sent once the first mutant runs (a fixture test logs each run outside the tree: second line) |
| M-6 | SM-1, SM-2: after `uv sync`, the real `make mutate-changed BASE=develop`: M-1's output, `uv.lock` unchanged, under 120 s; skipped without `uv` (CI) |
| M-7 | root-level file, layer without tests: named as untested, exit 0 |
| M-8 | no `fermut`; stubs: exit 101, exit 0 without a report: failures; all timed out: `18 undecided` |
| M-9 | `make -n mutate-changed` passes both refs; the fermut pin is equal in its three homes |
| M-10 | `make beartype-tests` (needs `uv`): a wrong return type fails, the skeleton passes; its brief line |
| M-11 | a stub `fermut` receives `--pytest-arg=--hypothesis-profile=gate` |
| M-12 | source edited, added or committed after `<head>`: a failure naming the file |
| M-13 | a comment-only change: `1 changed files, 0 killed, 0 survived`, exit 0 |
| S-3 | SM-3: per tier, CI on, after `--force`: neither target in `CHECKS`, `ADVISORY`, `check-all`, `ci-*`, `.github/`; the check fails on a scaffold whose `ASSURANCE_TIERS` has `mutation` as a `make` row |

`tests/test_mutation_text.py`: T-1 brief (each D-4 rule, the moment and `D-n` included); T-2 ledger;
T-3 `ADQ`; T-4 `measuring.md`. No test moved.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| `--hypothesis-profile` in `Makefile.tmpl` | the runner passes it | `test_only_the_test_recipe_passes_a_profile` |

## Invariants

| Id | Invariant | Kind | Home | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|---|---|
| INV-1 | No gate runs the two targets | state | `Makefile` | holds: Critical `CHECKS`; breaks: `ADVISORY = mutate-changed` | create: a tier scaffolded; update: a row made `make`; replace: `--force`; delete: none; bulk or import: none; internal: none | S-3 (all three) |
| INV-2 | Each survivor is on a changed line | state | runner | holds: line 6; breaks: line 2 | create: printed; update: none; replace: pin raised; delete: none; bulk or import: two layers; internal: none | M-2 (all three) |
| INV-3 | One row per survivor, one ending each | state | brief | holds: `equivalent: rule 9`; breaks: `equivalent:` | create: written; update: after a kill; replace: returned; delete: dropped; bulk or import: rows in a file; internal: none | T-1 (all five) |
| INV-4 | Mutation runs only as D-4 says | state | brief | holds: `mutation: no, tier standard`; breaks: rows at MEDIUM, no `D-n` | create: `--assurance`; update: override; replace: re-scaffold; delete: no profile; bulk or import: none; internal: none | T-1 (all four) |
| INV-5 | A run leaves the tree as found | state | fermut | holds: status same; breaks: mutant left | create: `.fermut/`; update: mutant applied; replace: none; delete: none; bulk or import: two layers; internal: interrupt | M-5 (all four) |

## Error matrix

| Failure | Detected | Response | Fallback |
|---|---|---|---|
| Runner failures | exit 2 | D-2 | D-4 `mutation: no` |
| All timed out, no mutant, untested file | stderr line | D-4: not clean | the lead decides |
| Interrupt | signal | tree unchanged | re-run |
| beartype, `uv` | exit code | one report line | never blocks |

## Risks / Trade-offs

| Id | Risk | Likely, bad | Response |
|---|---|---|---|
| RISK-2 | A long run | M, M | changed lines only; fermut's timeout |
| RISK-3 | Equivalent mutants flood the report | M, L | reasons; the rows file (D-4) |
| RISK-4 | A mutant left in the source | L, H | fermut's mirror; M-5 |
| RISK-6 | Few Critical projects | H, L | the deferral waits for one |
| RISK-8 | fermut changes, alpha | H, M | the pin; task 1.1 |
| RISK-9 | Needs PyPI | M, L | accept |
| RISK-10 | No paid scenario leaves INV-3, INV-4 to text tests | M, L | accept |

## Open Questions

At resume, the owner keeps or cuts beartype (1.7, M-10, DEC-8, its spec requirement) and the paid
scenario (2.6, 2.7); nothing else depends on them.

## Demo

A Critical project with the fixture's change: `make mutate-changed BASE=develop` prints lines 6
and 7 only; `git status` clean.
