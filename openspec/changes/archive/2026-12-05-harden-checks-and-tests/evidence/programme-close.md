# The programme's closing check (task 3.12)

2026-12-05, on skillery `develop` at `5d636db` (D-68; handed over by `test-suite-care` D-45).
For the owner to read; acceptance is that the owner has read it. **Read and accepted by the
owner, 2026-12-05.**

## 1. `make check-quality` in the trial repository

rdf-persistence `develop` at `9e2de5a`, in a throwaway worktree, removed afterwards; nothing was
committed or pushed there (owner's choice: measure, and re-time the tests). The shared checks
were adopted by hand at the minimum: the template's quality targets and scripts, fetched at
`v3.25.0`.

| Measure | 17 Nov trial, before / after | Now |
|---|---|---|
| `make check-quality`, shared checks adopted | none | 95.5 s, **fails** (below) |
| Run A: unit, feature and generator tests, no coverage | 123 s / 72 s | 1,841 s (553 s of it queued) |
| `make check-all` | 3 min 59 s / 2 min 28 s | 23 min 50 s (91 s queued) |

**The times are not comparable with the trial.** The machine was busy throughout (load 15 to 33
on 20 cores, other sessions' test runs), the repository's own test queue gave 6 to 9 workers, and
the suite has grown: Run A now runs 14,446 cases (11,317 unit, 381 feature, 2,748 generator)
where the trial counted 6,790 unit and feature cases. Read them as upper bounds. A comparable
figure needs one run on an idle machine.

**What `check-quality` finds**, passing `check-style`, `check-types`, `check-layout` and the
repository's own targets:

- `check-architecture`: import-linter keeps 27 of 27 contracts; `check_contracts.py` fails with
  35 ignored imports without a decision comment and no exhaustive contract over the root package.
- `check-semgrep`: 832 gating findings, 746 of them `mfy-sparql-built-from-strings`, 75
  `mfy-test-network-call`, 9 `mfy-exception-outside-exceptions-module`, 2 `mfy-test-real-sleep`.
- `check-makefile`: 5 checkmake `uniquetargets` findings, all false: GNU make target-specific
  `export` lines (`test-containers: export X = …`) read as duplicate targets.

**For skillery, from the trial** (filed with the owner's consent, D-71):

1. #431: checkmake's `uniquetargets` fails on target-specific variables; tune
   `quality/checkmake/python-project.ini` or document the case.
2. #432: `mfy-sparql-built-from-strings` fires 746 times in a library whose job is to build
   SPARQL; the rule, or its adoption step, needs scoping for such a project.
3. #433: `check-semgrep` scans only `$(PACKAGE_NAME)` and `tests`; a second package
   (`rdf_persistence_generation`) is never scanned, and the adoption guide does not mention it.
4. #434: `test-suite-care`'s phase-times plug-in keeps only the last pytest session of a
   multi-session `make test`.

## 2. Rows of the nine matrix files still `gap`

Four, from `skills/test-strategy/references/` (all others are `exists` or `accepted`):

| File | Row | Criterion | Target |
|---|---|---|---|
| `generic-writing.md:7` | VAL | the owner approves the stated success before drafting | D (`generic-task-test-profiles`) |
| `generic-writing.md:24` | ADQ | whether the writing checks would catch a bad piece | D |
| `generic-writing.md:25` | ROB | an adversarial reader who tries to break the draft | D |
| `software.md:49` | CLR | whether a reader can act on the code and its tests | none yet |

## 3. Steps that need the owner

Read from the skills on `develop`, happy path, every step cited in the walk.

**One SMALL EPIC, shaping to archive: 8** under the default authority; **6** with a per-EPIC
grant. Seeds list (1), two question rounds (2), scenario sign-off at the gate (1), consent to the
stage's commits (1), the merge (1), the demo or its skip (1), the archive commit (1). The grant
removes the commit, merge and archive consents and adds itself. Read literally, the default
authority asks consent per commit: a three-task stage with one fix would then need 12.

**One offer, requirements to send: 1**, the send, and it comes from `guardrails` and
`sales-pipeline-custody`, not from `proposal-writing` or `estimation`, which ask the owner nothing.

What the walk found, for the owner to weigh:

- The offer has no owner review of scope or price before the send, and no step turns person-days
  into an amount (no day rate is named). Who gives the three-point figures and the confidence `k`
  is not said.
- `epic-delivery`'s Quick Start commits without consent and says the developer is touched "at the
  gate and at the merge", which holds only under a grant (`SKILL.md:30, 43, 118`).
- Whether one consent covers a stage's commits, whether a push needs its own, and how the archive
  commit reaches `develop` after the last merge are not written anywhere.
