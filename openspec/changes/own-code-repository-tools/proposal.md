# EPIC: Bring `tools/` and the tests to the house standard

**Parents:** seed `inputs/seeds/owner-seed.md`; issue 691 (first half); `own-code-gate` DEC-3, DEC-6, DEC-7, DEC-8; the audit of 2026-12-25 (sections 5 and 6); rule P-0013; answers `inputs/qa.md`
**Starts after:** `own-code-architecture` archived
**Extends:** `tools/repo_lint/checks/` and its `CheckResult`; the per-file lists of `own-code-gate`; the lint fixtures under `tests/lint_fixtures/`

## Why

The Python in `tools/` checks and builds every release of skillery, and it was written before the
house standard applied to it. Once `own-code-gate` is delivered, these files sit on its lists of
files still to clean, with most of the test files beside them, and a listed file can keep gaining
findings of the rules it is listed for. Measured on 2026-12-25 (`inputs/round1.md`): the 51 files of
`tools/` have 286 Ruff findings and 413 strict type errors, one file (`repo_lint/lint.py`) is 2,234
lines and was touched by 41 commits in 30 days, and 134 test files have about 1,150 Ruff findings.
The seed also asks for BDD, while none of the 607 scenarios in the feature files is executed and
nobody has counted how many are about code.

It comes before `own-code-shipped-scripts` because a fault made here stays in this repository, so the
method is proven where it is cheap to be wrong.

## Appetite

**LARGE**: several related areas of one folder migrate to the standard, with the test files, and one
count is produced. It sits at the upper edge. The cut line is the order of DEC-5: an area not reached
stays on the list and the close says so. A new dependency, a deletion or an executable scenario would
outgrow it and is a no-go.

## Kind

development

## Solution outline

1. Every file of `tools/` leaves the gate's lists for Ruff and strict types (DEC-1).
2. Three structural changes: `lint.py` is split into the existing `checks/` package, the exception
   classes move to one module per package, and a file read into a dictionary is read into the
   dataclass that already exists for it (DEC-1).
3. Every test file leaves the Ruff list; assertions are split, no test is deleted (DEC-2).
4. Each area is proven unchanged by comparing its outputs before and after, and a line with no test
   gets one before it is changed (DEC-4).
5. The work goes area by area, one pull request each, smallest first (DEC-5).
6. The scenarios of the feature files are counted by kind in one table, and the owner takes the BDD
   decision on it at the close (DEC-6, DEC-7).

## Success measure

Measured with the pinned tools on the commit that closes the EPIC. The baseline is the state at the
archive of `own-code-gate`; the figures below are of 2026-12-25, before its reformatting, and are
re-measured when the PLAN is derived (`inputs/qa.md`, assumptions that wait).

| Measure | Baseline | At the close |
|---|---|---|
| Files of `tools/` on the Ruff list | 35 of 51 have findings | 0 |
| Files of `tools/` on the type list | 33 of 51 have errors | 0 |
| Test files on the Ruff list | 134 have findings | 0 |
| Check functions in `repo_lint/lint.py` | the file has 110 functions in 2,234 lines | none; it holds the entry point and the re-exported names |
| Exception classes of `tools/` outside an `exceptions` module | 9 | 0 |
| Output of `make lint` on the repository and on each lint fixture, before and after each area | recorded per pull request | same exit code, same messages |
| Bytes written by each generator (`bundles/`, catalogue map, artefact overview, roadmap page, setup manifest) | recorded per pull request | identical |
| Tests collected, and tests skipped | recorded per pull request | collected not lower, skipped not higher |
| Scenarios in the sorting table | 607 in 61 feature files | the table's sum equals the count in the files |

Must not be used to reach it: a `noqa` or `type: ignore`, or `Any`, added to silence a finding; a rule
switched off or an exemption added; a reworded message or changed exit code; a test deleted, skipped
or weakened; a new dependency.

## Demo

The owner opens the gate's two lists and finds no entry for `tools/` in either and none for
`tests/` in the Ruff list, then opens the
comparison report of the `repo_lint` pull request and sees the lint's messages equal before and
after. They read the sorting table and say whether the code scenarios become executable.

## Key decisions

- **DEC-1** The standard has parts a check sees (Ruff, strict types) and parts it does not (models,
  logging, layers), and without a finish line the work has no end. `tools/` is finished when every
  file has left the gate's lists and three structural changes are made: `lint.py` split into
  `checks/`, exceptions in one module per package, existing dataclasses in place of dictionaries.
  Because: it removes the measured gap; it extends what exists; and CI runs these tools with only
  `pyyaml` and `pytest`. So: a magic value becomes a named constant beside its use; a dataclass is
  used only where one exists for that record. Not: Pydantic models, logging in place of the 24
  `print` calls (they are the tools' output) or four layers per package; the owner chose the lighter
  line.
- **DEC-2** Three quarters of the test findings are one rule, the composite assertion, and the tests
  of the shipped scripts are what the next EPIC refactors against. All test files leave the Ruff
  list, the tests of `tools/` first. Because: one method is applied once; the change is mechanical;
  and the next EPIC then starts from clean tests. So: assertions are split, nothing is deleted, and
  the number of collected tests does not fall. Not: the audit's test cuts, which are separate work.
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
- **DEC-5** 51 files and 134 test files do not fit one reviewable change, and `lint.py` conflicts
  with most open work. The areas go in this order, one pull request each: single-file tools,
  packaging and generators, the scenario tools, `repo_lint`, `roadmap`; the test files of other code
  follow. Because: the smallest area proves the method; the split of `lint.py` needs the method
  proven; and `tools/roadmap` is called by the unattended lead, so it goes when the method is surest.
  So: the split of `lint.py` is alone in its pull request, merged when no other is open; a cleaned
  file leaves its list in the same pull request; an area not reached stays listed. Not: one pull
  request per script (issue 691), which is about fifty.
- **DEC-6** `own-code-gate` DEC-7 asks that the scenarios be sorted into those about code and those
  about agents, and does not say what the sort leaves behind. It leaves one table in the EPIC's
  evidence: per feature file, the scenarios a test could run, those about an agent's behaviour and the
  manual ones, with the rule that tells them apart. Because: the decision needs a count; the lint and
  17 test modules name these files; and a tag is useful only once scenarios are executed. So: no
  feature file is edited or moved.
- **DEC-7** The seed asks for BDD, and whether the code scenarios become executable depends on a
  count nobody has. The EPIC closes by putting the table and a recommendation to the owner; executable
  scenarios, if chosen, are a new EPIC on the roadmap. Because: the EPIC is LARGE already; its size
  must not depend on an unknown number; and the decision is the owner's. So: no step definition and no
  BDD runner is added here.

## No-gos

- No change to what any tool prints, returns or writes, and no bug fixed on the way.
- No new dependency, Pydantic model, logging conversion or layer in `tools/`.
- No tool deleted or replaced by a standard tool, and no test deleted, skipped or moved to another lane.
- No feature file edited, tagged or moved; no executable scenario.
- No change to a script under `skills/` (that is `own-code-shipped-scripts`): its tests are cleaned,
  its code is not touched.
- No change to the gate, its settings or its guard, and no rule switched off.
- The lint's two result shapes are not unified and no callable skill lint is added (issue 690).
- No new tool, script or check.

---

## What Changes

- `tools/`: every Python file, in structure and types; `tools/repo_lint/lint.py` split into `tools/repo_lint/checks/`.
- `tests/`: the test files, assertions split; tests of present behaviour added where a line has none.
- The gate's Ruff and mypy settings: entries for `tools/` and `tests/` removed as files are cleaned.
- `evidence/`: the comparison reports and the sorting table of the feature files.
- `CHANGELOG.md`: one line per area.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `lint-contract`: one added requirement, a moved legacy check stays importable from
  `tools.repo_lint.lint` (DEC-4). No behaviour of the lint changes.

## Impact

- Open pull requests that edit `tools/repo_lint/lint.py` rebase after its split (RISK-2).
- An outside caller of `tools.repo_lint` at a pinned commit is unaffected; at a new commit the 13 names still import.
- `tools/roadmap` is read by the unattended lead's precheck (RISK-3).
- For the PLAN's Risks: RISK-1 to RISK-5 of `inputs/qa.md`.
