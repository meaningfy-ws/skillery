# Upgrade a project to the 5.x setup

How to bring a project that `project-setup` scaffolded or maintained under 2.x, 3.x or 4.x to the
5.x setup. It has two tiers:

- **[Tier 1, minimal and necessary](#tier-1-minimal-and-necessary):** what makes the setup work and
  keeps the gates, `make check-setup` and CI from failing.
- **Tier 2, the [optional elements](#optional):** what brings the project to the full 5.x
  scaffold.

[The end state](#the-5x-end-state-element-by-element) says what each element brings. Tiers and the
end state are for product and library repositories; a doc-only repository follows
[its own steps](#doc-only-repositories).

## Before you start

You need:

- a skillery checkout at `v5.0.0` or later (`<skillery>` below);
- `make`, `uv`, `curl`, Python 3.11 or later and network access;
- the current plugins:
  `claude plugin marketplace update meaningfy-skillery`, then
  `claude plugin update <bundle>@meaningfy-skillery` for each bundle you have;
- a feature branch in the project.

### Find your starting line

`QUALITY_VERSION` in the `Makefile` names the release whose shared checks the project runs. Without
it, nothing in the project records which release scaffolded it, and `make check-setup` does not work
it out. These traces narrow it down:

| You find | The project was scaffolded |
|---|---|
| `CLAUDE.md` is a symlink to `AGENTS.md`, and there is no `openspec/` | before 2.3.0 |
| `AGENTS.md` is a symlink to `CLAUDE.md` | from 2.3.0, before 3.1.0 |
| dependencies are managed by Poetry | before 3.15.0 |
| no `QUALITY_VERSION` pin | before 3.15.0, or it never adopted the shared checks |
| `AGENTS.md` marked `meaningfy-template-version: 3.0.0` / `3.1.0` | before 3.22.0 / from 3.22.0 |
| no `OPENSPEC_VERSION` pin | before 3.23.0 |
| no `quality-profile.toml` | before 4.5.0 |

A trace that someone changed by hand since then misleads. If in doubt, start at [2.x](#from-2x).

**Before 2.5.0** (from the git history; there are no release tags for 2.0 to 2.2 or 2.4):
`project-setup` first shipped in 2.0.0. It kept the agent instructions in `AGENTS.md`, with
`CLAUDE.md` a link to it, and tracked work in `.claude/memory/epics/`, with no `openspec/`. By 2.3.0
the link pointed the other way, and a new project got `openspec/`, a security policy, a release
workflow and a deploy placeholder. A project scaffolded at 2.3.0 and one at 2.5.1 got the same files.
The 2.x steps below cover all of them.

## Tier 1: minimal and necessary

Start at your line and go on downwards: [2.x](#from-2x), then [3.x](#from-3x), then
[4.x](#from-4x), which every project finishes with. Skip a step whose "if" does not apply.

### The three breaking changes of 5.0.0

| Change | What breaks | Where you fix it |
|---|---|---|
| Architecture records; the page and ADRs (architecture decision records) move to `architecture/` | `make check-records` fails when a record says something exists and its file is missing, or when nobody listed has read the architecture page since the records changed | [4.x step 2](#from-4x) |
| Use case form | `make check-specs` now fails a badly formed use case | [4.x step 6](#from-4x) |
| One roadmap page, `docs/development/roadmap.html` | the `--format` option is gone, the Markdown roadmap is no longer written, and an older branch gets a merge conflict on it | [4.x step 7](#from-4x) |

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

1. **If the project uses Poetry,** move it to uv
   ([full instructions](../../skills/project-setup/references/config-files.md#migrating-an-existing-repos-pyprojecttoml)):
   1. move the dependency tables into `[project]` and `[dependency-groups]`;
   2. set `[build-system]` to `uv_build`, and add `[tool.uv.build-backend]` with `module-name` and
      `module-root = ""`;
   3. delete `[tool.poetry]` and `poetry.lock`, then run `uv lock`;
   4. switch your `Makefile`, CI and `Dockerfile` to uv, using the
      [templates](../../skills/project-setup/assets/templates/); running the scaffold again does not
      change files you already have.

   The same instructions move tool settings out of `pyproject.toml` and code out of `src/`.
   Passed when `make install` succeeds.
2. **If the layer rules in `.importlinter` name a module that no longer exists,** fix them; the check
   now refuses such a rule. Every import you allow as an exception needs a decision id (`DEC-n`,
   `D-n` or `ADR-n`) in a comment on the line above. Passed when `make check-architecture` succeeds.
3. **If `AGENTS.md` is over 12,000 characters,** cut it. Passed when `make check-bindings` succeeds.
4. **If the project has its own workflows in `docs/navigator/`,** update them: `build-tier` is now
   `epic-delivery`; the phase `verify` is `accept` and the gate `validate` is `full-gates`; delivery no
   longer has the phases `shape`, `plan` and `exploratory`; a command gate only triggers, so make it a
   `check` gate if it must block. The navigator needs Node 23.6 or later, and since 4.1.0 it only
   guides unless you set `"mode": "strict"`. Passed when `/navigator validate` reports no error.
5. Continue with [4.x](#from-4x).

### From 4.x

Every release up to 4.6.0 came before architecture records, so all of these projects move.

1. **See what is missing.** From the project root, with the archetype and tier flags you used before
   (the tier defaults to `standard`):

   ```bash
   bash <skillery>/skills/project-setup/scripts/scaffold.sh -p <package> -n "<project name>" --dry-run
   ```

   Passed when it lists what it would create and keep, and prints your `CHECKS` and `ADVISORY` lists.
   Keep those two lines.
2. **Move the records.** Follow
   [Move an existing project](../bundles/meaningfy-building/architecture-records.md#move-an-existing-project), which ends in
   [Switch on the checks](../bundles/meaningfy-building/architecture-records.md#switch-on-the-checks). Steps 3 to 5 below add
   what those lists do not spell out; do them before their `make check-profile`.
   Passed when `make check-records` succeeds.
3. **Complete the `Makefile`, `pyproject.toml` and `.gitignore`,** which running the scaffold again
   leaves as they were. From the [templates](../../skills/project-setup/assets/templates/root/):
   - the whole "Shared checks" block, if you lack it, and whatever a copied target calls;
   - the `install-lint` and `check-setup` targets;
   - the `lint` dependency group, and `linkml==1.12.1` in `dev`, then `make lock`;
   - `.quality/` and `build/` in `.gitignore`.

   Also copy into `scripts/quality/` the record queries (`records-*.rq`) and `tools.sha256` from
   `templates/quality/`, and `setup-rubric.tsv` from `skills/assurance-profile/assets/`.
   Passed when `make install` succeeds.
4. **Meet the minimum settings** your tier requires: strict type checking (`strict = True` in
   `mypy.ini`); at least 80 % test coverage (`fail_under = 80` in `.coveragerc` and
   `--cov-fail-under=80` in the `Makefile`); from Standard, a `layers` contract in `.importlinter`.
   Passed when `make check-profile` succeeds.
5. **Give a reason for each silenced type error,** written after it as `  # -- <reason>`.
   Passed when `make check-semgrep` succeeds (at Script it only reports).
6. **Fix the use cases and name each change's kind.**
   - Write use cases in `architecture/use-cases/<name>/spec.md`, list each in `use-cases.csv`, then
     run `make specs-project`. The form rules are under
     [Check the use case files](../bundles/meaningfy-building/architecture-records.md#check-the-use-case-files). A spec the table
     does not list stays in `openspec/specs/`.
   - Add `## Kind` to each open `openspec/changes/<id>/proposal.md`: `architecture`, `modelling`,
     `development` or `general`. `make check-fit` uses it to say whether a development change edits
     the architecture (it warns at Standard and blocks at Critical). `make lint` does not check it,
     although the 4.5.0 changelog entry can be read that way: that check belongs to skillery itself.

   Passed when `make check-specs` succeeds.
7. **If the project has `openspec/roadmap.yaml`:**
   1. Update the skills and the `skillery-roadmap` generator together (see its
      [README](../../tools/roadmap/README.md)).
   2. Delete `docs/development/roadmap.md`, and stop passing `--format`.
   3. Remove any `branch` typed in an EPIC entry, and an `appetite` there that the EPIC's proposal
      also states.
   4. On a branch cut before this that merges `develop` and conflicts on the old page:
      `git rm docs/development/roadmap.md`, then `git commit`.

   Passed when `skillery-roadmap --repo .` exits 0 and writes `roadmap.html`.
8. **If your domain model is in `model/`,** move it to `architecture/model/`, or set
   `MODEL_DIR=model` in the `Makefile`. Passed when `make check-models` succeeds.
9. **Bring the pins up:** `QUALITY_VERSION = v5.0.0` and `OPENSPEC_VERSION = 2.4.2` in the
   `Makefile`, then [move to OpenSpec 2.4.2](#move-to-openspec-242). Compare `AGENTS.md` with the
   [template](../../skills/project-setup/assets/templates/agentic/AGENTS.md.tmpl), then give it the
   line `<!-- meaningfy-template-version: 3.1.0 -->`
   ([what changed](#what-changed-in-the-agentsmd-template)). Passed when `make check-setup` is silent.
10. **Run the gates.** Changing a check or a test on purpose needs a decision on record: name the
    files you changed in a commit message, on a line with a decision id such as `D-1`. Passed when
    `make check-all` succeeds and, on the pull request, the CI job `artefacts` is green.

### Move to OpenSpec 2.4.2

1. **Raise the pin:** set `OPENSPEC_VERSION = 2.4.2` in the `Makefile`. OpenSpec 2.4.2 needs Node
   22.20 or later.
2. **Update the tool files:** run `npx @fission-ai/openspec@2.4.2 update`, then read `git status`.
   With no tool folder it changes nothing. With the OpenSpec skills in `.claude/skills/`, it moves
   them to `.agents/skills/` and leaves links behind. Add `.agents/` to `.gitignore` if you keep
   these generated files out of git. An `openspec archive` that aborts now exits 1, not 0.
3. **Use the new command names.** OpenSpec 2.0.0 removed the `/opsx:` commands. Replace them
   wherever your own instructions and documents name them:

   | Removed | Now |
   |---|---|
   | `/opsx:explore` | `/openspec-explore` |
   | `/opsx:propose` | `/openspec-propose` |
   | `/opsx:apply` | `/openspec-apply-change` |
   | `/opsx:archive` | `/openspec-archive-change` |
   | `/opsx:sync` | `/openspec-sync-specs` |

4. **Shorten long requirements.** Strict validation fails a requirement whose text, up to its
   first scenario, is over 500 characters. Check the specifications and the deltas of open changes.
   Split a long requirement without changing its rule, and keep `SHALL` or `MUST` on the first line
   of each part. If an open change modifies a requirement to which you add a scenario, add that
   scenario to its delta too. A specification written from a use case is changed in the use case,
   then with `make specs-project`.

Passed when `make validate-spine` succeeds.

### What changed in the `AGENTS.md` template

`make check-setup` compares only the version number in the file, so compare the text too.

| From → to | What changed |
|---|---|
| before 3.1.0 → 3.1.0 release | `AGENTS.md` became the main instruction file and `CLAUDE.md` a pointer to it (version line still 3.0.0) |
| version 3.0.0 → 3.1.0 (release 3.22.0) | much shorter: it points to the owning skills instead of repeating their rules, and adds who runs which check and when, and how to use the code index |
| 3.22.0 → 5.0.0 (version line stays 3.1.0) | the use cases are now the source of truth for requirements; second-CLI mentions dropped; lines for the assurance tier and UI tests; the model lives in `architecture/model/` |

## Doc-only repositories

A doc-only repository has no tier and no `quality-profile.toml`. On a pull request it checks the
specifications and the instruction files, and runs no `artefacts` job.

1. From the project root, run `scaffold.sh -p <package> -n "<project name>" -a doc-only --dry-run`,
   read the list, then run it again with `--skip-existing` instead of `--dry-run`. `-p` is required
   here too.
2. If your architecture page or ADRs are under `docs/modules/ROOT/pages/`, move your text into
   `architecture/` and delete the old pages.
3. If you have `openspec/roadmap.yaml`, do [4.x step 7](#from-4x).
4. Set `QUALITY_VERSION = v5.0.0` and `OPENSPEC_VERSION = 2.4.2` in the `Makefile`,
   [move to OpenSpec 2.4.2](#move-to-openspec-242), and bring `AGENTS.md` up to the template.
5. Passed when `make check-bindings`, `make validate-spine`, `make check-specs` and
   `make build-docs` each succeed.

**Do not use `make check-all` or `make check-setup` as the done check here.** In 5.0.0 a doc-only
project's `make check-all` asks for code checks that the project does not have, and
`make check-setup` reports code files as missing. Both are faults in the scaffold, not in your
project.

## The 5.x end state, element by element

As a project scaffolded by 5.0.0 has it. **Value** is what the element does for the project;
**Answers** is the question it lets the team answer.

### Necessary

| Element | Need | Value | Answers | In place when |
|---|---|---|---|---|
| Code in top-level packages, no `src/` folder | necessary | every standard command finds the code where it expects it | Is the code where the checks look for it? | `test ! -d src` |
| `AGENTS.md`, a `CLAUDE.md` pointer | necessary | agents read one set of instructions, kept short | Are the instructions in one place and within their size limit? | `make check-bindings` |
| Quality profile (`quality-profile.toml`) | necessary | the chosen tier says which checks block, which only report and which are off | Is the project really enforcing what its tier promises? | `make check-profile` |
| Full local gate | necessary | one command runs every required check before a pull request | Is this work ready to hand over? | `make check-all` |
| Lint | necessary | common mistakes and style breaks fail early | Is the code clean? | `make lint` |
| Type check | necessary | a value used as the wrong type fails before the code runs | Do the types hold together? | `make typecheck` |
| Tests with coverage | necessary from Standard | a failing test, or less than 80 % coverage, blocks | Does it work, and is enough of it tested? | `make test` |
| Feature scenarios check | necessary from Standard | a behaviour scenario that nothing actually tests fails | Is every described behaviour tested? | `make check-features` |
| Layering check | necessary from Standard | code that reaches into a layer it should not fails | Is the design still respected? | `make check-architecture` |
| Shared code rules | necessary from Standard | known risky patterns, and silenced warnings without a reason, fail | Has a known bad habit crept in? | `make check-semgrep` |
| File layout check | necessary from Standard | catch-all files such as `utils.py` or `helpers.py`, and missing basic files, fail | Is the project still easy to find your way in? | `make check-layout` |
| `Makefile` check | necessary from Standard | a missing standard command, or an overgrown one, fails | Does this project offer the same commands as the others? | `make check-makefile` |
| Specifications (`openspec/`) | necessary from Standard | work is shaped and remembered in one place; a malformed specification fails | Is the written plan usable? | `make validate-spine` |
| Architecture page, decisions and records | necessary from Standard | a wrong record, or one that claims something that is not there, fails | Does the architecture description match what exists? | `make check-records` |
| Reading of the architecture page | necessary from Standard | records who read the page; it cannot prove they did | Has someone listed read it since it last changed? | `make page-read`, then `make check-records` |
| Use cases | necessary from Standard | requirements are written once; a badly formed use case, or a specification that drifted from it, fails | Do the specifications still say what the use cases say? | `make check-specs` |
| Domain model | necessary if you have a model | files generated from the model that are out of date fail | Does the code's model match the agreed one? | `make check-models` |
| Integrity check | necessary from Standard | weakening a test or a check needs a recorded decision | Did anyone quietly lower the bar? | `make check-integrity` |
| CI job `artefacts` | necessary from Standard | the architecture and record checks run on every pull request | Can this pull request be merged? | green on the pull request |
| Version pins | necessary | the project runs a known release of the shared checks until you raise it | Which release are we on, and are we behind? | `make check-setup` reports no old pin |
| Drift report | necessary for the done check | lists what has fallen behind the current scaffold; never blocks | What still differs from a new project? | `make check-setup` |
| Roadmap page | necessary if you have a roadmap | one page with every EPIC, its wave and its stages | What is done, in progress, ready or waiting? | `skillery-roadmap --repo .` |

`CHECKS` in the `Makefile` must pass; `ADVISORY` only reports. No CI is set up at Script.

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
| Port contract check (copy the `check-port-contracts` target) | optional; necessary at Critical | a connection to the outside world whose stand-in and real version are not held to the same tests fails | Can we trust the stand-ins our tests use? | `make check-port-contracts` |
| Kind-of-change check (copy the `check-fit` target) | optional; necessary at Critical | a development change that also edits the architecture is flagged | Did a routine change alter the design? | `make check-fit` |
| Critical tier ([`assurance-profile`](../../skills/assurance-profile/SKILL.md)) | optional | the two checks above block, and surviving mutants must be dealt with | Is this held to the standard a critical system needs? | `make check-profile` |
| Mutation testing (copy the `mutate-changed` target and its test helpers) | optional | shows changed lines that can be broken without any test noticing; blocks nothing | Would the tests catch a mistake here? | `make mutate-changed BASE=<ref> HEAD=<ref>` runs |
| Run-time type checks (copy the `beartype-tests` target) | optional | a test that passes a value of the wrong type fails | Are the declared types true when the code runs? | `make beartype-tests` runs |
| More [records](../bundles/meaningfy-building/architecture-records.md#1-find-the-records): stakeholders, nodes, contracts, risks, rules, use cases, screens | optional | the architecture page shows them, and wrong entries fail | Who cares, where does it run, what is at risk? | `make check-records` |
| [Record queries](../bundles/meaningfy-building/architecture-records.md#4-query-the-records) | optional | finds gaps across the records | Which decision answers no need, which contract has no rule guarding it, which threat has no defence? | `make records-rdf` |
| Layer rules generated from the component list (list each component's package and dependencies, then `make architecture-derive OVERWRITE=1`) | optional; once a component is listed with a package, the layering check requires it | the layering rules follow the design and are never maintained twice | Do the enforced rules still match the design? | `make check-architecture` |
| [Artefact registry](architecture-artefacts.md) | optional | one list of the architecture documents and what checks each | Who confirms each one, and what checks it? | `make check-artefacts` |
| Use case pages on the docs site (copy the docs and docs-workflow [templates](../../skills/project-setup/assets/templates/); copy all of them, or the site build fails) | optional | one readable page per use case | What can the system do, for readers outside the code? | `make build-docs` |
| Current [proposal templates](../../skills/project-setup/assets/openspec-schema/meaningfy/) (copy over `openspec/schemas/meaningfy/`) | optional | new proposals ask for the kind of change, the success measure and the demo | Why this change, and how will we know it worked? | `make validate-spine` |
| Light CI job `lint` (from the [CI template](../../skills/project-setup/assets/templates/ci/ci.yaml.tmpl)) | optional | about a minute of checks on every pull request | Is anything obviously broken? | green on the pull request |
| Gap rubric or coupling figures | optional | a sixteen-point [rating of the setup](../bundles/meaningfy-building/conformance-and-drift.md#2-report-drift-from-the-current-scaffold), or how much the packages depend on each other | Where are the gaps, and where is the code tangled? | `make check-setup RUBRIC=1` or `FAN=1` prints them |
| Test queue (`scaffold.sh --test-queue`) | optional | several test runs on one machine wait their turn instead of colliding, and unreliable tests are kept out of parallel runs | Can parallel work be tested without false failures? | `make test` |
| UI testing tool (`scaffold.sh --ui-tool`) | optional | the project is set up for tests that drive the user interface | Does the interface still work for a user? | `make test-e2e` |

## What `make check-setup` does not detect

It reports missing scaffold files, old pins, locally changed shared checks and a tier that is not
being enforced. It never blocks. It does **not** compare:

- the commands in your `Makefile`;
- which checks you have listed as blocking or advisory, beyond an enforced check you left out;
- your CI workflows;
- the content of other files you already have, such as `pyproject.toml`, the docs site settings or
  the proposal templates.

So follow the lists above rather than waiting for a finding.

## Am I done?

| Check | Passed when | Need |
|---|---|---|
| `make check-all` | it succeeds; put its result line in the pull request | necessary |
| `make check-setup` | no output | necessary |
| CI job `artefacts` | green on the pull request | necessary from Standard |
| `make build-docs` | it succeeds, if the project has a docs site | necessary |
| `make check-setup RUBRIC=1` | you have rated each point | optional |
