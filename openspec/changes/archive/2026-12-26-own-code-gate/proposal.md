# EPIC: Hold skillery's own Python to the house checks

**Parents:** seed `inputs/seeds/owner-seed.md`; audit `inputs/seeds/python-audit-report.md` (section 6); issue 691; spec `quality-checks`; ADR-0021; answers `inputs/qa.md`
**Starts after:** none
**Extends:** `skills/project-setup/references/modernizing-existing-projects.md` (*Adopting the shared checks*), with the scaffold's `ruff.toml.tmpl` and `check_test_integrity.py`

## Why

Skillery gives every project it scaffolds a gate for lint and types, and does not pass that gate
itself. `make validate` runs no Ruff, formatter or type checker on the repository's own Python, so
nothing stops the gap from growing, and any refactoring could be undone unnoticed. On 2026-12-25 the
122 product files had 892 Ruff findings and about 1,700 strict type errors, the 191 test files had
1,175 Ruff findings, and the formatter would change 276 of the 313 files
(`inputs/measurements.md`). Two thirds of the product Python runs in other repositories.

It comes before the refactoring because each later EPIC needs a gate that keeps what it cleaned.

## Appetite

**MEDIUM**, at its lower edge: one new capability, a lint and format gate on our own code, with its
tests and documentation. No refactoring. One line of the shipped `make lint` is a neighbour touched
lightly (DEC-8).

## Kind

development

## Solution outline

1. The checks that the scaffold ships for Ruff and the formatter run on `tools/`, `skills/` and
   `tests/` inside `make validate`, with the scaffold's own settings (DEC-1, DEC-2).
2. All Python is reformatted once, in a pull request with nothing else in it (DEC-5).
3. Files that still fail are listed per rule in the settings file; every other file must be clean
   (DEC-3).
4. The integrity guard protects that settings file, with the rule it has today (DEC-4).
5. The living spec stops forbidding this, and the contributor pages say how a file leaves the list.
6. A scaffolded project's `make lint` checks the format too (DEC-8). The changelog tells an
   upgrading project what fails and how to mend it.

## Success measure

Measured with the pinned tools on the commit that closes the EPIC, against `inputs/measurements.md`.
Fixtures that are faulty on purpose are left out.

| Measure | Baseline | At the close |
|---|---|---|
| Files the formatter would change | 276 of 313 | 0 |
| Files outside the list with a Ruff finding | not gated | 0, and `make validate` fails on one |
| Files on the Ruff list | no list; 229 files have findings (`evidence/plan-measurements.md`) | at most 229 |
| Tests passed in the full suite, before and after the reformatting | same count | same count |
| An unformatted file in a scaffolded project | `make lint` passes | `make lint` fails and names `make format` |
| Time the new checks add to the gate | 0; under 5 s in a trial with cold caches | measured and reported |

Must not be used to reach it: a rule switched off for the whole repository, a folder-wide or wildcard
exemption, a `noqa` added in bulk, or settings looser than the scaffold's.

## Demo

The owner adds a comparison with a magic value to a clean file and sees `make validate` name the
file, line and rule. They then add that file to the list with no decision line, and see the guard
refuse it. In a freshly scaffolded project they leave one file unformatted and see `make lint` fail.

## Key decisions

- **DEC-1** Other projects are held to rules this repository breaks, and `harden-checks-and-tests` DEC-12
  forbids checking our own code. Reverse that part of it: `make validate` runs on our own Python the
  same checks the scaffold ships, not a second set. Because: a second set drifts from the first, costs
  double upkeep, and leaves the shipped checks untried. So: the tools, pins and settings come from the
  scaffold's templates; only the paths and the list of files are ours, and a test fails on any other
  difference. CI runs the same step and stays advisory (ADR-0021).
- **DEC-2** Not every house check pays for itself here yet. Ruff and the formatter block. Because:
  they cover the lint and layout gap in seconds, and every file can be held to them now. So: strict
  mypy, Semgrep, import contracts and coverage stay out. mypy waits because 233 of 284 files would
  start on its list, and it needs settings no project has (21 script roots, a workaround for the
  `rpds` stubs); it starts in `own-code-repository-tools`, the first EPIC that adds types. The format
  check is the one the shipped `make lint` gains (DEC-8).
- **DEC-3** Old findings must not block work, and new ones must. The ratchet is a list of failing files
  per rule: Ruff's `per-file-ignores`. Because: it is our published adoption method, needs no new
  script, and a listed file is still held to every rule it is not listed for. So: a file leaves the
  list in the change that cleans it. Accepted gap: a listed file can gain findings of a rule it is
  listed for. Not: a stored count per file, which is a script to keep and changes in most pull requests.
- **DEC-4** A list that anybody can extend is no ratchet. The settings-file part of
  `check_test_integrity.py` runs here, with the rule every project has: a change to the settings file
  needs a decision line that names the file. Because: the whole guard would have stopped 9 of the last
  14 commits, mostly for ordinary spec edits. So: the existing script gains a way to run that part
  alone; no second guard is written and no rule of it changes. Accepted: a cleaned file's removal
  needs such a line too, and one line naming the settings file covers any added entry.
- **DEC-5** Layout mixed with logic cannot be reviewed. Everything is reformatted once, alone in its
  pull request, when no open pull request changes a file it reformats and after the release.
  Because: later refactoring diffs then show only logic. So: the syntax trees before and after are
  compared once, in that pull request, and no check is kept for it; the commit is listed in
  `.git-blame-ignore-revs`; the changelog names the files a scaffold copies.
- **DEC-6** The seed is larger than one appetite. It becomes an initiative of four EPICs, in this
  order, each starting after the one above is archived:

  | EPIC | Appetite | Outcome |
  |---|---|---|
  | `own-code-gate` | MEDIUM | this EPIC |
  | `own-code-architecture` | SMALL | the architecture records describe skillery's tools and scripts and who runs each, beside the nine bundles they hold today |
  | `own-code-repository-tools` | LARGE | `tools/` and the tests meet the standard, area by area, behaviour unchanged; the type check starts here (DEC-2); the feature files are sorted (DEC-7) |
  | `own-code-shipped-scripts` | LARGE | the scripts that run in other repositories meet it, behaviour pinned by tests first, load-bearing ones last, contracts on the ports that exist |

  Because: the gate protects what follows, the records name the boundaries, and the method is proven where a
  fault stays in this repository. So: issue 691 is EPICs 3 and 4. Issue 690 is a different need and stays
  its own issue, after EPIC 3. Not: an EPIC for contracts, since the code has eight interfaces, all in
  shipped scripts.
- **DEC-7** The seed asks for BDD, and no test executes a feature file (5,966 lines). The files are first
  sorted into scenarios about code and scenarios about agents, in `own-code-repository-tools`; whether
  the code scenarios become executable is decided after that. Because: a test runner cannot execute how an
  agent behaves, and nobody has counted how many scenarios are about code. So: this EPIC changes no feature
  file.
- **DEC-8** Running the shipped checks here showed that the shipped `make lint` never checks the
  format; only the optional commit hook does. This EPIC corrects it in the Makefile every scaffolded
  project receives. Because: otherwise skillery runs a format check that no project gets. So: the
  shipped `make lint` runs the format check. Cost, accepted by the owner: a project that upgrades
  with unformatted code fails `make lint` until it runs `make format` (RISK-5). Assumed, not asked:
  the failure message names `make format`; the upgrade does not reformat a project's code.

## No-gos

- No refactoring, renaming, new layer, contract or added type annotation; those are the later EPICs.
- No change to what any script does, prints or returns, other than the guard's new option (DEC-4),
  and no new dependency in a shipped script.
- No mypy, Semgrep, import contract or coverage gate on our own code.
- No full integrity guard on skillery, and no change to a rule of the guard: what it finds, what
  lifts a finding and its exit codes stay.
- No change to a scaffolded project's gate other than the one of DEC-8: no new rule, no change to the
  Ruff or mypy settings templates, the commit hook or the profile levels.
- No reformatting of a scaffolded project's code by the upgrade; the project runs `make format` itself.
- Nothing from issue 210, which waits for recorded failures, and nothing of the test-time cuts already in
  progress.

---

## Reconciliation

As delivered, 2026-12-26.

| Part | Delivered | PR |
|---|---|---|
| EPIC and PLAN | shaped, gated, closing round answered | [#1062](https://github.com/meaningfy-ws/skillery/pull/1062) |
| Stage 1, the reformatting | all Python in scope reformatted once, alone; 6196 tests passed before and after; the commit listed in `.git-blame-ignore-revs` | [#1075](https://github.com/meaningfy-ws/skillery/pull/1075) |
| The decision on the guard's lift | how stage 2 narrows the lift and runs (`evidence/decisions-log.md`) | [#1078](https://github.com/meaningfy-ws/skillery/pull/1078) |
| Stage 2, the gate | `ruff.toml` with the list, the guard's `--settings`, `make check-own-code` inside `make validate`, the advisory CI step | [#1079](https://github.com/meaningfy-ws/skillery/pull/1079) |
| Stage 3, the shipped `make lint` and the pages | the format check in the scaffold's `make lint`; `quality.adoc`, `CONTRIBUTING.md`, `CHANGELOG.md`; the playwright conftest template formatted (D-10) | [#1082](https://github.com/meaningfy-ws/skillery/pull/1082) |
| Close | acceptance report and acceptance | [#1084](https://github.com/meaningfy-ws/skillery/pull/1084) |

Against the success measure (`evidence/acceptance.md`): the formatter would change 0 files; 0 files
outside the list have a Ruff finding, and the gate fails on one; 227 files are on the list (at most
229); 6196 tests passed before and after the reformatting; an unformatted file fails `make lint` in
a scaffolded project; the new checks add 0.19 s cold and 0.13 s warm.

Shaped and not delivered: the advisory step in CI was never seen to run, because the `validate`
workflow is disabled in the repository's settings; the owner accepted with that criterion failed
and known. It and the review findings rejected under the floor (D-1, D-8, D-10) are in issue
[#1076](https://github.com/meaningfy-ws/skillery/issues/1076).

## What Changes

- `Makefile`: the new step inside `validate`; `.github/workflows/validate.yml`: the same, advisory.
- A new root `ruff.toml`, made from the scaffold's template.
- `check_test_integrity.py`: a way to run its settings-file part alone.
- `skills/project-setup/assets/templates/root/Makefile.tmpl`: `lint` also checks the format. **BREAKING**
  for a project with unformatted code.
- Python under `tools/`, `skills/` and `tests/`: layout only; `.git-blame-ignore-revs`.
- `docs/modules/ROOT/pages/development/quality.adoc`, `CONTRIBUTING.md`, `CHANGELOG.md`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `quality-checks`: the requirement "The quality folder's tool tests run locally and skip in CI" no longer
  forbids Ruff and the formatter on skillery's own code; a requirement for the gate and its list is
  added; a scaffolded project's `make lint` also checks the format.
- `test-integrity-guard`: the settings-file part can run alone.

## Impact

- The shipped scripts change in layout, so `make check-setup` in a scaffolded project reports them as
  different until that project upgrades. It gates nothing.
- A scaffolded project that upgrades fails `make lint` while it has unformatted code (DEC-8, RISK-5).
  The changelog entry is marked breaking and gives the remedy.
- For the PLAN's Risks: RISK-1 to RISK-5 of `inputs/qa.md`.
