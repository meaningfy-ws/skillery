> Derives from: EPIC `test-setup-lanes` (`proposal.md`, DEC-1 to DEC-10)

## Context

Facts and the probe: `inputs/qa.md` F-1 to F-8.

## Goals / Non-Goals

**Goals:** G5 and G7 as `proposal.md` states them. **Non-Goals:** its No-gos.

## Decisions

### D-1 The profiles
In `assets/templates/tests/conftest.py`, after `import pytest`, and ``characterisation`` added to
the docstring's marker list:

```python
from hypothesis import settings

settings.register_profile("dev", max_examples=25, deadline=None)
settings.register_profile("gate", max_examples=100, derandomize=True, deadline=None)
settings.register_profile("tester", max_examples=1000, deadline=None)
settings.load_profile("dev")
```

Above the calls, a comment of at most four lines: `dev` is the default for a bare run and every
lane but `make test`; `make test` passes `gate` (same examples every run); the tester passes
`tester`; chosen by flag because Ruff `TID251` bans `os.environ` here.

### D-2 The gate flag
The `test` recipe gains `--hypothesis-profile=gate` after `$(COV_FLAGS)`; no other recipe in
`Makefile.tmpl` or `test-control.mk` carries `--hypothesis-profile`.

### D-3 The marker and the lane
`_MARKER_BY_DIR` gains `"/characterisation/": "characterisation"`; `pytest.ini` registers
`characterisation: golden-file pins of a modernisation`. `Makefile.tmpl` gains
`test-characterisation`, after `test-integration`, in its form (help line, two echo lines, `.PHONY`)
with the recipe `$(PYTEST) $(TEST_PATH) $(PARALLEL) -m "characterisation$(NOT_QUARANTINE)"`.

### D-4 The pinning step and its offsets
`modernizing-existing-projects.md`, *2. Plan*: this new step 1, today's steps renumbered 2 to 10,
and "A repo without tests gets the smoke harness before step 6." deleted:

```text
1. Pin behaviour: golden files of each public entrypoint's output in `tests/characterisation/`;
   at the close each becomes a scenario test or is deleted.
```

`testing-setup.md`, the whole *Lanes* bullet becomes (drops the stale CI clauses, F-6):

```text
- **Lanes**: `make test-<marker>` filters with `-m`; `make test` runs all with coverage;
  `test-fast` skips slow tests; `test-changed` is the task gate (`test-strategy`);
  `--test-queue` adds the shared queue (`test-control.mk`).
```

`project-setup` bytes (DEC-7): adds 389 (step 156, renumbering 1, bullet 232), deletes 405 (old
bullet 346, smoke sentence 59): net -16. A public entrypoint is a CLI command, an HTTP route or a
library's public function.

### D-5 Rule 10 and the tester's brief
Rule 10: "CI runs them\n    derandomised." becomes "`make test`\n    derandomises.":
`cosmic-python` net -1. CHK-5 is not edited (RISK-6).
Tester brief, **Method**: after "else write one (checklist rules 10 and 22)" insert ", run with
`--hypothesis-profile=tester`".

### D-6 The probes
Each scaffolds into `tmp_path` and runs skillery's pytest on the repository's `pytest.ini` and
conftest, as `_run_lane_check` does, with `pytest.importorskip("hypothesis")`, `needs_bash`, and
`needs_make` where `make` runs. P-1 to P-3 run one property over `st.integers()` that appends each
example to a file.

| Id | Run | Asserts |
|---|---|---|
| P-1 | bare | 25 lines |
| P-2 | twice, with the flag `make -n test` prints | the flag is `gate`; 100 lines each; equal files |
| P-3 | `--hypothesis-profile=tester` | 1000 lines |
| P-4 | `--collect-only -m` naming `tests/characterisation/test_pin.py` and `tests/unit/test_u.py` only | `characterisation and not unit` selects the pin; `(unit or feature) and not slow` does not |
| L-1 | the two template texts | `--hypothesis-profile` once in `Makefile.tmpl`, in `test`; never in `test-control.mk` |
| L-2 | `LANES`, `lane-dry-runs.json` | gain `test-characterisation`; only it and `test` differ from before |

L-1 reads text because `make -n test-changed` runs its recipe; P-4 names two files so the
scaffold's pytest-bdd example is not imported.

## Algorithm / approach

D-1 to D-4, in task order; every lane and probe is safe to re-run.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Read the profile from `os.environ` | Pass `--hypothesis-profile` | `TID251`; an unset variable picks silently |
| Rewrite golden files with an update flag | Edit one by hand, in its own commit | Unseen rewrites (DEC-6) |
## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | `make test` runs each property that sets no `derandomize` itself on the same examples on every run of unchanged code and dependencies | the same 100 twice; `gate` loses `derandomize` | create: a new property; replace: the `gate` registration, the `test` flag; delete: the registration; update, bulk or import, internal: none | P-2; the flag: L-1 |
| INV-2 | Every lane but `make test`, and a bare run, uses `dev` | `test-fast` runs 25; a fast lane gains `gate` | create: a lane; update: a recipe; replace: the default; delete: `load_profile`; bulk or import, internal: none | create, update: L-1; replace, delete: P-1 |
| INV-3 | A test under `tests/characterisation/` carries `characterisation` and no fast lane selects it | the pin by `-m characterisation` only; stamped `unit` | create: a file; update: `_MARKER_BY_DIR`; replace: the folder's name; delete, bulk or import, internal: none | P-4 |
| INV-4 | Without `test-control.mk`, every lane's dry run but `test` and `test-characterisation` is the recorded one | `test-unit` unchanged; `test-fast` gains a flag | update: a recipe; delete: a lane; create, replace, bulk or import, internal: none | L-2 |

Rewritten test: `test_every_lane_without_test_control_is_unchanged` (fixture: `test` changed,
`test-characterisation` added); it still proves every other lane unchanged.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| An unregistered profile, or an old conftest with the new Makefile | pytest stops: `Profile '<name>' is not registered` | Fix the name, or copy D-1 |
| Hypothesis missing, or `PYTEST_DISABLE_PLUGIN_AUTOLOAD` set | `ModuleNotFoundError`, or the flag unrecognised | Restore the pin, or `-p hypothesis` |
| The derandomised gate finds a failure | it repeats on every re-run | Fix the code; `dev` keeps exploring |
| `make test-characterisation` with no pins | pytest exit 5 | As `make test-e2e` today |
| A repo to modernise has no public entrypoint | nothing to pin | Its PLAN says so in place of the pin task |
| A golden file is edited to pass | only the diff shows it | Review (RISK-4) |

## Risks / Trade-offs

- **RISK-1** Prose budget, no exemption: each skill's edits net at most 0 bytes (DEC-7); tasks 1.3
  and 1.7 re-measure after a rebase.
- **RISK-2** Shared files, the second to land rebases: `Makefile.tmpl` (`assurance-profile`),
  `modernizing-existing-projects.md` (`conformance-and-drift`; `strict-typing` numbers its step
  after step 1), `testing-checklist.md` (`rules-to-checks`), the tester brief (`mutation-on-changed-code`),
  `lane-dry-runs.json` (any new lane).
- **RISK-3** A Hypothesis upgrade changes the gate's examples. Harmless; accepted.
- **RISK-4** A golden file rewritten to hide a change. DEC-6 and review; `integrity-guard` later.
- **RISK-5** 25 examples miss what 100 find; caught at `make test` or by the tester. Accepted.
- **RISK-6** `test-strategy` CHK-5 still says "CI runs derandomised" (owner's decision 12). Accepted.

## Open Questions

None; `inputs/qa.md` records every answer.
