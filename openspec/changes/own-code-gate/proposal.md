# EPIC: Hold skillery's own Python to the house checks

**Parents:** seed `inputs/seeds/owner-seed.md`; audit `inputs/seeds/python-audit-report.md` (section 6); issue 691; spec `quality-checks`; ADR-0021; answers `inputs/qa.md`
**Starts after:** none
**Extends:** `skills/project-setup/references/modernizing-existing-projects.md` (*Adopting the shared checks*), with the scaffold's `ruff.toml.tmpl`, `mypy.ini` template, `mypy-ratchet.ini` and `check_test_integrity.py`

**Not confirmed by the owner:** DEC-1 to DEC-7 are the planner's assumptions. Round 1 was sent and not answered; `inputs/qa.md` holds the options. The owner confirms or corrects them before a PLAN is derived.

## Why

Skillery gives every project it scaffolds a gate for lint, layout and types, and does not pass that
gate itself. `make validate` runs no Ruff, formatter or type checker on the repository's own
Python, so nothing stops the gap from growing, and any refactoring could be undone unnoticed. On
2026-12-25 the 122 product files had 892 Ruff findings and about 1,700 strict type errors, the 191
test files had 1,175 Ruff findings, and the formatter would change 276 of the 313 files
(`inputs/measurements.md`). Two thirds of the product Python runs in other repositories.

It comes before the refactoring because each later EPIC needs a gate that keeps what it cleaned.

## Appetite

**MEDIUM**: one new capability, a gate on our own code, with its tests and documentation. No
refactoring.

## Kind

development

## Solution outline

1. The scaffold's Ruff, formatter and strict mypy settings run on `tools/`, `skills/` and `tests/`
   inside `make validate` (DEC-1, DEC-2).
2. All Python is reformatted once, in a pull request with nothing else in it (DEC-5).
3. Files that still fail are listed per rule in the settings files; every other file must be clean
   (DEC-3).
4. The integrity guard protects those settings files (DEC-4).
5. The living spec stops forbidding this, and the contributor pages say how a file leaves the list.

## Success measure

Measured with the pinned tools on the commit that closes the EPIC, against `inputs/measurements.md`:

| Measure | Baseline | At the close |
|---|---|---|
| Files the formatter would change | 276 of 313 | 0 |
| Files outside the lists with a Ruff or mypy finding | not gated | 0, and `make validate` fails on one |
| Files on the Ruff list | no list; 232 files have findings | at most 232 |

Must not be used to reach it: a rule switched off for the whole repository, a folder-wide or wildcard
exemption, a `noqa` or `type: ignore` added in bulk, or settings looser than the scaffold's.

## Demo

The owner adds a comparison with a magic value to a clean file and sees `make validate` name the
file, line and rule. They then add that file to the list without a decision id, and see the guard
refuse it.

## Key decisions

- **DEC-1** (assumed) Other projects are held to rules this repository breaks, and
  `harden-checks-and-tests` DEC-12 forbids checking our own code. Reverse that part of it: the
  checks run on skillery's own Python in `make validate`, and in CI as an advisory step. Because:
  local gates are the merge gate (ADR-0021), and the owner's seed asks for our own standard. So: the
  `quality-checks` spec changes in the PLAN's deltas.
- **DEC-2** (assumed) Not every house check pays for itself here yet. Ruff, the formatter and strict
  mypy block. Because: they cover almost all of the measured gap; the blocking Semgrep rules find
  only the 37 exception classes, and two packages have layers. So: Semgrep, import contracts and
  coverage stay out.
- **DEC-3** (assumed) Old findings must not block work, and new ones must. The ratchet is a list of
  failing files per rule: Ruff's `per-file-ignores` and mypy's per-module sections. Because: it is
  our published adoption method and needs no new script. So: a file leaves the list in the change
  that cleans it. Accepted gap: a listed file can gain findings of a rule it is listed for. Not: a
  stored count per file, which is a script to keep and changes in most pull requests.
- **DEC-4** (assumed) A list that anybody can extend is no ratchet. The settings-file part of
  `check_test_integrity.py` runs here; an added entry needs a decision id. Because: the whole guard
  would have stopped 9 of the last 14 commits, mostly for ordinary spec edits. So: the existing
  script gains a way to run that part alone; no second guard is written.
- **DEC-5** (assumed) Layout mixed with logic cannot be reviewed. Everything is reformatted once, alone in
  its pull request, after the pull requests open at that time have merged. Because: later refactoring diffs
  then show only logic. So: a check compares each file's syntax tree before and after.
- **DEC-6** (assumed) The seed is larger than one appetite. It becomes an initiative of four EPICs, in this
  order, each starting after the one above is archived:

  | EPIC | Appetite | Outcome |
  |---|---|---|
  | `own-code-gate` | MEDIUM | this EPIC |
  | `own-code-architecture` | SMALL | the architecture records describe skillery's tools and scripts and who runs each, beside the nine bundles they hold today |
  | `own-code-repository-tools` | LARGE | `tools/` and the tests meet the standard, area by area, behaviour unchanged |
  | `own-code-shipped-scripts` | LARGE | the scripts that run in other repositories meet it, behaviour pinned by tests first, load-bearing ones last, contracts on the ports that exist |

  Because: the gate protects what follows, the records name the boundaries, and the method is proven where a
  fault stays in this repository. So: issue 691 is EPICs 3 and 4. Issue 690 is a different need and stays
  its own issue, after EPIC 3. Not: an EPIC for contracts, since the code has eight interfaces, all in
  shipped scripts.
- **DEC-7** (assumed) The seed asks for BDD, and no test executes a feature file. The feature files stay
  documents, and a new scenario about code gets a test that names it. Because: many describe how agents
  behave, which a test runner cannot execute. So: no EPIC makes them executable.

## No-gos

- No refactoring, renaming, new layer, contract or added type annotation; those are the later EPICs.
- No change to what any script does, prints or returns, and no new dependency in a shipped script.
- No Semgrep, import contract or coverage gate on our own code.
- No full integrity guard on skillery.
- No change to the scaffold's rules or to a scaffolded project's gate.
- Nothing from issue 210, which waits for recorded failures, and nothing of the test-time cuts already in
  progress.

---

## What Changes

- `Makefile`: the new step inside `validate`; `.github/workflows/validate.yml`: the same, advisory.
- New root settings for Ruff and mypy, taken from the scaffold's templates; mypy pinned in
  `requirements-quality.txt`.
- `check_test_integrity.py`: a way to run its settings-file part alone.
- Python under `tools/`, `skills/` and `tests/`: layout only.
- `docs/modules/ROOT/pages/development/quality.adoc`, `CONTRIBUTING.md`, `CHANGELOG.md`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `quality-checks`: the requirement "The quality folder's tool tests run locally and skip in CI" no longer
  forbids the checks on skillery's own code; a requirement for the gate and its list is added.
- `test-integrity-guard`: the settings-file part can run alone.

## Impact

- The shipped scripts change in layout, so `make check-setup` in a scaffolded project reports them as
  different until that project upgrades. It gates nothing.
- Pull requests open during the reformatting would conflict; DEC-5 waits for them.
- For the PLAN's Risks: the settings must respect each script's lowest Python version (the roadmap package
  declares 3.10, the scaffold's settings used here target 3.11).
