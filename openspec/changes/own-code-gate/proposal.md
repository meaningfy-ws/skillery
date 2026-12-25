# EPIC: Hold skillery's own Python to the house checks

**Parents:** seed `inputs/seeds/owner-seed.md`; audit `inputs/seeds/python-audit-report.md` (section 6); issue 691; spec `quality-checks`; ADR-0021; answers `inputs/qa.md`
**Starts after:** none
**Extends:** `skills/project-setup/references/modernizing-existing-projects.md` (*Adopting the shared checks*), with the scaffold's `ruff.toml.tmpl`, `mypy.ini.tmpl`, `mypy-ratchet.ini` and `check_test_integrity.py`

## Why

Skillery gives every project it scaffolds a gate for lint and types, and does not pass that gate
itself. `make validate` runs no Ruff, formatter or type checker on the repository's own Python, so
nothing stops the gap from growing, and any refactoring could be undone unnoticed. On 2026-12-25 the
122 product files had 892 Ruff findings and about 1,700 strict type errors, the 191 test files had
1,175 Ruff findings, and the formatter would change 276 of the 313 files
(`inputs/measurements.md`). Two thirds of the product Python runs in other repositories.

It comes before the refactoring because each later EPIC needs a gate that keeps what it cleaned.

## Appetite

**MEDIUM**: one new capability, a gate on our own code, with its tests and documentation. No
refactoring. The two corrections to the shipped checks (DEC-8) are a neighbour touched lightly: one
line in the shipped `make lint` and one rule of a guard this EPIC already changes. They put the EPIC
at the upper edge of MEDIUM. A third change to a shipped check would outgrow it and is a no-go.

## Kind

development

## Solution outline

1. The checks that the scaffold ships for Ruff, the formatter and strict mypy run on `tools/`,
   `skills/` and `tests/` inside `make validate`, with the scaffold's own settings (DEC-1, DEC-2).
2. All Python is reformatted once, in a pull request with nothing else in it (DEC-5).
3. Files that still fail are listed per rule in the settings files; every other file must be clean
   (DEC-3).
4. The integrity guard protects those settings files (DEC-4).
5. The living spec stops forbidding this, and the contributor pages say how a file leaves the list.
6. Scaffolded projects get the two corrections that running the checks here showed: their `make lint`
   checks the format, and their guard passes a removed entry and wants the file's name for an added
   one (DEC-8). The changelog tells an upgrading project what fails and how to mend it.

## Success measure

Measured with the pinned tools on the commit that closes the EPIC, against `inputs/measurements.md`.
Fixtures that are faulty on purpose are left out.

| Measure | Baseline | At the close |
|---|---|---|
| Files the formatter would change | 276 of 313 | 0 |
| Files outside the lists with a Ruff or mypy finding | not gated | 0, and `make validate` fails on one |
| Files on the Ruff list | no list; 232 files have findings | at most 232 |
| Tests passed in the full suite, before and after the reformatting | same count | same count |
| An unformatted file in a scaffolded project | `make lint` passes | `make lint` fails and names `make format` |
| A cleaned file's entry removed from a list, with no decision line | the guard fails | the guard passes |
| An entry added under a decision line that names only the settings file | the guard passes | the guard fails |
| Time the new checks add to the gate | 0; under 5 s in a trial with cold caches | measured and reported |

Must not be used to reach it: a rule switched off for the whole repository, a folder-wide or wildcard
exemption, a `noqa` or `type: ignore` added in bulk, or settings looser than the scaffold's.

## Demo

The owner adds a comparison with a magic value to a clean file and sees `make validate` name the
file, line and rule. They then add that file to the list with no decision line that names it, and see
the guard refuse it. In a freshly scaffolded project they leave one file unformatted and see
`make lint` fail.

## Key decisions

- **DEC-1** Other projects are held to rules this repository breaks, and `harden-checks-and-tests` DEC-12
  forbids checking our own code. Reverse that part of it: `make validate` runs on our own Python the
  same checks the scaffold ships, not a second set. Because: a second set drifts from the first, costs
  double upkeep, and leaves the shipped checks untried. So: the tools, pins and settings come from the
  scaffold's templates; only the paths and the list of files are ours, and a test fails on any other
  difference. CI runs the same step and stays advisory (ADR-0021).
- **DEC-2** Not every house check pays for itself here yet. Ruff, the formatter and strict mypy block.
  Because: they cover almost all of the measured gap in seconds; the blocking Semgrep rules take 9 s to
  find one thing, the 37 exception classes, and two packages have layers. So: Semgrep, import contracts
  and coverage stay out. The format check is the one the shipped `make lint` gains (DEC-8).
- **DEC-3** Old findings must not block work, and new ones must. The ratchet is a list of failing files
  per rule: Ruff's `per-file-ignores` and mypy's per-module sections. Because: it is our published
  adoption method, needs no new script, and a listed file is still held to every rule it is not listed
  for. So: a file leaves the list in the change that cleans it. Accepted gap: a listed file can gain
  findings of a rule it is listed for. Not: a stored count per file, which is a script to keep and
  changes in most pull requests.
- **DEC-4** A list that anybody can extend is no ratchet. The settings-file part of
  `check_test_integrity.py` runs here; an added entry needs a decision id. Because: the whole guard
  would have stopped 9 of the last 14 commits, mostly for ordinary spec edits. So: the existing
  script gains a way to run that part alone; no second guard is written. A removed entry passes, and an
  added one needs a decision line that names the added file (DEC-8).
- **DEC-5** Layout mixed with logic cannot be reviewed. Everything is reformatted once, alone in its
  pull request, when no open pull request changes a file it reformats and after the release. Because: later refactoring
  diffs then show only logic. So: the syntax trees before and after are compared once, in that pull
  request, and no check is kept for it; the commit is listed in `.git-blame-ignore-revs`; the changelog
  names the files a scaffold copies.
- **DEC-6** The seed is larger than one appetite. It becomes an initiative of four EPICs, in this
  order, each starting after the one above is archived:

  | EPIC | Appetite | Outcome |
  |---|---|---|
  | `own-code-gate` | MEDIUM | this EPIC |
  | `own-code-architecture` | SMALL | the architecture records describe skillery's tools and scripts and who runs each, beside the nine bundles they hold today |
  | `own-code-repository-tools` | LARGE | `tools/` and the tests meet the standard, area by area, behaviour unchanged; the feature files are sorted (DEC-7) |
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

- **DEC-8** Running the shipped checks here showed two faults in them: the shipped `make lint` never
  checks the format (only the optional commit hook does), and the guard asks for a decision id when a
  cleaned file leaves a list, while one line naming the settings file lets any file be added. This EPIC
  corrects both in the checks every scaffolded project receives. Because: otherwise skillery runs a format
  check that no project gets, and the guard is slowest and weakest in the two refactoring EPICs, where
  files leave the list. So: the shipped `make lint` runs the format check; in the per-file lists of the
  Ruff and mypy settings the guard passes a removed entry and lifts an added one only by a decision line
  that names the added file. Cost, accepted by the owner: a project that upgrades with unformatted code
  fails `make lint` until it runs `make format`, and a project with an open change that adds an entry under
  a line naming only the settings file fails the guard until the line names the file (RISK-5).
  Assumed, not asked: the failure message names `make format`; the upgrade does not reformat a project's code.

## No-gos

- No refactoring, renaming, new layer, contract or added type annotation; those are the later EPICs.
- No change to what any script does, prints or returns, other than the guard (DEC-4), and no new
  dependency in a shipped script.
- No Semgrep, import contract or coverage gate on our own code.
- No full integrity guard on skillery.
- No change to a scaffolded project's gate other than the two of DEC-8: no new rule, no change to the
  Ruff or mypy settings templates, the commit hook or the profile levels.
- No reformatting of a scaffolded project's code by the upgrade; the project runs `make format` itself.
- No other change to the guard: its other findings, its lifting rule for tests, specs and source, and its
  exit codes stay.
- No type fix in a script that runs unattended: those files stay on the list until `own-code-shipped-scripts`.
- Nothing from issue 210, which waits for recorded failures, and nothing of the test-time cuts already in
  progress.

---

## What Changes

- `Makefile`: the new step inside `validate`; `.github/workflows/validate.yml`: the same, advisory.
- New root settings for Ruff and mypy, made from the scaffold's templates; mypy pinned in
  `requirements-quality.txt` at the scaffold's version.
- `check_test_integrity.py`: a way to run its settings-file part alone; a removed list entry passes; an
  added one needs a decision line naming the added file. **BREAKING** for a project with such an entry open.
- `skills/project-setup/assets/templates/root/Makefile.tmpl`: `lint` also checks the format. **BREAKING**
  for a project with unformatted code.
- Python under `tools/`, `skills/` and `tests/`: layout only; `.git-blame-ignore-revs`.
- `docs/modules/ROOT/pages/development/quality.adoc`, `CONTRIBUTING.md`, `CHANGELOG.md`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `quality-checks`: the requirement "The quality folder's tool tests run locally and skip in CI" no longer
  forbids the checks on skillery's own code; a requirement for the gate and its list is added; a
  scaffolded project's `make lint` also checks the format.
- `test-integrity-guard`: the settings-file part can run alone; a removed list entry is no finding; an
  added one is lifted only by a line naming the added file.

## Impact

- The shipped scripts change in layout, so `make check-setup` in a scaffolded project reports them as
  different until that project upgrades. It gates nothing.
- A scaffolded project that upgrades fails `make lint` while it has unformatted code, and fails the guard
  while an open change adds a list entry under a line naming only the settings file (DEC-8, RISK-5). The
  changelog entry is marked breaking and gives both remedies.
- For the PLAN's Risks: RISK-1 to RISK-5 of `inputs/qa.md`, and each script's lowest Python version (the
  roadmap package declares 3.10, the measurements used 3.11).
