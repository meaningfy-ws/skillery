> Derives from: EPIC `mutation-on-changed-code`; spike `<S>` = `evidence/spike-mutation-tool.md`.

## Records touched

`assurance-profile` D-3, D-10, `tiers.tsv` rows `mutation`, `symbolic`; `contracts-in-code`
DEC-6, DEC-8; `integrity-guard` D-2. All archived first.

## Context

`check-all` runs `CHECKS`, `ADVISORY`.

## Goals / Non-Goals

**Goals:** DEC-1 to DEC-12. **Non-Goals:** uncommitted edits.

## Decisions

### D-1 fermut via `uv run --with`, pinned in `Makefile.tmpl` (DEC-10)
`FERMUT_VERSION = 0.9.3`; `requirements-dev.txt` pins it for skillery. Because: DEC-10's reason
(no alpha tool in every lock file) fits fermut, "3 - Alpha". So: `pyproject.toml.tmpl` unchanged,
unless the owner's closing answer keeps the test group (task 1.5).

### D-2 The runner `tests/mutate_changed.py` (DEC-11)
Template `skills/project-setup/assets/templates/tests/mutate_changed.py`, rendered by `scaffold.sh`; `python -m tests.mutate_changed <base>`:

1. `mb = git merge-base HEAD <base>`; files of `git diff --name-only --no-renames --diff-filter=d
   <mb> -- <package>/`, `.py` only. Git fails: stderr `git failed: <reason>`, exit 2.
2. Layer = the second path part. A file directly under `<package>/`, or a layer without
   `tests/unit/<layer>/`: one stderr line, skipped. No layer left: no output, exit 0.
3. Per layer, by name: `fermut run --no-cache --no-history --no-coverage --python
   <sys.executable> <package>/<layer> --tests tests/unit/<layer> --diff-only <mb> --json <tmp>`.
4. Exit 3: print only `<layer>: baseline red: tests/unit/<layer>/`, exit 1. Not found, or an exit
   other than 0, 1, 3: print only `<layer>: fermut failed: <code|not found>`, exit 2.
5. After all layers: per `survived` outcome, `<relative file>:<line>: survivor: <original> ->
   <replacement>`, sorted; exit 0.

### D-3 Three targets outside every gate (DEC-6 to DEC-8)
`mutate-changed`: D-2 under `uv run --with fermut==$(FERMUT_VERSION)`. `crosshair-changed`,
`beartype-tests`: `<S>#invocations` on changed domain files (none: silent) and on `-m "$(UNIT_OR_FEATURE)"`; pins 0.0.118, 0.23.1.
`dot-gitignore`: `.fermut/`.

### D-4 The tester's condition and rows (DEC-1, DEC-4, DEC-5, DEC-7, DEC-8)
Mutation runs when `tier = "critical"` and the `mutation` row is not `off`; CrossHair likewise
with `symbolic`; beartype on `tier = "critical"`. No profile = Standard; else or on runner exit 1, 2:
`mutation: no, <reason>`. Row: `<file:line> <mutant>: killed <test>`
| `equivalent: <reason>` | `open`; one per printed survivor, else the lead returns the report.
`BASE` = the riskiest task's parent commit. At most 4 brief lines.

### D-5 Ledger, reading, reason (DEC-3, DEC-9)
`stage-loop.md`: a row after *Adversarial tester* (DEC-4 moment, tester, open rows to the lead),
citing `assurance-profile`, `measuring.md`. `measuring.md` *Mutation (W-8)*: ≤ 700 bytes on the
outputs, the endings, `ty`-skipped mutants. `ADQ` reason adds "the tester runs it on changed code
in the Critical tier (`epic-delivery`)"; still `accepted`.

### D-6 `SUPPRESSIONS` gains `"# fermut: ignore"` (DEC-2)
Not `# pragma: no mutate` (`<S>#marker`).

### D-7 SM-4's baseline: the merge base, not 4.4.0
Other EPICs edit the briefs first.

## Algorithm / approach

Spike fixture: 13 lines like `sample/domain/pricing.py:6: survivor: > -> >=`, none for line 2.
Safe to re-run. `tests/test_mutate_changed.py` (tests first) builds it in `tmp_path` with
`dot-gitignore`, `PATH` led by `sys.executable`'s folder:

| Id | Checks |
|---|---|
| M-1 | SM-1: a line-6 survivor |
| M-2 | INV-2: each line in `git diff -U0 <mb>`'s added lines; two layers |
| M-3 | nothing changed: silent, exit 0 |
| M-4 | red `domain`: one line, exit 1, even after `adapters` survivors |
| M-5 | INV-5: two layers; status, hashes equal after a run, SIGINT, SIGKILL at 0.3 s |
| M-6 | SM-2: under 120 s |
| M-7 | root-level file; layer without tests: silent, exit 0 |
| M-8 | no `fermut`; stub exit 101: one line, exit 2 |
| M-9 | `make -n`: three recipes, pins |
| S-3 | SM-3: per tier, CI on, after `--force`: no target in `CHECKS`, `ADVISORY`, `check-all`, `ci-*`, `.github/` |

`tests/test_mutation_text.py`: T-1 brief (D-4); T-2 ledger; T-3 `ADQ`; T-4 `measuring.md`.
No test moved.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| A line filter | `--diff-only <mb>` | `<S>#result` |
| Import from `tests/changed.py` | own `subprocess` | `strict-typing` edits it |

## Invariants

| Id | Invariant | Kind | Home | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|---|---|
| INV-1 | No gate target runs the three targets | state | `Makefile` | holds: Critical `CHECKS`; breaks: `ADVISORY = mutate-changed` | create: a tier scaffolded; update: a row made `make`; replace: `--force`; delete: none; bulk or import: none; internal: none | S-3 (create, replace); `test_registry_rows_are_well_formed` (update) |
| INV-2 | Each survivor is on a changed line | state | runner | holds: line 6; breaks: line 2 | create: printed; update: none; replace: pin raised; delete: none; bulk or import: two layers; internal: none | M-2 (all three) |
| INV-3 | One row per survivor, one ending each | state | brief | holds: `equivalent: rule 9`; breaks: `equivalent:` | create: written; update: after a kill; replace: returned; delete: dropped; bulk or import: none; internal: none | T-1 (all four); `score` if kept |
| INV-4 | Steps run only in Critical, row not `off` | state | brief | holds: `mutation: no, tier standard`; breaks: rows in Standard | create: `--assurance`; update: override; replace: re-scaffold; delete: no profile; bulk or import: none; internal: none | T-1 (all four) |
| INV-5 | A run leaves the tree as found | state | fermut | holds: status same; breaks: mutant left | create: `.fermut/`; update: mutant applied; replace: none; delete: none; bulk or import: two layers; internal: interrupt | M-5 (all four) |

## Error matrix

| Failure | Detected | Response | Fallback |
|---|---|---|---|
| Runner cases | exit 1, 2 | D-2 | D-4 line |
| Interrupt | signal | tree unchanged | re-run |
| CrossHair, beartype, `uv` | exit code | one report line | never blocks |
| Counterexample | output | a test | false: RISK-5 |

## Risks / Trade-offs

Likely, bad; response. RISK-1 (no tool fits) closed by the spike. RISK-2 long run: M, M; scope,
timeout. RISK-3 equivalent floods: M, L; reasons. RISK-4 mutant left: L, H; mirror, M-5. RISK-5
CrossHair false counterexamples: M, L; accept. RISK-6 few Critical projects: H, L; accept.
**RISK-7** shared files: `assurance-profile`, `integrity-guard`, `contracts-in-code` land first,
`strict-typing`, `test-setup-lanes` in any order; this EPIC rebases. `project-setup` prose: 24,533
of 24,576 summed, +0 here. RISK-8 fermut changes: M, M; pin. RISK-9 needs PyPI: M, L; accept.
RISK-10 no scenario leaves INV-3, INV-4 to text tests: M, L.

## Open Questions

None; D-1 and the scenario wait on the closing round.

## Demo

A Critical project with the spike's change: `make mutate-changed BASE=develop` prints lines 6
and 7 only; `make -n check-all ci-full` names no target; `git status` clean.
