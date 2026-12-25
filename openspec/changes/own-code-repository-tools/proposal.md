# EPIC: Bring `tools/` to the house standard

**Parents:** seed `inputs/seeds/owner-seed.md`; issue 691 (first half); `own-code-gate` DEC-2, DEC-3, DEC-4, DEC-6; the audit of 2026-12-25 (sections 5 and 6); rule P-0013; answers `inputs/qa.md`
**Starts after:** `own-code-gate` archived
**Extends:** `tools/repo_lint/checks/` and its `CheckResult`; the target `make check-own-code` and the Ruff list of `own-code-gate`; the lint fixtures under `tests/lint_fixtures/`

## Why

The Python in `tools/` checks and builds every release of skillery, and it was written before the
house standard applied to it. Once `own-code-gate` is delivered, these files sit on its list of
files still to clean, and a listed file can keep gaining findings of the rules it is listed for.
The gate checks no types at all: it leaves the type check to the first EPIC that adds types
(`own-code-gate` DEC-2), which is this one. Measured on 2026-12-25: the 50 files of `tools/` have
284 Ruff findings in 34 files and 404 strict type errors in 32 files, and one file
(`repo_lint/lint.py`) is 2,234 lines and was touched by 41 commits in 30 days.

It comes before `own-code-shipped-scripts` because a fault made here stays in this repository, so the
method is proven where it is cheap to be wrong.

## Appetite

**LARGE**: five related areas of one folder migrate to the standard, one check is added to the gate
and one file is split. It sits at the upper edge. The cut line is the order of DEC-5: an area not
reached stays on the lists and the close says so. A new runtime dependency, a deletion or a type
check of the tests would outgrow it and is a no-go.

## Kind

development

## Solution outline

1. The gate gains a strict type check for `tools/` only, with a list of the modules that fail it
   today (DEC-8).
2. Every file of `tools/` leaves the Ruff list and the type list (DEC-1).
3. One structural change: `lint.py` is split into the existing `checks/` package (DEC-1).
4. Each area is proven unchanged by comparing its outputs before and after, and a line with no test
   gets one before it is changed (DEC-4).
5. The work goes area by area, one pull request each, smallest first (DEC-5).

## Success measure

Measured with the pinned tools on the commit that closes the EPIC. The Ruff baseline is the gate's
list at the archive of `own-code-gate`; the figures below are of 2026-12-25 and the first task
measures them again.

| Measure | Baseline | At the close |
|---|---|---|
| Files of `tools/` on the Ruff list | 34 of 50 have findings | 0, but the files the close names with a reason |
| Modules of `tools/` on the type list | no type check exists; 32 of 50 files have 404 errors | 0, but the modules the close names with a reason; `make check-own-code` runs the type check |
| Check functions in `repo_lint/lint.py` | the file has 110 functions in 2,234 lines | none but a function the close names as still listed; it holds the entry point and the re-exported names |
| Output of `make lint` on the repository and on each lint fixture, before and after each area | recorded per pull request | same exit code, same messages |
| Bytes written by each generator (`bundles/`, catalogue map, artefact overview, roadmap page, setup manifest) | recorded per pull request | identical |
| Tests collected, and tests skipped | recorded per pull request | collected not lower, skipped not higher |

Must not be used to reach it: a `noqa` or `type: ignore`, or `Any`, added to silence a finding; a rule
or an error code switched off outside a listed module, or an exemption added; a reworded message or
changed exit code; a test deleted, skipped or weakened; a new runtime dependency.

## Demo

The owner runs `make check-own-code` and sees the type check of `tools/` pass, opens `ruff.toml`
and `mypy.ini` and finds no entry for a file of `tools/` in either but those the close names with
a reason, then opens the comparison
report of the `repo_lint` pull request and sees the lint's messages equal before and after.

## Key decisions

- **DEC-1** The standard has parts a check sees (Ruff, strict types) and parts it does not (models,
  logging, layers), and without a finish line the work has no end. `tools/` is finished when every
  file has left the Ruff list and the type list and one structural change is made: `lint.py` split
  into `checks/`. Because: it removes the measured gap; it extends what exists; and CI runs these
  tools with only `pyyaml` and `pytest`. So: a magic value becomes a named constant beside its use,
  and both lists go to zero for `tools/`, so that the code visibly meets the rules the scaffold
  sets for other projects. Not: an `exceptions` module per package or
  dataclasses in place of dictionaries; no check asks for either, the first adds five files and the
  second found no case at planning. Not: Pydantic models, logging in place of the 24 `print` calls
  (they are the tools' output) or four layers per package; the owner chose the lighter line.
- **DEC-2** The 135 test files with Ruff findings are a second outcome with its own method, and
  three outcomes did not fit one LARGE. They are the EPIC `own-code-tests`, not this one. Because:
  the test files need no type check and no comparison of tool output; and their work is one rule
  family over many files. So: here a test file is added (DEC-4) and none is cleaned; the tests
  stay on the gate's Ruff list.
- **DEC-3** The audit called the scenario, trigger and Langfuse tools (1,988 lines, 103 Ruff
  findings) tooling around tooling, and refactoring code that is then deleted is waste. No part of
  `tools/` is left out, and nothing is deleted or replaced by a standard tool here. Because: those
  tools are live (27 commits in 14 days); a replacement changes behaviour; and a deletion is the
  owner's separate decision. So: they are an area like the others.
- **DEC-4** A refactoring that changes what a tool does is a fault nobody sees until a release: in
  issue 469 a lint check stopped firing. Behaviour is unchanged, and each area proves it. Because:
  the tools have outputs that can be compared exactly; the lint has a negative fixture per check; and
  an outside repository imports 13 functions of `tools.repo_lint` by name (issue 690). So: before and
  after each area the lint's exit code and messages and the generators' bytes are compared; a moved
  function stays importable under its old name; a line to be changed that no test runs gets a test of
  its present behaviour first; a bug found on the way becomes an issue, not a fix.
- **DEC-5** 50 files do not fit one reviewable change, and `lint.py` conflicts with most open work.
  The areas go in this order, one pull request each: single-file tools, packaging and generators,
  the scenario tools, `repo_lint`, `roadmap`. Because: the smallest area proves the method; the
  split of `lint.py` needs the method proven; and `tools/roadmap` is called by the unattended lead,
  so it goes when the method is surest. So: the split of `lint.py` is alone in its pull request,
  merged when no other is open; a cleaned file leaves its lists in the same pull request; an area
  not reached stays listed. Not: one pull request per script (issue 691), which is about fifty.
- **DEC-6** Counting the feature scenarios by kind (`own-code-gate` DEC-7) has nothing to do with
  the code of `tools/`. It is the EPIC `own-code-scenario-count`, not this one. Because: it edits
  no Python and waits on nothing here. So: no feature file is read, edited or counted here.
- **DEC-7** Whether the code scenarios become executable is decided on that count, so the decision
  goes with it to `own-code-scenario-count`. So: no step definition and no BDD runner is added here.
- **DEC-8** `own-code-gate` blocks on Ruff and the formatter and runs no type check; it names this
  EPIC as the place where the type check starts. The type check is built here, for `tools/` only:
  strict mypy with settings of its own in a root `mypy.ini`, run by `make check-own-code`, with one
  list entry per module that fails today. Because: `tools/` is the code this EPIC types; a check
  that does not run cannot keep a typed file typed; and the gate's guard already watches a file
  named `mypy.ini`. So: mypy and the stub package of `yaml` are pinned among the quality tools,
  never among what the tools import; the requirement that forbids mypy on our own code changes for
  `tools/` (spec `quality-checks`); CI runs the check as it runs the gate, without failing the
  job. Not: a type check of `tests/` or `skills/`; the scaffold's Semgrep, import contracts or
  coverage gate.

## No-gos

- No change to what any tool prints, returns or writes, and no bug fixed on the way.
- No new runtime dependency, Pydantic model, logging conversion or layer in `tools/`.
- No tool deleted or replaced by a standard tool, and no test deleted, skipped or moved to another lane.
- No existing test file cleaned (`own-code-tests`), and no feature file read or counted
  (`own-code-scenario-count`).
- No change to a script under `skills/` (that is `own-code-shipped-scripts`).
- No type check of `tests/` or `skills/`.
- No Ruff rule switched off, no change to the gate's Ruff settings beyond removing the entries of
  cleaned files, and no change to its guard.
- The lint's two result shapes are not unified and no callable skill lint is added (issue 690).
- No new tool or script. The one new check is the type check of DEC-8 with the test of its settings.

---

## What Changes

- `mypy.ini` (new), `requirements-quality.txt`, `Makefile`, the CI workflow: the type check of `tools/`.
- `tools/`: every Python file, in structure and types; `tools/repo_lint/lint.py` split into
  `tools/repo_lint/checks/`; one new module, `tools/config_resolver.py`.
- `tests/`: tests of present behaviour added where a line has none; the test of the type settings.
- `ruff.toml` and `mypy.ini`: entries for `tools/` removed as files are cleaned.
- `evidence/`: the baseline and the comparison reports.
- `CHANGELOG.md`: one line per area.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `lint-contract`: one added requirement, a moved legacy check stays importable from
  `tools.repo_lint.lint` (DEC-4). No behaviour of the lint changes.
- `quality-checks`: the requirement that skillery runs no mypy on its own code is changed, and
  one requirement is added: `tools/` is type-checked with a list (DEC-8).

## Impact

- Open pull requests that edit `tools/repo_lint/lint.py` rebase after its split (RISK-2).
- An outside caller of `tools.repo_lint` at a pinned commit is unaffected; at a new commit the 13 names still import.
- `tools/roadmap` is read by the unattended lead's precheck (RISK-3).
- A contributor who edits `tools/` needs mypy installed for `make validate` (`make install` installs it).
- `own-code-tests` does not use `tools/config_resolver.py`: it has its own `tests/config_resolver.py`.
