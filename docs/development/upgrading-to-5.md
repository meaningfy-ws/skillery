# Upgrade a project to the 5.x setup

How to bring a project that `project-setup` scaffolded or maintained under 2.x, 3.x or 4.x to the
5.x setup. It has two tiers:

- **[Tier 1, minimal and necessary](#tier-1-minimal-and-necessary):** what makes the setup work and
  keeps the gates, `make check-setup` and CI from failing.
- **Tier 2, the [optional elements](#optional):** what brings the project to the full 5.x
  scaffold.

[The end state](#the-5x-end-state-element-by-element) says what each element brings. This page
covers product and library repositories. The upgrade of a doc-only repository to 5.0.0 is not
documented.

## Before you start

You need:

- a skillery checkout at `v5.0.0` or later (`<skillery>` below);
- `make`, `uv`, `curl`, Python 3.11 or later and network access;
- the current plugins:
  `claude plugin marketplace update meaningfy-skillery`, then
  `claude plugin update <bundle>@meaningfy-skillery` for each bundle you have;
- a feature branch in the project.

Find your starting line in `QUALITY_VERSION` in the `Makefile`. A project without that pin predates
3.15.0 or never adopted the shared checks. How to tell which version scaffolded it is not
documented: start at [2.x](#from-2x). Changes before 2.5.0 are not documented either.

## Tier 1: minimal and necessary

Start at your line and go on downwards: [2.x](#from-2x), then [3.x](#from-3x), then
[4.x](#from-4x), which every project finishes with. Skip a step whose "if" does not apply.

### The three breaking changes of 5.0.0

| Change | What breaks | Where you fix it |
|---|---|---|
| Architecture records; the page and ADRs (architecture decision records) move to `architecture/` | `make check-records` fails a `present` row or `planned` decision whose file is missing, and a page with no current reading once a row is `planned` or `present` | [4.x step 2](#from-4x) |
| Use case form | `make check-specs` now fails a badly formed use case file | [4.x step 6](#from-4x) |
| One roadmap page, `docs/development/roadmap.html` | `--format` is gone; `roadmap.md` is no longer written, and an older branch gets a modify/delete conflict on it | [4.x step 7](#from-4x) |

### From 2.x

1. **If `AGENTS.md` or `CLAUDE.md` is a symlink,** make both regular files: move the content into
   `AGENTS.md` and reduce `CLAUDE.md` to a pointer with the line `@AGENTS.md`.
   Passed when this exits 0:

   ```bash
   test ! -L AGENTS.md && test ! -L CLAUDE.md && grep -qx '@AGENTS.md' CLAUDE.md
   ```

2. **If `.claude/memory/epics/` exists,** move work in flight to `openspec/changes/` and kept
   requirements to `openspec/specs/`
   ([order of a modernisation](../../skills/project-setup/references/modernizing-existing-projects.md#2-plan-least-risk-first)).
   Passed when the folder is gone.
3. **Install from the `releases` branch.** Re-add a marketplace that points anywhere else:
   `/plugin marketplace remove meaningfy-skillery`,
   `/plugin marketplace add meaningfy-ws/skillery#releases`, then install `meaningfy-core`,
   `meaningfy-building` and `meaningfy-architecture`. The [retired second CLI](../environment/opencode-retired.md) has not been supported since 3.25.0.
   Passed when `/plugin` shows a 5.x release for each bundle.
4. Continue with [3.x](#from-3x).

### From 3.x

1. **If the project uses Poetry,** move it to uv: `uv_build` in `pyproject.toml`, PEP 735
   dependency groups and `uv.lock`. The exact migration steps are not documented. Passed when
   `make lock` and then `make install` succeed.
2. **If `.importlinter` names a module that no longer exists,** fix it: import-linter 2.16 refuses
   it. Give each `ignore_imports` entry a `DEC-n`, `D-n` or `ADR-n` comment on the line above.
   Passed when `make check-architecture` succeeds.
3. **If `AGENTS.md` is over 12,000 characters,** cut it. Passed when `make check-bindings` succeeds.
4. **If the project has files in `docs/navigator/`,** update them: `build-tier` is now
   `epic-delivery`; the phase `verify` is `accept` and the gate `validate` is `full-gates`; the
   phases `shape`, `plan` and `exploratory` are gone from delivery; a command gate only triggers, so
   make it a `check` gate if it must guard. The navigator needs Node 23.6 or later, and is loose by
   default since 4.1.0: name `"mode": "strict"` if you rely on refusals. Passed when
   `/navigator validate` reports no error.
5. Continue with [4.x](#from-4x).

### From 4.x

Every release up to 4.6.0 predates the records layout, so all of these projects move.

1. **See what is missing.** From the project root, with the archetype and tier flags you used before
   (the tier defaults to `standard`):

   ```bash
   bash <skillery>/skills/project-setup/scripts/scaffold.sh -p <package> -n "<project name>" --dry-run
   ```

   Passed when it lists `+ create` and `= keep` lines and prints your `CHECKS` and `ADVISORY` lists.
   Keep those two lines.
2. **Move the records.** Follow
   [Move an existing project](architecture-records.md#move-an-existing-project), which ends in
   [Switch on the checks](architecture-records.md#switch-on-the-checks). Steps 3 to 5 below add
   what those lists do not spell out; do them before their `make check-profile`.
   Passed when `make check-records` succeeds.
3. **Complete the `Makefile`, `pyproject.toml` and `.gitignore`,** which the re-run keeps as they
   were. From the [templates](../../skills/project-setup/assets/templates/root/):
   - the whole "Shared checks" block, if you lack it, and whatever a copied target calls;
   - the `install-lint` and `check-setup` targets;
   - the `lint` dependency group, and `linkml==1.12.1` in `dev`, then `make lock`;
   - `.quality/` and `build/` in `.gitignore`.

   Also copy `records-*.rq` and `tools.sha256` from `templates/quality/`, and
   `skills/assurance-profile/assets/setup-rubric.tsv`, over `scripts/quality/`.
   Passed when `make install` succeeds.
4. **Meet the config floors** of each check your tier enforces: `strict = True` in `mypy.ini`;
   `fail_under = 80` in `.coveragerc` and `--cov-fail-under=80` in the `Makefile`; from Standard, a
   `layers` contract in `.importlinter`. Passed when `make check-profile` succeeds.
5. **Give each `# type: ignore[<code>]` a reason,** written `  # -- <reason>`.
   Passed when `make check-semgrep` succeeds (at Script it only reports).
6. **Fix the use case files and name each change's kind.**
   - Write use cases in `architecture/use-cases/<name>/spec.md`, each with a `use-cases.csv` row,
     then run `make specs-project`. The form rules are under
     [Check the use case files](architecture-records.md#check-the-use-case-files). A spec that no
     row names stays in `openspec/specs/`.
   - Add `## Kind` to each open `openspec/changes/<id>/proposal.md`: `architecture`, `modelling`,
     `development` or `general`. In a scaffolded project `make check-fit` reads it (advisory at
     Standard, enforced at Critical).

   Passed when `make check-specs` succeeds.
7. **If the project has `openspec/roadmap.yaml`:**
   1. Update the skills and the `skillery-roadmap` generator together (see its
      [README](../../tools/roadmap/README.md)).
   2. Delete `docs/development/roadmap.md`, and stop passing `--format`.
   3. Remove any typed `branch` from an EPIC entry, and a yaml `appetite` that the proposal's
      `## Appetite` also states.
   4. On a branch cut before this that merges `develop` and conflicts on the old page:
      `git rm docs/development/roadmap.md`, then `git commit`.

   Passed when `skillery-roadmap --repo .` exits 0 and writes `roadmap.html`.
8. **If your LinkML model is in `model/`,** move it to `architecture/model/`, or set
   `MODEL_DIR=model` in the `Makefile`. Passed when `make check-models` succeeds.
9. **Bring the pins up:** `QUALITY_VERSION = v5.0.0` and `OPENSPEC_VERSION = 1.4.1` in the
   `Makefile`. Compare `AGENTS.md` with the
   [template](../../skills/project-setup/assets/templates/agentic/AGENTS.md.tmpl), then give it the
   line `<!-- meaningfy-template-version: 3.1.0 -->`. What changed between template versions is not
   documented. Passed when `make check-setup` is silent.
10. **Run the gates.** Name the gate and source files you changed in a commit message, on a line with
    a decision id such as `D-1`. Passed when `make check-all` succeeds and, on the pull request, the
    CI job `artefacts` is green.

## The 5.x end state, element by element

As a project scaffolded by 5.0.0 has it. **Value** is what the element brings; **Answers** is the
question it lets the team answer. "not documented" means no source states it.

### Necessary

| Element | Need | Value | Answers | In place when |
|---|---|---|---|---|
| No-`src/` layout, one top-level package per deployable unit | necessary | not documented | not documented | `test ! -d src` |
| `AGENTS.md`, a `CLAUDE.md` pointer, `make check-bindings` | necessary | one canonical instruction file | Is `AGENTS.md` within its budget and `CLAUDE.md` free of a GitNexus block? | `make check-bindings` |
| `quality-profile.toml`, `make check-profile` | necessary | the tier says which checks block, report or are off | Are the enforced checks and config floors in force? | `make check-profile` |
| `make check-all` | necessary | the full local gate, run in parallel | Do all the checks in `CHECKS` pass? | `make check-all` |
| `make lint` (Ruff) | necessary | one tool replaces black, isort, flake8 and pylint | Does the code pass the lint rules? | `make lint` |
| `make typecheck` (mypy) | necessary | not documented | Does the code type-check? | `make typecheck` |
| `make test` | necessary from Standard | tests with the 80 % coverage gate | Do all tests pass with enough coverage? | `make test` |
| `make check-features` | necessary from Standard | not documented | Is each feature scenario bound to a test? | `make check-features` |
| `make check-architecture` | necessary from Standard | a module no layer lists, or an unexplained ignored import, fails | Do imports follow the layers? | `make check-architecture` |
| `make check-semgrep` | necessary from Standard | catches patterns such as SPARQL built from strings or a suppression without a reason | Do code and tests pass the shared rules? | `make check-semgrep` |
| `make check-layout` | necessary from Standard | not documented | Is a file name banned, or a required file missing? | `make check-layout` |
| `make check-makefile` | necessary from Standard | not documented | Is the `Makefile` clean and are the required targets there? | `make check-makefile` |
| `openspec/`, `make validate-spine` | necessary from Standard | work is shaped and remembered in one place | Is the spine valid? | `make validate-spine` |
| Architecture page, ADRs and record tables in `architecture/`, `make check-records` | necessary from Standard | a bad row is rejected | Does every row pass the schema, and does every file a `present` row names exist? | `make check-records` |
| Reading of the architecture page, `make page-read` | necessary from Standard | records who read the page; it does not prove they did | Has a listed person read the page since the records changed? | `make check-records` |
| Use cases in `architecture/use-cases/`, `make check-specs` | necessary from Standard | use cases are written once and copied to `openspec/specs/` | Do the specs match the use cases, and are these well formed? | `make check-specs` |
| Model in `architecture/model/`, `make check-models` | necessary if you have a model | stale generated files fail | Are the generated model files what the schema gives? | `make check-models` |
| `make check-integrity` | necessary from Standard | a weakened test, scenario, contract or gate needs a decision id | Was anything weakened without a decision? | `make check-integrity` |
| CI job `artefacts` | necessary from Standard | the artefact checks run on every pull request | Do this pull request's artefacts pass? | green on the pull request |
| Version pins | necessary | one release for the shared checks | not documented | `make check-setup` reports no old pin |
| `make check-setup` | necessary for the done check | shows drift from the current scaffold; never gates | What has fallen behind the scaffold? | `make check-setup` |
| `docs/development/roadmap.html` | necessary if you have a roadmap | a row per EPIC, a column per wave, a chip per stage | Which stages are done, being built, ready or waiting? | `skillery-roadmap --repo .` |

`CHECKS` must pass. `ADVISORY` only reports. No CI workflow is written at Script.

| Tier | `CHECKS` | `ADVISORY` |
|---|---|---|
| Script | `lint typecheck check-bindings check-profile` | `check-semgrep test` |
| Standard | `lint typecheck check-architecture check-bindings check-semgrep check-layout check-makefile validate-spine check-records check-specs check-models test check-features check-integrity check-profile` | `check-port-contracts check-fit` |
| Critical | the Standard list plus `check-port-contracts check-fit` | none |

The `Makefile` also has `generate-models`, `records-rdf`, `specs-project`, `specs-absorb`,
`records-flip`, `install-checks` and `check-artefacts`, which the elements above use.

### Optional

None of these is needed to pass Tier 1.

| Element (how to add it) | Need | Value | Answers | In place when |
|---|---|---|---|---|
| `make check-port-contracts` (copy the target) | optional; necessary at Critical | not documented | Does each port have a shared contract suite? | `make check-port-contracts` |
| `make check-fit` (copy the target) | optional; necessary at Critical | a change of kind development keeps to its kind | Does it edit the architecture source? | `make check-fit` |
| Critical tier ([`assurance-profile`](../../skills/assurance-profile/SKILL.md)) | optional | port contracts and fit block; mutation is enforced for the tester | not documented | `make check-profile` |
| `make mutate-changed BASE=<ref> HEAD=<ref>` (copy the target, `tests/mutate_changed.py`, `tests/changed.py`) | optional | the tester reports each surviving mutant as killed, equivalent or open; in no gate | Which mutants survive on the changed lines? | the command runs |
| `make beartype-tests` (copy the target) | optional | not documented | Do the type hints hold at run time? | the command runs |
| More [records](architecture-records.md#1-find-the-records): stakeholders, nodes, contracts, risks, rules, use cases, screens | optional | the page shows them and queries cover them | not documented | `make check-records` |
| [Record queries](architecture-records.md#4-query-the-records), `make records-rdf` | optional | the records as Turtle, queried | Which decision does no driver shape, which contract no rule guard, which threat nothing mitigate? | `make records-rdf` |
| Derived import contracts (fill `package` and `depends_on`, then `make architecture-derive OVERWRITE=1`); once a component has a `package`, `check-architecture` requires it | optional | `.importlinter` is written from the components | not documented | `make check-architecture` |
| [Artefact registry](architecture-artefacts.md), `artefacts.csv` | optional | lists each artefact and what checks it | Who confirms each artefact, and what checks it? | `make check-artefacts` |
| Use case pages in the docs site (copy `docs/package.json`, both Antora playbooks, `docs/antora.yml`, `docs/stage_use_cases.py`, `.github/workflows/docs.yaml`; without `stage_use_cases.py` the build fails) | optional | one page per use case file | not documented | `make build-docs` |
| Current [`meaningfy` schema](../../skills/project-setup/assets/openspec-schema/meaningfy/) (copy over `openspec/schemas/meaningfy/`) | optional | proposals carry Kind, Success measure and Demo | not documented | `make validate-spine` |
| Light CI job `lint` (from [`ci.yaml.tmpl`](../../skills/project-setup/assets/templates/ci/ci.yaml.tmpl)) | optional | a lint in about a minute | Do the spec check, Ruff and bindings pass? | green on the pull request |
| `make check-setup RUBRIC=1` or `FAN=1` | optional | a sixteen-dimension [gap rubric](conformance-and-drift.md#2-report-drift-from-the-current-scaffold), or import fan figures | Where are the gaps? How coupled are the packages? | the command prints its lines |
| Test queue (`scaffold.sh --test-queue`) | optional | parallel test sessions do not collide | not documented | not documented |
| UI tool (`scaffold.sh --ui-tool`) | optional | records the tool and writes its config and target | not documented | not documented |

## What `make check-setup` does not detect

It reports missing scaffold files, old pins (`QUALITY_VERSION`, `OPENSPEC_VERSION`, the `AGENTS.md`
template version), changed copies in `scripts/quality/` and the lines of `check-profile`. It never
gates. It does **not** compare:

- `Makefile` targets and variables;
- your `CHECKS` and `ADVISORY` lists with the scaffold's (`check-profile` only flags an enforced
  check missing from `CHECKS`);
- the CI workflows;
- the content of any other file you already have, such as `pyproject.toml`, the Antora files or the
  OpenSpec schema.

So follow the lists above rather than waiting for a finding.

## Am I done?

| Check | Passed when | Need |
|---|---|---|
| `make check-all` | exit 0; put its result line in the pull request | necessary |
| `make check-setup` | no output | necessary |
| CI job `artefacts` | green on the pull request | necessary from Standard |
| `make build-docs` | exit 0, if the project has a docs site | necessary |
| `make check-setup RUBRIC=1` | you have rated each row | optional |
