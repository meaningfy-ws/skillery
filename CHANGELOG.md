# Changelog

All notable changes to the Meaningfy Skillery catalogue are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/), and the
catalogue version is the root [`VERSION`](VERSION) file (`make bundles` writes it into
`.claude-plugin/marketplace.json`, `package.json` and the
`QUALITY_VERSION` line of `project-setup`'s `Makefile.tmpl`). The version
of record for a release is the git tag `vX.Y.Z`.

Versions at or below `2.4.0` predate this changelog; see the git history and the
`v2.3.0` tag for earlier detail.

## [Unreleased]

### Changed

- **The default branch on GitHub is now `main`, the last release, instead of `develop`.** Claude Desktop, and a
  marketplace added without a branch, get released work only. `#releases` stays the recommended source in Claude
  Code. If you added the marketplace without a branch, your next update moves you to `main`; at `#develop` you stay
  until you add it again: [Setup, *Update*](docs/modules/ROOT/pages/environment/setup.adoc#4-update).

## [6.0.1] - 2026-12-30

### Fixed

- Claude showed the warning "Plugin description must be at most 500 characters." for `meaningfy-core` when it synced
  the marketplace. The description is now 436 characters long. The skills and agents are those of 6.0.0, and you need
  to do nothing beyond the normal update.
- For contributors: `make lint` in this repository now fails when a plugin description is over 500 characters.

## [6.0.0] - 2026-12-30

This release removes four bundles, for sales, consulting, contracts and a personal vault. The other five stay, with
the same names. It also makes one check of a project stricter.

**Action needed**

- **If you have `meaningfy-sales`, `meaningfy-consulting`, `meaningfy-legal` or `vault-assistant`:** after the update
  the plugin shows as `failed to load`, because skillery no longer ships it. Its page, linked under *Removed*, says
  what to do. Your other plugins are not affected. Stop a scheduled sales run or morning note before you update:
  it fails while the plugin is away.
- **To stay on 5.6.0**, add the marketplace again at `#v5.6.0`, as those pages show. This holds back all your
  skillery plugins. Claude Desktop cannot choose a version.
- **The notice in 5.6.0 about old settings files is withdrawn.** 6.0.0 still reads `development-style.toml` and
  `quality-profile.toml` while there is no `skillery-conf.toml`; no date is set for the end. The move is recommended,
  not required.

*To bring an existing project up to this release*

Updating the plugins changes no file of your projects. A project that has not done the steps of 5.6.0 does them
first, with the files of this release and without its step 3 if you do not want to move. Then, in one pull request:

1. Replace the `*.py` files of `scripts/quality/` with the newer ones in `project-setup`'s
   `assets/templates/quality/`. Four changed since 5.6.0: `check_profile.py`, `check_setup.py`,
   `check_test_integrity.py` and `skillery_conf.py`. In a commit message, name each changed file with a decision id, for example
   `DEC-4: scripts/quality/check_profile.py`, or `make check-integrity` reports it.
2. In the `Makefile`, take the `check-integrity` recipe from the new template and set `QUALITY_VERSION` to
   `v6.0.0`.
3. Run `make check-profile`. If it names an override without a decision id, write one: see *Changed*.
4. Optional, if the project still has `development-style.toml` or `quality-profile.toml`: in a second pull request,
   run `python3 scripts/quality/skillery_conf.py move`
   ([details](skills/project-setup/references/modernizing-existing-projects.md#moving-to-skillery-conftoml)).

A documentation-only project has no `check-integrity` and no `check-profile`. It replaces the `*.py` files it has,
sets `QUALITY_VERSION` and runs `make check-style`.

### Changed

- For contributors to skillery: one change is one pull request. Only a change that breaks something for installed
  users, or a new skill or agent, also needs a note of at most two pages, in the same pull request; the EPIC method
  is for work that does not fit in one. Changed behaviour is tried in a real session before the merge, because
  Claude Desktop reads `develop` ([the change path](docs/modules/ROOT/pages/development/index.adoc#3-lifecycle-skills)).
- `epic-planning`, `epic-delivery`: if a repository's `AGENTS.md` has a *Change path*, it says which work needs an
  EPIC, not only for a bug fix. Without one, nothing changes.
- **BREAKING:** `project-setup`, `assurance-profile`: `make check-profile` accepts only a decision id (`DEC-n`,
  `D-n` or `ADR-n`) when an override lowers a check. Before, any text passed, such as `decision = "yes"`. It checks
  the form of the id, not that the decision exists.
  - *To migrate:* once a project takes the newer `scripts/quality/`, `make check-profile`, and so `make check-all`,
    fails with `skillery-conf.toml:3: layers: lowered without a decision id (DEC-n, D-n or ADR-n)` for each such
    override. Record the decision where the project keeps its decisions, and write its id in `decision`.
  - `check_profile.py` now needs `check_test_integrity.py` beside it: take the files of `scripts/quality/` together.
- `project-setup`: the old settings files `development-style.toml` and `quality-profile.toml` are still read. This
  withdraws the notice in 5.6.0 that they stop the checks from 6.0.0.

### Fixed

- `project-setup`: the steps that bring an existing project the newer `scripts/quality/` no longer add the sample
  code, pages and workflows of a new project, which made `make check-architecture` fail. The scaffold now only lists
  the missing files, and you copy those of `scripts/quality/`. The message for a missing `development-styles.tsv`
  names the file to copy, and the scaffold's note on the old settings files calls the move optional.
- `project-setup`: when every setting is its default, `skillery_conf.py move` now says that it writes no
  `skillery-conf.toml`, and why. Before, it only said that it deleted the old files.
- `epic-planning`, `clarity-gate`: in a project with architecture tables, a plan now names each component and
  interface the change adds, changes or removes, with its row in `components.csv` or `contracts.csv` or what writes
  that row, and the clarity gate looks for one left out. Before, planning was not told to, and a system could be
  approved with empty tables. In a `development` change the plan names an architecture change that writes the rows,
  because `make check-fit` keeps the tables out of it; you open that change.
- `spec-stewardship`: closing a change no longer brings back older wording of a rule. When two open changes edit
  the same requirement, OpenSpec archives the second one without a word and undoes the first. Now the closing stops
  before the archive and names the requirement; update the change to the new wording, then close it. The check, a
  script of `epic-delivery`, reads the Git history, needs nothing new in a project, and can also stop a change that replaces the newer
  wording on purpose: you confirm that one. It does not see every case, for example some squashed or rebased changes.
- `project-setup`: in `make check-integrity`, the shell no longer reads the value of `BASE`. `BASE='"--settings"'`, with quotes inside the value, compared only `ruff.toml` and `mypy.ini`, and passed on a
  branch that had removed tests. An existing project gets this when it copies the `check-integrity` target from the
  new `Makefile`.
- `epic-delivery`: the last start of the day of the roadmap lead now does its work. Before, its session was told that
  the limit was reached and stopped, so with the default limit of three, or a higher one, only two starts a day did
  work, and with a limit of one none when the session was told that limit. Two starts at the same moment can no longer pass the limit together. Nothing to set up again: the installed automations and start
  scripts use the new version after the plugin update.

### Removed

- **BREAKING:** the bundle `meaningfy-legal`, with the skill `contract-practice`, the agent `lawyer`, the mod
  `lawyer-refusals` and navigator's built-in contract workflow; they live in the contract repository now. Uninstall
  the plugin, and complete a contract workflow file that extends the built-in one. The mod also stopped an agent
  named `lawyer` of your own repository from sending, signing and registering: add your own hook for that
  ([what to do](docs/modules/ROOT/pages/bundles/meaningfy-legal/index.adoc)). The optional dependency Overleaf,
  which only the lawyer used, is no longer listed, and `test-strategy` no longer lists the contract checks CHK-92,
  CHK-93 and CHK-160.
- **BREAKING:** the bundle `vault-assistant`, with its nine skills: `vault-setup`, `vault-conventions`,
  `vault-project`, `vault-resume`, `vault-capture`, `vault-promote`, `vault-tidy`, `vault-planning` and
  `vault-daily`. They live in the plugin `vaultsmith`, whose repository is private. First check that you
  have access to it and to a repository of note kinds. Then, before you switch, rename `08 How to` to `How to` and `00 Inbox` to `Inbox` in your vault, both, or the rulebook does not find your rules;
  without access to `vaultsmith`, stay on 5.6.0 or go on without the skills
  ([what to do](docs/modules/ROOT/pages/bundles/vault-assistant/index.adoc)). No note is changed
  and the rule skills go on working, but the check of `vaultsmith` is stricter and can refuse an old note until you
  correct it. Skillery no longer lists the dependency `obsidian-skills`; keep that plugin if you switch.
  `vaultsmith` is an optional dependency, and
  `test-strategy` no longer lists the vault checks CHK-99, CHK-100, CHK-106, CHK-107 and CHK-144.
- **BREAKING:** the bundles `meaningfy-sales` (`proposal-writing`, `estimation`, `sales-pipeline-custody`,
  `sales-accounts`, `sales-qualification`, `sales-conversations`, `sales-operations`, and the agents
  `proposal-writer` and `sales-agent`) and `meaningfy-consulting` (`semantic-consulting-coach`,
  `decision-package`), with navigator's built-in workflow `sales`. Both plugins live, under the same names, in the
  marketplace `vaultsmith` from its release 0.4.0; its repository is private. To switch, stop a scheduled sales
  run, check that `vaultsmith` offers both plugins, then uninstall the old ones and install the new ones; without
  access, stay on 5.6.0 or go on without them. A navigator file that says `"extends": "sales"` is skipped until you
  make it complete
  ([what to do](docs/modules/ROOT/pages/bundles/meaningfy-sales/index.adoc)). The remaining skills that send you to a
  moved skill say once that it is not installed and go on. The external sales and strategy skills stay listed.

## [5.6.0] - 2026-12-30

This release adds a skill that classifies the classes of a model, puts a project's settings in one file and runs
the catalogue on two models. No skill, agent or bundle was removed or renamed.

**Action needed**

Updating the plugins changes no file of your projects. Three things to know:

- **Costs:** leading and reviewing agents now run on Opus and lookups on Sonnet, each a larger model than before.
  Shaping and planning move from Fable to Opus. See *Changed*.
- **A private repository made with `project-setup`** takes its tests off GitHub Actions: step 5 below.
- **`vault-assistant` is deprecated, but keep using it:** its successor cannot replace it yet.

*To bring an existing project up to this release*

Take the steps when it suits you, step 3 before 6.0.0. Until step 1 is done, `make check-setup` reports the
scripts that differ. The section
[*Moving to `skillery-conf.toml`*](skills/project-setup/references/modernizing-existing-projects.md#moving-to-skillery-conftoml)
gives the details of steps 1 and 3.

1. In one pull request, bring in the newer files of `scripts/quality/`, all together, `skillery_conf.py` and
   `semgrep.lock` included, and set `QUALITY_VERSION` to `v5.6.0`. `make check-integrity` reports "gate config
   changed" for each file until a commit message names the file with a decision id.
2. Take from the template's `Makefile` the `SEMGREP` line and the `quality-tools` and `check-integrity` recipes,
   after you compare them with your own changes.
3. In a second pull request, run `python3 scripts/quality/skillery_conf.py move`.
4. Replace `LICENSE` with the new template's, and put `Copyright <year> Meaningfy.` in the licence section of the
   `README.md`.
5. In a private repository, follow *CI of a private repository* on the same page. Before the merge, the owner
   removes each required check that will no longer run, because a missing one blocks every merge.

### Added

- The skill `concept-classification`, in `meaningfy-architecture`: for each class of a LinkML model it suggests what
  kind of thing the class is under D3 (for DOLCE), UFO/OntoUML, gist, REA or OntoClean, and marks how far to trust
  the suggestion; a person decides. The marks are not calibrated, and no expert has checked the four frameworks
  other than D3. `conceptual-modelling` and the agent `conceptual-modeller` now offer it. It is under GPL-3.0,
  because it includes D3 ([what it needs and costs](docs/modules/ROOT/pages/bundles/meaningfy-architecture/index.adoc)).
- `lint_skills` in `tools/repo_lint/skills.py` (#690): another repository runs skillery's skill checks on its own
  skills folder, from a release it pins. The page `callable-skill-lint.adoc` gives the arguments, the result and
  what it does not cover.
- The page `standing-bot.adoc` (#1199): how to make an installed agent a standing bot in Orca, with `ops-watch`
  as the example. `orca-bot-new-project.adoc` links to it and keeps what is specific to delivery.

### Changed

- The catalogue uses two models, Opus and Sonnet; nothing in it chooses Fable or Haiku any more (rule P-0022, which
  replaces P-0021). Shaping and planning (`epic-planner`) run on Opus, lookups (the role `explorer`) on Sonnet.
  The new `concept-classification` asks `sonnet` by default and `opus` for the second look; `--model` and
  `--second-look-model` name another. The pinned Sonnet is `claude-sonnet-5-6`. The schemas still accept all four
  names, so no other repository has to change.
- **Reviews and lead sessions now cost more:** these agents now run on Opus instead of Sonnet. They are the seven that
  lead a session (`team-lead`, `release-manager`, `system-architect`, `conceptual-modeller`, `devops-engineer`,
  `technical-writer`, `lawyer`), the reviewers (`code-reviewer`, `infra-reviewer`, `verifier`, `adversarial-reader`)
  and the opponents of a plan (`plan-attacker`, `gate-runner`). A review that joins several lenses ran on Opus before.
  The default of `lead-automation.py --model` is now `claude-opus-5-6`; an automation you have already created keeps
  its model. Lookups move from Haiku to Sonnet. Builders, `ops-watch`, `proposal-writer` and `sales-agent` stay on
  Sonnet.
  In a session that itself runs on Sonnet, all of these agents still start by name. But the navigator refuses a
  `general-purpose` helper that is asked for Opus, which now includes one for a single review lens: use
  `code-reviewer` by name, or run the session on Opus.
- One file states which model does what: `role-inventory.json`, shown on the page
  [Agent roles](docs/modules/ROOT/pages/development/agent-roles.adoc). Skills, workflows, templates and pages name the
  role instead, and a phase of a default workflow no longer carries `model`. `make bundles` writes the copies that an
  agent file or a script needs; the lint check `model_named_once`, in place of `workflow_phase_model`, finds a model
  named anywhere else.
- `project-setup`: the settings of a scaffolded repository are in one file, `skillery-conf.toml`, which replaces
  `development-style.toml` and `quality-profile.toml`. An absent key means its default, and the scaffold writes the
  file only for what differs from a default.
  - *An existing repository need not move now:* the old files are read through every 5.x release. From 6.0.0 an
    old file without the new one stops the checks, so move before you take 6.0.0.
  - *To move*, follow steps 1 and 3 above, in two pull requests. Three of the newer scripts need the new
    `skillery_conf.py`, so take them all together. `move` writes the new file, deletes the old ones and names each
    comment it leaves out and each line of `AGENTS.md` to correct. When every setting is a default, it writes no
    new file: that is correct.
  - *With the newer scripts*, `make check-profile` and `make check-style` also compare `AGENTS.md` with the settings.
    They report a tier or style there that differs from the settings, a missing tier line when the tier is not the
    default of the style, and a missing style line when the style is not `engineered`: correct or add the line.
  - *A re-run of `scaffold.sh`* now stops with exit code 2, and writes nothing, where it wrote a wrong default before:
    when the settings file is lost and `AGENTS.md` or `--assurance` names another value than the default, or when the
    settings file lacks a line the run needs. The message says what to do.
- `project-setup`: the scaffolded `LICENSE` is now the official Apache 2.0 text, word for word; the earlier template
  altered it. The copyright line moved to the licence section of the scaffolded `README.md`. A scaffold run with
  `--skip-existing` keeps an existing `LICENSE`, so an existing project replaces it by hand
  and puts `Copyright <year> Meaningfy.` in the licence section of its `README.md`.
- `project-setup`: a private repository runs no tests or other heavy jobs on GitHub Actions, only deployments,
  with `terraform plan` on pull requests, and a quick lint; the full gates run locally before a merge. This is a hard rule, stated in
  `references/ci-and-infra.md`; public repositories are outside it. `scaffold.sh` now writes the CI of a private
  repository, without the job `artefacts`; a public repository passes the new `--public` to keep that job, also on a
  re-run with `--force`, which otherwise removes it. An existing private project
  deletes the job `artefacts` and every test job from its workflows, following *CI of a private repository* in
  `references/modernizing-existing-projects.md`. The other skills that put tests on CI now point to the rule.
- `rulebook`, `rule-learner`, `rule-steward`, `meaningfy-voice` and `skill-orchestration`: when a vault skill they
  need is not installed, they say so and offer to install the bundle `vault-assistant`. `epic-planning` no longer
  cites `vault-conventions`.
- `conceptual-modelling` (#386): in a UML model, a class is linked to a controlled list by a dependency with the
  property as its target role name, not by an attribute typed by the enumeration, as in the SEMIC style guide. An attribute typed
  `Code` or `skos:Concept` stays for a list the model leaves open on purpose.
- Skillery's licence is Apache 2.0 everywhere: `LICENSE` held the GPL-3.0 text and `package.json` said MIT. A skill
  with its own `LICENSE.txt` stays under that licence.

### Deprecated

- The bundle `vault-assistant`: keep using it for now and do not switch yet. The plugin `vaultsmith`, whose
  repository is private, is to replace it, but cannot do so yet: besides the plugin it needs its `vault` command and
  a source of note kinds. The bundle leaves in a major version, once the switch works
  ([details](docs/modules/ROOT/pages/bundles/vault-assistant/index.adoc)).
- The bundle `meaningfy-legal`: its skill `contract-practice` and its agent `lawyer` live in the contract repository
  `meaningfy-ws/legal-agreements`, which is private, and the bundle leaves in the next major version. Until then it
  goes on working as it is. If you work on contracts in that repository, you need nothing from the bundle and
  can switch it off; everybody else has nothing to do until the major version
  ([details](docs/modules/ROOT/pages/bundles/meaningfy-legal/index.adoc)).

### Fixed

- `epic-planning`, `epic-delivery` (#1168): in a repository whose development style is `low-code`, both
  say that the EPIC method does not apply and follow `development-style`, which gives a change on the platform to
  `platform-realisation`. To keep the EPIC method in such a repository, record the owner's decision in its
  `AGENTS.md`. `development-style`: the decision of a `harden` names the parts and the checks it adds; any other
  change needs only the change cycle and the end-to-end checks.
- `project-setup` (#1097): `make quality-tools` installs Semgrep and everything it needs from the new
  `scripts/quality/semgrep.lock`, wheels only, and stops on a wrong hash or when the file does not hold
  `SEMGREP_VERSION`. Not on an Intel Mac: Semgrep publishes no wheel for it. An existing project
  gets this with steps 1 and 2 above.
- `project-setup`: `make check-semgrep` applies the rules that include or exclude `tests/` also before
  `git init`. Outside git it failed on the scaffold's own `tests/changed.py` and `tests/mutate_changed.py`,
  and the rules for tests checked nothing. A project in git is not affected.
- `quality.adoc` (#1096) says that projects rely on skillery's version tags, which can no longer be moved or
  deleted, and that `make quality-fetch` compares no checksum. `releasing.adoc` says how to create the GitHub
  Release by hand when `releases.yml` stops after it pushed the tag.
- `project-setup` (#1151): `make check-integrity` refuses a `BASE` that holds an option. `BASE=--settings`
  compared only `ruff.toml` and `mypy.ini`, and passed on a branch that had removed tests. An existing project
  gets this with step 2 above.
- Roadmap lead for another project (#684): the page `orca-bot-new-project.adoc` says that the Orca repo setup
  command is `make install`, not skillery's own `make worktree-setup`, and the help of
  `lead-automation.py --repo-path` no longer says that the checkout is skillery's. The page installs
  `skillery-roadmap` with `uv pip install`, as the `.venv` that `make install` creates has no `pip`, and says to
  repeat it after each `make install`, which removes the package.
- `project-setup` (#1076): `check_test_integrity.py` reports a new or changed `.ruff.toml`, which Ruff reads
  before `ruff.toml`; finds untracked files also when it runs from a subfolder; takes no decision line from a
  file that is a link or stands under a linked folder (a linked `openspec/` too); and no longer ends with a
  traceback on a folder named `design.md`. An existing project gets this with step 1 above.
- `project-setup` (#1119): `check_test_integrity.py` no longer excuses a skip whose comment names `skipif` and
  `which(`, and sees that a test has no cases also under a bare `@parametrize`. An existing project gets
  this with step 1 above.
- `rulebook` (#1119): `rules.py` refuses a rule field that holds a line break, which wrote a broken note, and ends
  with one line and exit 3, not a traceback and exit 1, on a file it cannot read, an answer or saved file that
  is no observations response, or a Langfuse address that is no URL.
- `epic-delivery` (#1119): `lead-precheck.py` refuses a `--base` that is an option, which could make git run a
  command, and sees a dirty worktree whose path holds a form feed or a line separator. A claim with a pid too large
  for the system no longer ends the run: its holder is dead. `lead-automation.py` refuses a line break in `--save-as`.
- `meaningfy-git-workflow` (#1119): `worktree_claim.py` answers without a traceback on a claim it cannot decode
  (held), a pid too large for the system (a dead holder), a lock it cannot open (exit 2) and a pid variable such
  as `²` (no pid).
- `project-setup` (#1191): a re-run of `scaffold.sh` without `-a` uses the archetype recorded in the settings, so a
  library no longer gets a product's files; a given `-a` still wins, and an unknown recorded archetype stops the run.
  The warning about the `CHECKS` and `ADVISORY` of a `Makefile` now follows the recorded `[[override]]` tables.
- The living spec `test-integrity-guard` (#757) names the findings the guard gained since the spec was archived;
  no behaviour changes.

## [5.5.2] - 2026-12-27

This patch tells agents how to wait for a long command, a GitHub check or a starting server, so that they stop
trying sleep loops. The scripts that `project-setup` gives to a project have not changed since 5.5.0. A project
that has followed the upgrade steps of the
[5.5.0 release](https://github.com/meaningfy-ws/skillery/releases/tag/v5.5.0), as corrected on 2026-12-27 (all 15
scripts, not three), only sets `QUALITY_VERSION` to `v5.5.2`; any other follows those steps first.

### Changed

- Waiting without loops (#1154): every session and every subagent gets one line at its start that says how to
  wait (`rules-first`). When `no-poll-loops` refuses a sleep loop, its message now says what to do
  instead: for a job, run it once in the background; for GitHub or a starting server, the command to use. It refuses the same commands as before.
  `guardrails` tells an agent with nothing else to do to end its turn, because the notice of the background job
  wakes it. `epic-delivery` names the command that waits for a required check before a merge.

## [5.5.1] - 2026-12-27

This patch makes each decision question an agent asks you answerable on its own, and corrects the upgrade
steps of 5.5.0. No shipped script changed since 5.5.0. An existing project follows the steps of 5.5.0 below, as
corrected, and sets `QUALITY_VERSION` to `v5.5.1`; one that has done them all changes only that line.

### Changed

- `live-conversation` (#1149): a decision question can be answered from its own text: the decision in plain
  words, what each answer leads to, a link to the exact lines to read first, and the recommendation with its
  reason. It says what to do when there is nothing to link to, and holds also when a coordinator passes on
  another agent's questions. `epic-planning` follows it in its question rounds and its closing decision round;
  the PLAN is now pushed before the round on open gaps and the closing round, so that questions can link to it.

### Fixed

- The 5.5.0 notes below, and the published ones: an existing project copies all 15 scripts of
  `scripts/quality/`, not three; with three, `make check-setup` still failed. If you copied three, copy
  the other 12 as well.

## [5.5.0] - 2026-12-27

This release makes the checks more dependable: the lint of a scaffolded project also checks the format, its
shared checks download and verify their tools more safely, and the hand-over check handles merged and
archived work. Skillery now holds its own Python to the Ruff settings it gives to projects.

**Action needed**

Two stricter checks may ask something of you. No skill, agent or bundle was removed or renamed.

- **Projects made with `project-setup`: `make lint` also checks the format.** It reaches your project only when
  you take the new `Makefile`; updating the plugins changes no file in it. Unformatted files then fail
  `make lint`, locally and in CI. Remedy: run `make format` once and commit the result.
- **Repositories that run the navigator in strict mode: a subagent started without a model is refused** when
  its agent needs one, such as `general-purpose`, `Explore` or an agent of your own that the catalogue does not
  list, and so is a fork whose prompt gives no reason. This comes with the plugin update; loose mode, the
  default, still only warns. Remedy: pass a model or name a catalogue agent, and give a fork a `fork-reason:`
  line (#446). The one exception is under *Changed*; the refusal then says to pass no model.

*To bring an existing project up to this release*

`make check-setup` lists the scripts that differ, and fails while any does. Four of the 15 changed what they
do: `check_test_integrity.py`, `check_fit.py`, `check_port_contracts.py` and `check_setup.py`, which now reports
a `CODE_OF_CONDUCT.md` whose contact was never set. The other 11 have a new layout and small refactorings, and
give the same results as before. To get the fixes below:

1. copy all 15 Python scripts from `skills/project-setup/assets/templates/quality/` into `scripts/quality/`;
2. take from the template's `Makefile` the `BASE` line and the `get-tool`, `quality-fetch` and `lint` recipes,
   after you compare them with your own changes, and set `QUALITY_VERSION` to `v5.5.0`;
3. if `CODE_OF_CONDUCT.md` names `conduct@<organisation>`, replace that address with one that works (#1093).

### Added

- Test integrity guard: `check_test_integrity.py --settings [BASE]` compares only `ruff.toml` and `mypy.ini`
  and prints no suppression count. With the option, a finding is lifted by a commit message, or by an open
  change that has a file the branch changed, or by a change the branch archived; a line in another open
  change does not lift it. Without the option the guard compares the files it compared before.

*For contributors to skillery*

- `make validate` runs the new `make check-own-code`: Ruff's lint and format checks on `tools/`, `skills/` and
  `tests/`, `mypy` with strict settings on `tools/`, and the integrity guard on the settings files. Run
  `make install` once, because it installs mypy.
- Architecture page: the component and node records now cover the Python code under `tools/`, `skills/` and
  `mods/` and say who runs each area. Sections 5 to 7 show a context diagram, a container diagram and the
  components table, and `tests/test_code_records.py` fails the gate when a Python file under `tools/` or
  `skills/` lies under no row or under two.

### Changed

- The navigator refuses, in a strict repository, a subagent started without a model when its agent needs one
  (such as `general-purpose` or `Explore`), and a fork whose prompt has no `fork-reason:` line. Before, it
  only warned; a loose repository, the default, still only warns. Remedy: pass a model, or name a catalogue
  agent (#446). When the caller's model cannot be ranked (no thresholds file, or the model is not known yet),
  an explicit model is refused, so a spawn without one runs with a warning, and the refusal says so.
- **Breaking:** the `make lint` a scaffold ships (`project-setup`, `Makefile.tmpl`) also checks the format: after
  `ruff check` it runs `ruff format --check` on the package and the tests, and on an unformatted file it prints
  `unformatted files: run make format` and fails. A project's CI runs `make lint`, so an existing project that
  takes the new Makefile and holds unformatted files fails locally and in CI. Remedy: run `make format` once
  and commit the result; the upgrade itself reformats no project code.
- The Python scripts that skills ship are reformatted and cleaned up with the scaffold's Ruff settings. Apart
  from the entries under *Fixed* and the new `--settings` option, their output, exit codes, paths and options
  are unchanged. Exceptions whose name did not end in `Error` now do, such as `RefusedError` for `Refused`; the
  old names still work.
- Of the Python files `project-setup` copies into a project, these changed and are taken at its next copy: the 15
  scripts of `scripts/quality/`, `docs/stage_use_cases.py`, `scripts/gen_neo4j_constraints.py`,
  `scripts/gen_neomodel.py`, `tests/unit/test_lanes.py`, `tests/changed.py` and `tests/mutate_changed.py`. In a
  prototype made with `product-discovery`, `scripts/prepare_model.py` changed too.
- The contact address of skillery, in `README.md` and as the owner in the marketplace, is `plumber@meaningfy.ws`;
  it was `info@meaningfy.ws`.

*For contributors to skillery*

- All Python in `tools/`, `skills/` and `tests/` is reformatted once; `git blame --ignore-revs-file
  .git-blame-ignore-revs` skips the commit. Most exceptions listed in `ruff.toml` are gone, and no module of
  `tools/` is on the type list of `mypy.ini` any more.
- In `tools/`, the environment is read only through the new `tools/config_resolver.py`. The output of the tools
  and the generated files are unchanged.
- Tests: composite assertions are split into one `assert` per clause, and the ports of `epic-portfolio-review`
  and `platform-realisation` have contract suites that adapters and fakes both pass. The clean-up removed no
  test and dropped no asserted clause.
- The repository lint is split: `tools/repo_lint/lint.py` keeps `main` and the three lists of checks, the read
  layer is `tools/repo_lint/reading.py` and each check lives in one of ten modules under
  `tools/repo_lint/checks/`. Every name is still importable from `tools.repo_lint.lint`; the checks, their
  output and the exit codes are unchanged.

### Fixed

- `proposal-writing`: before it drafts, the agent opens the citing rule, the package document and both
  templates, and says in one line what it read and which source line the draft will carry. A run had
  skipped these steps and cited its sources only as a key (#920).
- Scenario runner (#571): the hash of a scenario's content no longer lets one file pass for two, and it
  sees a skill's own `baseline.json`. The `shape-lint-size` score gives zero when a run leaves more than
  one proposal, instead of judging the first by name. `tests/scenarios/README.md` lists the five
  commands and says how the cost estimate is made.
- Test integrity guard (#757): a gate command that ends in `echo`, `printf` or `/bin/true` after `||` or
  `;` counts as one whose failure is ignored. An existing project copies `check_test_integrity.py` from
  `skills/project-setup/assets/templates/quality/`.
- Port contract check (#801): a dotted lowercase name after the first on a `Raises:` line, as in
  `ValueError, struct.error:`, is read. The scaffolded `README.md` and `project-setup` name the target,
  and the upgrade guide says to copy the script with it. An existing project copies
  `check_port_contracts.py` from the same folder.
- `epic-delivery` (#512): the reviewer row says once which runs use which model, and a stage *within* the
  small-stage limit skips its review, as the limit itself counts as small.
- `epic-delivery` (#1089): the hand-over check finds a PLAN decision written as the design template writes it,
  `### D-n <title>`; it accepted only the bold form and reported the others as missing.
- `epic-delivery` (#1090): the hand-over check reads the note of a merged pull request on its base branch, so a
  note corrected after the merge passes and an archived change has no problem. The last-commit rule skips merge
  commits, so a merge of the base branch after the hand-over commit passes. The stop gate keeps its
  once-per-session marker in `~/.local/state/skillery-stage-gate/`, where no temp cleaner removes it.
- `epic-delivery` (#1134): on a pull request that archives a change, `merge-ready.sh local-gates` finds the
  hand-over note in the archive: it refuses an open question there and accepts a note committed after the gates.
  `check-handover.py --pr` checks the archived note by the rules of any hand-over, except that its Prompt is free
  text; it named no problem before, or ended with a read error. An archived change without a note still answers
  `not a stage PR`.
- Documentation (#961): the label of a link to another page names that page by its present `.adoc` name; about
  300 still ended in `.md`, 38 of them in the root Markdown files and `quality/README.md`. The link check no longer reports a good address in italics or right before a table
  bar, and `artefacts.csv` lists only checks that this repository has.
- `epic-planning` (#384): whether a bug fix opens an OpenSpec change is decided by the *Change path* in the
  repository's `AGENTS.md`, here a direct pull request when no boundary moves. `epic-delivery` points to it.
- Documentation (#844): `AGENTS.md`, `CONTRIBUTING.md` and `README.md` no longer say that CI runs
  `make validate`, as that workflow is switched off; the local run is the gate.
- Scaffolded `Makefile` (#1094): `BASE` is `origin/develop` where it exists, else `develop`, so a local `develop`
  that is behind no longer fails `make check-integrity` for changes others merged. `check-fit`, `test-changed` and
  `mutate-changed` take the same `BASE`. An existing project copies the `BASE` line of `Makefile.tmpl`, and
  `check_test_integrity.py` together with `check_fit.py`.
- `project-setup` (#1093): the scaffolded `CODE_OF_CONDUCT.md` no longer builds its contact from the GitHub
  organisation, which gave an address that cannot work. `scaffold.sh` takes the project's own with
  `--conduct-contact ADDRESS`; there is no default, and without it the file holds `CONDUCT-CONTACT-NOT-SET`,
  which `make check-setup` reports. An existing project replaces `conduct@<organisation>` by hand.
- Scaffolded `Makefile`, the shared checks: `make quality-fetch` no longer deletes a folder it did not make; it
  replaces only an absent or empty `QUALITY_DIR` or one with a `.version` file, and otherwise stops and names it
  (#1099). `make quality-tools` checks the sum of ls-lint and checkmake on every run, not only after a download,
  and removes a file that does not match (#1095). A failed download names the tool, its version and the platform,
  and leaves no partial file (#1098). An existing project takes the `get-tool` and `quality-fetch` recipes from
  the template.
- Upgrade guide: it warns that replacing the "Shared checks" parts of a `Makefile` drops local recipe changes, as
  does step 4 of 5.4.0 below (#1091), and it pins `QUALITY_VERSION` to the newest release, not to `v5.0.0` (#1092).

## [5.4.0] - 2026-12-25

Planning is lighter and asks harder questions first, and the roadmap lead, the agent that delivers your
EPICs one item at a time, no longer needs Orca. New projects start with working documentation styling
and with AI attribution off. Many checks of a scaffolded project are stricter or more accurate; an
existing project gets them only when you follow the steps below.

**Action needed**

No skill, agent or bundle was removed or renamed. Update your bundles as usual, then look for your case.

*Everyone who uses `meaningfy-core` or `meaningfy-building`*

- **The planner now runs on Fable.** The `epic-planner` agent declares the model `fable` instead of
  `opus`, and so does a planning worker that a lead starts. A session you open yourself keeps the model you
  open it with, so open planning sessions on Fable. If you have no access to it, use the strongest model
  you have.
- **A new hook, `trace-tag`, can edit `~/.claude/settings.json`.** It runs at session start and changes one
  thing: a `skillery:<version>` tag already present in `CC_LANGFUSE_TRACE_TAGS` is set to the version of
  `meaningfy-core` installed for your user. It adds no tag. A stale tag in a project's settings or in the
  shell is only named in the session: correct it there (#361).

*Projects made with `project-setup`*

Updating the plugins changes no file in your project. `make check-setup` compares with the latest
release, so after this one it lists files that differ. It is a report, not a gate. To bring a project up:

1. **Missing files:** run `scaffold.sh` again with your usual flags and `--skip-existing`. It adds the files
   you lack and changes none you have. New since 5.3.0 are `.claude/settings.json` (AI attribution off),
   for a documentation site `css/site-overrides.css` and `partials/head-meta.hbs`, and for a
   documentation-only project `scripts/quality/check_setup.py`. If you already have a
   `.claude/settings.json`, add the attribution block by hand if you want it.
2. **Documentation site:** move your own rules from `docs/supplemental-ui/css/site.css` to
   `site-overrides.css` and delete `site.css`, which replaced the whole default styling. If you already had
   a `head-meta.hbs`, add the template's `<link>` line to it, or your rules are not loaded. In both
   `antora.yml` files write `version: ~` without quotes. Page addresses lose their `~` folder, so
   links from outside need changing.
3. **CI:** copy the step that sets up Node 22 into your workflow, before `make validate-spine`. OpenSpec
   2.4.2 needs Node 22.20 or later.
4. **`Makefile`:** first compare your recipes with the template's: replacing them drops your local changes,
   and a scan of the tests that you made report-only becomes a gate. Then replace both parts headed
   "Shared checks", the settings and the targets, with those of the template, and put back the recipe
   changes you decided on. Copy them together: the new `check-semgrep` target scans nothing but the
   tests without the new settings. They also raise `QUALITY_VERSION` to `v5.4.0`, which brings the corrected shared
   rules. Then copy the `check-setup` and `mutate-changed` recipes.
5. **Check scripts:** copy the ones `make check-setup` names, and `tests/changed.py` with
   `tests/mutate_changed.py`. Then expect new findings:
   - `make check-integrity` catches more ways of weakening a test or a gate, and reports changes to the
     pytest, coverage, mypy and ruff tables of shared config files;
   - `make check-semgrep` scans every top-level package, not only the first. Name any other package in
     `EXTRA_PACKAGES`, and the folders whose job is to build SPARQL in `SPARQL_BUILDER_PATHS` (#432, #433);
   - `make check-port-contracts` no longer skips an adapter whose name ends in `Contract` (#801).
6. **Plan templates:** your project keeps its own copy in `openspec/schemas/meaningfy/`, and neither step 1
   nor `make check-setup` updates it. Copy the new `schema.yaml` and `templates/` if you want new plans in
   the shorter form. Existing plans keep their sections.
7. **Documentation-only projects:** set in your `Makefile` what the warnings of step 1 name (the `CHECKS`
   and `ADVISORY` lists and the line `ARCHETYPE = doc-only`). `make check-all` and `make check-setup` then
   fit such a project.

The [upgrade guide](docs/modules/ROOT/pages/development/upgrading-to-5.adoc) says more about steps 2 and 3,
in steps 10 and 11 of "From 4.x".

*If you use these*

- **A new library gets no `infra/` folder** unless you pass `--infra`. A new product still gets one.
- **NocoDB with `platform-realisation` (experimental):** `load` now refuses to change a column's type or to
  remove a table, a base that holds one, or a link, also with `--destroy`, because data could be lost.
  Make the change on screen on each target, then capture.
- **A React prototype made with `product-discovery`:** copy `eslint.config.js` and
  `scripts/prepare_model.py` from the template to get the stricter checks (#880).
- **An Orca bot with its own settings file:** correct the `skillery:` tag there by hand after the update.

### Added

- The roadmap lead can run from cron, without Orca: `lead-automation.py --form cron` prints the start
  script, and a blocked EPIC reaches you on GitHub. Set-up:
  [Run the roadmap lead without Orca](docs/modules/ROOT/pages/development/lead-without-orca.adoc). Read
  *Known limits* first. Orca stays supported.
- You can accept one EPIC in advance. The lead then closes it itself, only when every criterion of the
  acceptance report passes. It is off unless you switch it on for that EPIC (#707).
- A hand-over note can hold a later stage until another change is archived (`## Held until`). The hold ends
  by itself once that change is archived (#971).
- `rulebook`: `rules.py renumber` gives one of two rules that share an id the next free one (#388).
- `scaffold.sh --infra` adds the `infra/` folder to a library or a documentation-only project.

### Changed

- **A plan is scored once.** After its revision only the listed gaps are checked, unless the revision
  changes a key decision of the proposal. A TINY plan gets one pass over the checklist and no score.
- **An EPIC that starts after another one gets no plan until that one is archived.** You merge its proposal
  yourself; the lead merges only a gated plan.
- **New plans are shorter:** no Roadmap list in `tasks.md`, no Goals and Non-Goals, no anti-patterns table
  and no Rabbit-holes section.
- **Planning first asks whether the work is needed:** is it already there, who needs it, what can be
  extended, what is the smallest change. Each task names what it reuses, and the design review flags a new
  abstraction or a duplicate where an existing one would have served.
- A work shape, a design and a decision state the problem first, then the choice, then its reasons.
- The size budget of an EPIC and its plan is a strong recommendation. In skillery's own repository
  `make lint` only prints a note about it.

### Fixed

*Planning and delivery*

- The roadmap lead sees work pushed on `feature/<id>` and not yet merged, so it goes on at the next open
  task instead of offering finished work. It offers a finished EPIC for its close also when a task box was
  left open for the archive.
- The lead no longer starts a second session on an item whose worktree is in use (on Linux), and a session
  can release its own claim in a later turn (#741, #919).
- A session you start for a stage first checks whether a lead already runs the repository (#723).
- `reject` while a stage pull request is still open keeps it a draft and builds the fix on it (#924).
- How acceptance runs are made is written down, with who counts the passes (#921, #922, #923).
- The `implementer` agent adds the scenarios its brief names to `.feature` files. It refused every such edit
  before; it still never changes an existing scenario (#700).
- `stage-check`: the lead settles an unmet item itself instead of asking you (#512).
- The hooks after a stage merge recognise the documented merge command, ignore a mere mention of it, and
  take the pull request from the event itself (#599).
- The roadmap page shows `gate log unread` for a planned EPIC with no score line, and its check fails on a
  change archived twice (#547).
- `spec-stewardship`: archiving repairs broken links also in a repository without `make fix-spec-links`, and
  no longer offers valid records for removal (#414, #859).
- `test-suite-care`: its helpers get smaller batches, so that they stay within the output limit (#411).

*Navigator and other hooks*

- The navigator no longer follows a change deferred by owner decision (#513), and writing a hand-over note
  no longer makes a passed check look out of date (#457).
- The navigator counts the lines of renamed and quoted files correctly, and gives clearer errors for a wrong
  workflow file (#512, #574).
- `no-shell-edits` lets an agent take one side of a merge conflict with `git checkout` or `git restore` and
  `--ours` or `--theirs`.

*Discovery and architecture*

- `product-discovery`: promoting a prototype pushes the tag `prototype/<change id>`, so a squash merge no
  longer loses the approved version. The skill now says that no real personal data or credential goes into a
  prototype, and the React checks close more ways round them (#880).
- Interviews are told not to ask again what is already answered, and a row your approval leaves open does
  not count as read (#999).
- `architecture`: the walkthrough checks each driver for a decision that meets it, and a postponed item says
  where it goes later (#999).
- `linkml-engineering`, `modelling-conventions`: a constraint goes on the highest rung that can express it;
  the text said lowest (#719).
- `living-specification` says how a present record may be reworded and when a planned one replaces it (#859).

*Projects made with `project-setup`*

- A new documentation-only project passes its own checks (#934, #935, #418).
- `make check-makefile` accepts target-specific variables and no longer reports a target defined twice (#431).
- `make check-setup`, `mutate-changed`, `records-flip`, `check-integrity` and `check_fit.py` give clear
  messages for more kinds of wrong input. A `BASE` or an address is no longer read as an option or run
  by the shell (#814, #844, #859, #757).
- `make check-architecture` names each layer folder that has no row in the components table, once
  `.importlinter` is generated from it (#999).
- The message for a suppression without a reason shows the form mypy accepts (#721).
- Not said in earlier notes: `make check-records` fails a planned row that names no open change (#859).

*Writing and offers*

- `explanatory-writing`: a blog explainer gets success criteria before the draft and an adversarial read
  before you receive it (#463).
- `proposal-writing`, `decision-package`: each block of an offer names its source, not each sentence. The
  `proposal-writer` agent returns a question and no draft when the price is missing (#862).
- `platform-realisation`: the secret check catches more values under secret-like names in Appsmith (#973).

*Git and set-up*

- `meaningfy-git-workflow`: titles are `type: summary` with no brackets, and commits and pull requests carry
  no AI attribution (#408, #409).
- The set-up page and the upgrade guide are corrected: the order of steps from 4.x, Node versions, the bundle
  that `meaningfy-building` requires, upgrades from 2.11 or earlier, and six more renamed OpenSpec
  commands (#961).

*For contributors to skillery*

- `make validate` no longer runs two tests that install a full environment. Run them with
  `pytest -m mutation tests/test_mutate_changed.py`. Scaffold tests share runs, and two causes of false test
  failures are gone.
- A fix of a skill or agent that misbehaved in a run commits the prompt that failed as a test case and, where
  a step was skipped, adds a step with a visible output (#920).
- A scenario run without a working login is refused before it uses up an approval, and an upload that
  Langfuse refuses exits 2 (#560, #571).
- `make lint` finds links to repository files on GitHub that do not exist, use cases it cannot read, and more
  malformed workflow files (#574, #641, #961). It fails a skill over the 24 KB budget unless
  `skill-budget.yaml` lists it.
- `tests/scenarios/README.md` says how to set a new baseline when `compare` answers `INCOMPARABLE` (#571).
- `tools/migration_facts.py` and `tools/scenarios/probe.py` are removed: the migration the first checked is
  over, and the question the second was written for is answered.

### Known limits

- **The lead without Orca has not delivered a whole EPIC yet.** One headless Claude Code session was run on
  Linux. Expect the stage merge to be refused under the allow-list on the page, so that you merge each
  stage by hand; the page says how. macOS and other agent programs are untried, and Windows has no
  scheduled form.
- **Planning on Fable from a Sonnet session:** the navigator refuses a helper that asks for a stronger model
  than its caller's. Open the planning session itself on Fable.
- **The upgrade of an existing project** was tried only for step 1, on new 5.3.0 projects. The steps done by
  hand have not been run from start to end.
- **Two new test cases** for `decision-package` and `proposal-writing` are written and have not been run (#920).
- The limits listed under 5.3.0 for discovery, low-code and static pages were not tested again.

## [5.3.0] - 2026-12-25

A business user can now go further from telling the story of an application to seeing it run: discovery
is one session, screens can be plain pages opened from disk, and there is a first way to build on
low-code platforms. `product-discovery` and `platform-realisation` are experimental; read
*Known limits* before you rely on them.

**Action needed**

- **`executive-communication` moved from `meaningfy-consulting` to `meaningfy-core`.** Its full name is
  now `meaningfy-core:executive-communication`. Update `meaningfy-core` together with your other
  bundles, and change the old name wherever your own files or settings spell it out.
- **`meaningfy-devops` no longer requires `meaningfy-consulting`.** If you installed only
  `meaningfy-devops` and use `semantic-consulting-coach` or `decision-package`, install
  `meaningfy-consulting` yourself. `meaningfy-sales` still requires it.
- **Projects that run `make check-port-contracts`:** once you take the new check script, two
  implementations of one port that share a class name are a finding, so rename one. An untested
  implementation that used to pass may now be reported too.
- **Low-code work needs [`gitleaks`](https://github.com/gitleaks/gitleaks)** on your computer; without it
  nothing is saved. [Build a low-code application](docs/modules/ROOT/pages/bundles/meaningfy-building/low-code.adoc)
  lists what else to prepare.
- **Some addresses on the documentation site have changed again**: among others, the glossary moved,
  the engineering standards are now one page, and the philosophy and future features pages are gone.
  Update your bookmarks.

### Added

- `platform-realisation` (experimental, in `meaningfy-building`) sets up, builds and operates Appsmith,
  NocoDB and n8n with their state kept in git. Its tool captures a platform, shows what changed, and
  loads the saved state back, also onto empty instances. It changes a live platform only on your yes.
- In a `low-code` repository, `development-style` shows a status block whenever it waits for you: where
  you are, what is done, what is next and the options.
- `product-discovery` can show screens as static pages opened from disk, with a browser test per
  prototype, as well as in React. It asks which before the first screen.
- `product-discovery` drafts the use cases, needs and model from your story and shows them, with a
  diagram to correct, before you say go.
- `session-retrospective` writes `time.tsv`: model, tool, question and idle hours per EPIC, phase with
  role, and stage.

### Changed

- **Breaking:** `executive-communication` is in `meaningfy-core`, and `meaningfy-devops` no longer
  requires `meaningfy-consulting` (see *Action needed*).
- `product-discovery` runs as one session: one question round for story, use cases and model, one
  read-back and go, then screens one at a time, with the same records and checks.
- The path from discovery to plan has new rules against asking twice and for keeping the architecture
  records current (`product-discovery`, `epic-planning`, `architecture`, and the architecture page
  `project-setup` scaffolds). They do not always hold yet: see *Known limits*.
  - The questions should not ask what you or a record have already answered, nor offer again what you
    put out of scope.
  - Each message of shaping that waits for you should say where the work stands, what comes next and
    the options.
  - The architecture page should cite the recorded purpose and out of scope list, not repeat them.
  - A change that adds a module or an HTTP server should plan its row in the architecture records. If
    the layer check then refuses a hand-written `.importlinter`, derive it again.
- The documentation site groups the bundles by technical and business reader, and each fact about
  Langfuse has one home.

### Fixed

- `product-discovery`: a promotion keeps `prototype/model/`, and a field you asked for goes into the
  repository's own model.
- `rulebook` finds, reads and writes the rules, playbooks and candidates of a vault whose folders carry
  no numbers (`How to/`, `Inbox/`), as well as `08 How to/` and `00 Inbox/`
  ([#768](https://github.com/meaningfy-ws/skillery/issues/768)).
- `estimation`, `skill-orchestration`: an estimate is the effort, never the price. A price comes only
  from the package document or, for a bespoke offer, from the owner
  ([#862](https://github.com/meaningfy-ws/skillery/issues/862)).
- `project-setup`: `make check-port-contracts` no longer passes an untested implementation whose class
  name repeats another one or starts with `Test`
  ([#801](https://github.com/meaningfy-ws/skillery/issues/801)).
- `epic-delivery`: when nothing can start and an EPIC waits on an open question or on uncommitted work
  nobody claims, the roadmap lead tells you, once a day per EPIC, instead of skipping the run
  ([#708](https://github.com/meaningfy-ws/skillery/issues/708)).
- `epic-delivery`: the roadmap lead finishes a started EPIC, the one whose stage merged last first,
  before stage 1 of another ([#747](https://github.com/meaningfy-ws/skillery/issues/747)).

### Known limits

- **From story to running application.** The new rules against repeated questions and missing records
  did not meet their own target. In the last trial, on one small invented example with an agent playing
  the user, the work ended in a working application, but three questions came again (all border cases)
  and seven architecture records did not match the product. No business user has tried it yet. The
  change was accepted with these limits:
  - discovery or shaping may ask again what can go wrong, a point you have just confirmed, or a choice
    you accepted with a screen. If nothing in the question is new, say it is settled and repeat your
    answer;
  - a module, the start command or an HTTP server may get no row in the architecture records, and
    `make check-records` does not report a missing row.
    [Check the records](docs/modules/ROOT/pages/bundles/meaningfy-building/architecture-records.adoc#3-check-the-records)
    says which rows to look for before you accept a change;
  - whether the records follow a later change or removal has not been tried.
- **Low-code** has not been tried from start to end, and whether it is faster than an engineered build
  is not measured. Git holds neither the records in your tables nor passwords, keys and users: back up
  the records with the platform itself. The tool does not detect a secret or private data typed into a
  widget: read each capture's difference before you commit it.
- **One-session discovery** has had no trial yet, so whether it is faster than 5.2.0 is not known.
- **Static pages:** the trial met five of its six checks, and the manual scenarios have not been run.
  The browser test can miss a value typed outside a data row, and misses any screen given no test. A
  static page has no backend and can be mistaken for a working product. The
  [`meaningfy-building` page](docs/modules/ROOT/pages/bundles/meaningfy-building/index.adoc) lists more.
- **`time.tsv`** counts overlapping calls each, and sees only this machine's sessions. A wait on a
  permission prompt counts as tool time, and the figures are lower bounds.

## [5.2.0] - 2026-12-24

A repository can now take a development style, so that a prototype does not become the product
without a decision. This release also moves to OpenSpec 2.4.2 and republishes the documentation site
with Antora.

**Action needed**

- **OpenSpec 2.4.2 replaces 1.4.1**, and with it the `/opsx:*` commands are gone: type
  `/openspec-explore`, `/openspec-propose`, `/openspec-apply-change`, `/openspec-archive-change` and
  `/openspec-sync-specs` instead. It needs Node 22.20 or later. In a project already set up, follow
  [Move to OpenSpec 2.4.2](docs/modules/ROOT/pages/development/upgrading-to-5.adoc). The CI files the
  scaffold writes set up no Node version.
- **Addresses on the documentation site have changed**: update bookmarks and links to single pages.
- Contributors to this repository run `make install` again.

### Added

- Development styles: a repository takes `engineered` (the default), `prototype-first` or `low-code`
  (new skill `development-style`, in `meaningfy-building`). Only a recorded promotion gate ends or
  changes a style.
- `project-setup` asks the style before the archetype. The scaffold takes `--style`, records it in
  `development-style.toml` and adds a style check that `make check-all` and both CI templates run. A
  repository with no record is `engineered`.
- `product-discovery` ends in a fate decision: discard, promote or drop. A promotion needs the business
  user's approval of the content and the technical owner's approval of the promotion.

### Changed

- The default assurance tier now follows the development style (`assurance-profile`): `standard` for
  `engineered`, `script` for `prototype-first` and `low-code`.
- The `navigator` mod treats `/openspec-archive-change` as it treats `/opsx:archive`.
- The documentation is written in AsciiDoc, under `docs/modules/`, and built with Antora instead of
  MkDocs; the site header lists the published versions.
- For contributors: the catalogue keeps its own architecture records and its use cases under
  `architecture/` (the former `use-cases/`), and `make validate` checks both. Long requirements in the
  living specs are split, to pass OpenSpec 2.4.2.

## [5.1.0] - 2026-12-23

The documentation is now a website, <https://meaningfy-ws.github.io/skillery/>, published by each
release. No action is needed to upgrade an install or a project. Contributors to this repository
run `make install` once, because `make validate` now builds the site.

### Added

- Each release publishes `docs/` as it is to GitHub Pages, one version per release with a version
  switcher and `latest` (`releases.yml`, jobs `docs` and `pages`; MkDocs with mike).
- `make build-docs` builds the site with a strict link and anchor check and is part of
  `make validate`: run `make install` once to get the new dependencies (`requirements-docs.txt`).
- The usage reports and `docs/rules/` are left out of the site (`exclude_docs` in `mkdocs.yml`).
- The site's home page is a one-screen landing page, `docs/index.md`; its bundle list is generated
  from `bundles.yaml` by `make skill-inventory`.
- one upgrade guide for projects set up under 2.x, 3.x or 4.x: [Upgrade a project to the 5.x setup](docs/modules/ROOT/pages/development/upgrading-to-5.adoc).
- first steps for contributors in [`CONTRIBUTING.md`](CONTRIBUTING.md#first-steps).
- one page per bundle, with install command, skills, agents, workflows and external dependencies: [Bundles](docs/modules/ROOT/pages/bundles/index.adoc). `make skill-inventory` renders those parts, and `make validate` fails on a bundle with no page.
- on each bundle page, a first use and a way of working; [working across bundles](docs/modules/ROOT/pages/practice/index.adoc) says how they chain and lists every workflow and agent. Optional external dependencies are marked as such.

### Changed

- From a third cold read: the sales page has numbered steps from lead to contract; no page calls a sales run read-only; each bundle page verifies after the last install command, and building has one path for a new repository and one for an existing one; `meaningfy-building` shows as optional for architecture; optional dependencies of core are marked; CONTRIBUTING says how to clone, try and check a change; the glossary defines the basic terms; the build pages agree the PLAN is gated while shaping.
- The MCP setup page says that real values are not in it, who sets them and what an Odoo profile is, and its Odoo block now starts with `odoo-mcp run`; the first-proposal section covers both a formal proposal and a proposal email.
- From a second cold read: each bundle page's install block is complete and ends with the verify step; new [glossary](docs/modules/ROOT/pages/bundles/glossary.adoc); the README table is grouped by role; build order, sales order, commit authority and the `develop` statement now agree across pages.
- Each bundle page has worked examples; the sales page says how to write a first proposal and carries the sales configuration keys and examples; dependencies are grouped by who installs them; the OpenSpec install command names the pinned version.
- `docs/environment/setup-claude.md` is merged into `docs/environment/setup.md`, which now covers
  install, verify, each bundle's prerequisites, update, uninstall and conflicts. Node is listed for
  every user, with the minimum each use needs; OpenSpec for `meaningfy-building` and
  `meaningfy-devops`; ponytail and stream-coding for `meaningfy-building` only.
- developer pages moved into `docs/development/`: the external-dependency register, the three Orca bot pages, the workflow engine, the Langfuse deployment specification and the usage reports.
- user guides moved next to their bundle page, under `docs/bundles/<bundle>/`: rules, communication, sales agent, devops agents, vault-assistant, navigator, architecture records, conformance and drift. The spine page is now a section of the `meaningfy-building` page. The README's bundle table is generated, and its build loop moved to that page. The per-bundle prerequisites of `setup.md` are on the bundle pages; `setup.md` keeps what every user needs and a link per bundle.

### Fixed

- `epic-planning` now says the `.feature` scenarios are written before the clarity gate, as its workflow file does; the agents page `project-setup` scaffolds now states the default commit authority of `epic-delivery` (an already scaffolded page is not rewritten: edit it by hand).
- the install guides, README and marketplace descriptions now match the catalogue: bundle contents, requirements and verify counts, no scenario sign-off, GitNexus use, and four dead section links.
- `product-discovery`, the known problems of 5.0.0: the use case row carries the full `architecture/use-cases/…` path; approval ends by saying the records and the seed are merged before the EPIC is shaped; the seed sends every listed field to the fit test; loading, empty and error messages and the Back button are asked about or left out; the user is asked outright whether they read the architecture page.
- `make install` in this repository resolves again with the documentation dependencies: `click` is pinned to the version `semgrep` needs.

## [5.0.0] - 2026-12-23

**Upgrading from 4.6.** Four changes need your action. Read the entries below for the detail; the
steps for a project, in order, are in [Upgrade a project to the 5.x setup](docs/modules/ROOT/pages/development/upgrading-to-5.adoc).

- Project already scaffolded: to raise `QUALITY_VERSION` to `v5.0.0`, follow
  [Move an existing project](docs/modules/ROOT/pages/bundles/meaningfy-building/architecture-records.adoc#move-an-existing-project), then
  [Switch on the checks](docs/modules/ROOT/pages/bundles/meaningfy-building/architecture-records.adoc#switch-on-the-checks).
- Scaffold run again on an existing project: the architecture page and the ADRs now live in
  `architecture/`; move your text there and delete the old pages, by the same guide.
- Roadmap: update the skills and the generator together, delete `docs/development/roadmap.md`, stop
  passing `--format`, and remove a typed `branch` and any yaml `appetite` that the proposal also states.
- Sales and consulting skills: write your offer catalogue and package documents
  ([`sales-agent.md`](https://github.com/meaningfy-ws/skillery/blob/v5.6.0/docs/modules/ROOT/pages/bundles/meaningfy-sales/sales-agent.adoc)); without a price in the package document,
  `proposal-writing` asks for it and writes no draft.

### Added

- generated views of the architecture records (`project-setup`, `spec-stewardship`): `make architecture-derive` writes `.importlinter` from the `package` and `depends_on` cells of `components.csv`, the docs site gets one page per use case file, and seven record queries ship in `scripts/quality/` ([how-to](docs/modules/ROOT/pages/bundles/meaningfy-building/architecture-records.adoc#4-query-the-records)). An existing project copies from the templates:
  - `Makefile`: the `DERIVE` variable, the `architecture-derive` target, the `--check` line of `check-architecture`, the last line of `records-flip` and `--log-failure-level=warn` in `build-docs`.
  - docs and workflow: `docs/package.json`, both Antora playbooks, `docs/antora.yml`, `docs/stage_use_cases.py` and `.github/workflows/docs.yaml` (it now runs `make install-antora`); keep `build/` git-ignored. Without `stage_use_cases.py` the docs build fails with the new descriptor.
  - `scripts/quality/`: `derive_importlinter.py` and the seven `records-*.rq` files. With no `screens.csv`, or a pinned schema that lacks a relation a query reads, `records-unserved-use-cases` returns every White use case, `records-unguarded-contracts` every contract and `records-unmitigated-threats` nothing.
  - `architecture/modules/architecture/examples/artefacts.csv`, the registry: replace the `layer-contract` row and add the `use-case-pages` row.
  - A page that includes an absent table now fails the docs build: add the table with its header.
  - A hand-written `.importlinter` stays as it is until a component has a `package`; then `make check-architecture` fails: move its rules to `components.csv` and run `make architecture-derive OVERWRITE=1`.
- `product-discovery` (in `meaningfy-building`): a business user talks a product through, sees it as a clickable prototype on model data, and gets a seed for `epic-planning`; UX decisions are kept as ADRs and each screen as an `SC-` record. **Experimental:** its demo of 23 December 2026 failed three of eight scenarios, and a fix is planned. Known problems:
  - the use case row it saves can carry a wrong file path: correct it to `architecture/use-cases/<name>/spec.md`, or `make check-records` fails;
  - it does not say that the records and the seed must be merged before the EPIC is shaped: merge them first, in a pull request without a `proposal.md`;
  - the seed lists the fields your model lacks but does not send them to the fit test: raise them yourself when you shape the EPIC;
  - it may add small screen texts or behaviour nobody asked for, such as a loading or error message: check the prototype for them before you approve.
- mutation on changed code, Critical tier only and outside every gate: a re-scaffolded project has `make mutate-changed BASE=<ref> HEAD=<ref>` (fermut) and `make beartype-tests`, the adversarial tester reports each surviving mutant as killed, equivalent or open, and the integrity guard counts `# fermut: ignore` (`project-setup`, `epic-delivery`, `test-suite-care`).
- architecture records cover stakeholders (`stakeholders.csv`), deployment (`nodes.csv`, `runs_on`), and risks, debts and threats (`risks.csv`); the scaffolded page shows them, the contracts and the cross-cutting rules (`rules.csv`) by include ([how to move an existing project](docs/modules/ROOT/pages/bundles/meaningfy-building/architecture-records.adoc#move-an-existing-project)) (`project-setup`, `architecture`, `living-specification`).
- use cases are written once, in `architecture/use-cases/`; `make specs-project` copies them to `openspec/specs/` for OpenSpec (`make specs-absorb CHANGE=<id>` after an archive, `make check-specs` to verify), and the requirements page only points to them.
- five Semgrep rules gate after a trial: `mfy-test-without-assert`, `mfy-model-copy-update`, `mfy-skip-without-issue`, `mfy-contract-violation-caught`, `mfy-model-not-on-strict-base`; `mfy-adapter-built-in-service` and `mfy-io-in-domain` stay report-only until a project with those layers has proven them, and no layer rule reads `tests/`; a report-only rule needs an end date (`make validate`), `make check-features` and an edge complexity pass (ceiling 5) join the gates, and the code-review regions drop the entries a gating check fully enforces (`cosmic-python`, `design-by-contract`, `meaningfy-code-review`, `project-setup`).
- `architecture` names the architecture records (the `architecture/` tables, checked by `make check-records`) as the source, and an Enterprise Architect model as a view of them; its index-page reference points to the template's includes.
- profile and setup drift checks: `make check-profile` fails a project whose enforced checks or config floors are not in force, `make check-setup` reports setup drift against the release manifest and never gates (`RUBRIC=1` prints the gap rubric, `FAN=1` the fan counts); the lead runs it at an EPIC's start and the checker reads the profile lines (`assurance-profile`, `project-setup`, `epic-delivery`, `stage-check`).
- port contract check: `check_port_contracts.py`, `make check-port-contracts`
- architecture records: a scaffolded project keeps them as tables in `architecture/`, `make check-records` rejects a bad row (in `check-all` from Standard) and `make records-rdf` renders them as Turtle ([how-to](docs/modules/ROOT/pages/bundles/meaningfy-building/architecture-records.adoc)).
- **Breaking for a re-scaffold:** the architecture page and ADRs move from `docs/modules/ROOT/pages/` to `architecture/`; the how-to says how to move an existing project ([upgrade guide](docs/modules/ROOT/pages/development/upgrading-to-5.adoc)).
- `decision-package` starts with a package gate: it states the document read and the deliverable it names before it opens the template, and never assumes the package document; the reading protocol now says where the offer catalogue is configured (`sales-config.yaml`, `MEANINGFY_VAULT`).
- skills now read a commercial package from a document you name instead of stating package facts themselves (`proposal-writing`, `decision-package`, `semantic-consulting-coach`); copy `offering-template.md` to where your offerings live and fill it in.
- the sales skills, the sales workflow and `proposal-writer` take the price from the package document, or from you for a bespoke offer, and no longer from `estimation`; a document price below the estimate is quoted as it stands and the gap reported to you; with no price in the document, `proposal-writing` asks for it and writes no draft (`sales-conversations`, `sales-qualification`, `sales-pipeline-custody`, `sales-accounts`, `sales-operations`, `semantic-consulting-coach`).
- where the packages live is read from your installation: `proposal-writing`, `decision-package` and `semantic-consulting-coach` take the place of a package document from your offer catalogue ("Where its document lives") and ask only when it names none; no package document ships with the skills, so write the catalogue after installing ([`sales-agent.md`](https://github.com/meaningfy-ws/skillery/blob/v5.6.0/docs/modules/ROOT/pages/bundles/meaningfy-sales/sales-agent.adoc)).
- design-by-contract: a builder places a contract for an `INV-` row or a port in the right form and layer (`design-by-contract`, in `meaningfy-building`).
- the guard watches `architecture/` and each file a present row names, and keeps present records and read-backs; `make records-flip CHANGE=<id>` makes an archived change's records present; `make check-fit` reports a development change that edits the source (`integrity-guard`, `project-setup`, `living-specification`, `spec-stewardship`).
- artefact governance: a scaffolded project lists its architecture artefacts in `artefacts.csv` ([overview](docs/modules/ROOT/pages/development/architecture-artefacts.adoc)), has `make generate-models` and `make check-models`, records who read the architecture page (`make page-read READER="<name>"`), and, for product and library projects, runs the checks of `CHECKS` that the registry cites on every pull request (CI job `artefacts`, `make check-artefacts`) (`project-setup`, `assurance-profile`).

### Changed

- **Breaking for an existing project:** `make check-records` fails a `present` row or `planned` decision whose file is missing, and a page with no current reading once a row is `planned` or `present`; `make check-specs` now fails on use case form ([guide](docs/modules/ROOT/pages/bundles/meaningfy-building/architecture-records.adoc#3-check-the-records), [upgrade guide](docs/modules/ROOT/pages/development/upgrading-to-5.adoc)). To upgrade:
  - a project without the records layout (any project scaffolded by 4.6.0 or earlier) first follows [Move an existing project](docs/modules/ROOT/pages/bundles/meaningfy-building/architecture-records.adoc#move-an-existing-project); one that has the layout follows the second list there;
  - both then [switch on the checks](docs/modules/ROOT/pages/bundles/meaningfy-building/architecture-records.adoc#switch-on-the-checks): set `CHECKS` and `ADVISORY` to the lists the scaffold re-run prints, and copy the scripts, targets and CI job `artefacts`.

  `make check-setup` does not compare targets, `CHECKS` or the CI workflow, so follow the lists.
- **Breaking for a roadmap:** `make roadmap` and `skillery-roadmap` write one page, `docs/development/roadmap.html`, and the `--format` option is gone ([upgrade guide](docs/modules/ROOT/pages/development/upgrading-to-5.adoc)). Update both the skills and the generator, and delete `docs/development/roadmap.md`. A branch cut before this that merges `develop` gets a modify/delete conflict on that file: run `git rm docs/development/roadmap.md`, then `git commit`. An EPIC entry may no longer type `branch` (it is derived). A size under `## Appetite` is now read without bold, so a yaml `appetite` beside it becomes "typed twice": remove the yaml one.
- roadmap: a row and the archive log show the proposal's `# EPIC:` title, and the yaml `summary` only where there is none; `summary` is now optional. Move anything only a shaped EPIC's summary says to its initiative's `notes`.
- the model moves to `architecture/model/`; `MODEL_DIR=model` keeps it in place.
- the PLAN of an EPIC may exceed the byte budget of its appetite by up to 20%; `make lint` fails only above that (`clarity-gate`, rule P-0018).

### Fixed

- `proposal-writing`: a last cite pass, after the reader's revisions, gives every commercial fact its own written-out source, *Next steps* and other free lines included.
- roadmap lead: a gated EPIC whose spike was ticked at planning and has no hand-over yet is resumed at its first open task instead of holding the live cap with no item.
- the delivery-lead scripts run on native Windows (Git Bash, CPython): `lead-precheck.py` and `worktree_claim.py` no longer need `fcntl` or `/proc`, and a claim made on Windows records its process's start time, so a reused pid is neither the holder nor alive; `stop-gate.py` names its marker folder for the user's SID and trusts it only when that user owns it; tool output, notes and hook input are read as UTF-8; the precheck and `merge-ready.sh` use a Windows venv or the running interpreter, not the `python3` Store stub; `closeout.py` refuses to remove the worktree it is run from, and it and `census.py` apply the same reused-pid rule (`epic-delivery`, `meaningfy-git-workflow`). Linux and macOS behave as before.

## [4.6.0] - 2026-12-21

### Added

- you can now ask where a fact lives, record a read-back and test a new requirement for fit (`living-specification`, in `meaningfy-architecture`).
- integrity-guard: `make check-integrity` fails a weakened test, scenario, contract or gate without a decision id.

### Fixed

- navigator: a gate's tree key no longer misses a same-size edit made in the second the index was written.
- integrity-guard: moving a finished change into `openspec/changes/archive/` no longer makes its spec files a finding.
- roadmap lead: a delivered EPIC is offered for its next step after the build (acceptance report, accept, docs, archive) whatever its hand-over's Next says; a PR of a change not on the roadmap no longer holds the live cap; a full cap names what holds it.
- epic-delivery: the hand-over check accepts any Next once every build task is ticked, so a note naming the archive or the close no longer fails it.

## [4.5.0] - 2026-12-20

### Action required

- Spine repositories: every active change's `proposal.md` must name its kind (`architecture`, `modelling`, `development` or `general`), or `make lint` fails on the new `shape_kind` check.
- Scaffolded repositories: after raising `QUALITY_VERSION`, give each `# type: ignore[<code>]` a reason (`  # -- <reason>`), or `make check-semgrep` fails.

### Added

- assurance-profile: choose a project's assurance tier; `scaffold.sh --assurance`. Existing repositories get warnings only.
- live-conversation: you can now have a lead agent report the result first, ask open questions while no options exist, show a picture to correct, ask decision questions with one recommended option, and confirm what it understood in numbered claims.

### Changed

- project-setup: scaffolded repositories get strict mypy (`strict`, the pydantic plugin, tests type-checked), pyright set to `off`, Ruff `PGH003` and `ANN401`, and the suppression rule now covers `# type: ignore[<code>]`. Raising `QUALITY_VERSION` makes a `type: ignore[code]` without a reason fail `make check-semgrep` until it gains one; write it `  # -- <reason>`, as mypy rejects a bare ` -- `.
- linkml-engineering, modelling-conventions, conceptual-modelling, epic-planning: `linkml-engineering` gains a ladder of where a constraint lives and annotations for aggregates and invariants, with what LinkML 1.12.1 generates from a class rule; `modelling-conventions` states where consistency lives; a PLAN cites a model's invariants as `<schema name> INV-n`.
- project-setup: Hypothesis profiles per lane, a `characterisation` lane; a modernisation pins behaviour first.
- epic-delivery: the roadmap lead's precheck no longer counts an EPIC that waits on the owner under `## Open` toward `--max-live`, so another EPIC can move while it waits.
- epic-planning, project-setup, conceptual-modelling: an EPIC names one kind (`architecture`, `modelling`, `development` or `general`); the proposal template gains Kind, Success measure and Demo, the design template gains Records touched, and the new `shape_kind` check fails an active change with no known kind.

## [4.4.0] - 2026-12-17

### Added

- epic-portfolio-review: review all open EPICs together against a facts report
  (`scripts/portfolio_facts.py`, read-only: eight checks such as archived changes named as open,
  work landed in an open change folder, a ticket a later commit fixed, each skipped check listed
  with its reason); the overlap taxonomy and the deferral note, cluster brief and cluster record
  templates; merges and deferrals only on the owner's decision, recorded with date and words.
  Validated by the facts run and the fixture tests only: a real review with the owner and the
  with-skill scoring have not run yet.

### Changed

- epic-planner: the portfolio review is the one separate session kind, beside the one
  shaping-and-planning session; the planner still refuses to commit and advises the commit.
  `epic-planning` and `spec-stewardship` name the new skill in their boundaries.

## [4.3.0] - 2026-12-17

### Added

- docs: `docs/environment/orca-bot-guide.md`, how to work with the skillery bot (your part, what it
  picks up, when it needs you), and `docs/environment/orca-bot-new-project.md`, how to set up a
  delivery bot for another repository.

### Fixed

- epic-delivery: the roadmap lead no longer stalls silently on a stale `## Open` blocker (#694). `check-handover.py` refuses Open lines the stage's own merge resolves or that point to `tasks.md` todos; `lead-precheck.py` names each held-back EPIC and its reason on stderr (`<id> live: <reason>`); `roadmap-lead.md` has the lead clear a line that only waits on a merged PR and raise any other once per EPIC to the owner. Consumers pin a tag: raise it
- roadmap: the generated `roadmap.html` is titled `<repository name> roadmap` (the part of `repository:` after the slash; `roadmap` without one), not `skillery roadmap`, in every consuming repo. Also on the page: a wider EPIC column, a bold percentage in each group heading, an initiative's notes as a tooltip on its heading, the reading key above the groups and a second set of expand/collapse buttons at the bottom. Consumers pin a tag: raise it, then run `skillery-roadmap --repo .` and commit the page
- epic-delivery: `check-handover.py` finds a delivery `D-n` in `evidence/decisions-log.md` as well as `design.md` (#679), and accepts the regenerated roadmap pages in the note's commit (#680)
- docs: the roadmap lead's prompt in `docs/environment/orca-bot.md` records a delivery `D-n` in `evidence/decisions-log.md`, as `epic-delivery` says, not in `design.md`
- epic-delivery: the lead precheck uses the installed `skillery-roadmap` package when the watched repo has no `tools/roadmap`, and takes `--roadmap-cmd` (S-7); the lead automations are named and prompted after the repo, and the docs show one bot serving several repos (S-8)

### Changed

- skills, agents: the descriptions of 44 skills and 18 agents are cut to 250 characters or fewer, each keeping its `Not for` or neighbour clause, to shrink the listing every session loads (`openspec/changes/archive/2026-12-17-context-economy`); one trigger probe added for `vault-planning`; measured with paid probes: the skillery start-up is 1,783 tokens lighter (30,335 to 28,552), the bot's connectors key showed no effect in the probe, and the bot's median stays to be recorded from sessions after 2026-12-18
- workflows: every phase of the release, documentation, devops, architecting and modelling workflows names a real opponent (a covering `cold-reader` read or `{human: developer}`), and the adversarial reader also runs where a methodology skill places a phase read (`openspec/changes/phase-opponents`)
- epic-planning: a draft plan pull request no longer starts planning; the bot merges it once the
  owner marks it ready.
- tests: `make test` and CI run the suite in parallel (`pytest -n auto`); locally about 4 min to
  under 1 min.

## [4.2.1] - 2026-12-17

### Fixed

- roadmap lead: the precheck failed on every run (exit 2), so the bot started nothing. It loaded the
  roadmap code from the checkout it was given, which may be on another branch or behind; it now loads
  it from `develop` as fetched. The rendered precheck now runs with the checkout's `.venv` Python,
  which has PyYAML, and falls back to `python3`. `lead-automation.py` no longer prints
  `--workspace`, which Orca 1.4.312 refuses with `--bot`. On upgrade: run `make install` in the
  checkout the precheck reads, then re-create the two *Roadmap lead* automations
  (`docs/environment/orca-bot.md`).

## [4.2.0] - 2026-12-17

A MINOR release: the roadmap lead and branch discipline, the workflow contract, skill types, the
agent contract, the lint contract, lean shaping and planning, and the scenario runner. No skill,
agent or bundle that installs from `releases` is removed or renamed.

Upgrade notes:

- **Bundle installs now bring core.** A bundle declares the bundles it requires, and the generated
  `plugin.json` files render them, so installing a non-core bundle installs `meaningfy-core` with it.
- **Skill authors:** declare `metadata.type` on every skill; `metadata.invocation` and
  `metadata.posture` are retired and `make lint` reports them (details under Changed).
- **Orca users:** install the new hooks and the "Roadmap lead" automation after this release
  (`docs/environment/orca-bot.md`), then remove "Next stage after merge" and "Plan shaped EPICs".
- **Contributors:** run `make worktree-setup` once in each new worktree.

### Changed

- workflows: the workflow schema is defined once in core (`workflow.schema.yaml`), the navigator validator is pinned to it by tests, and every phase of the 9 default files states `loads`, `proponent`, `opponent`, `model` and `next`, with `decisions.escalate` per file; the five phase-contract checks of `make lint` are blocking; a review entry may be `{"same_as": "<appetite>"}`; `jsonschema` is a dev dependency. Installing a bundle now installs core and the bundles it requires (`openspec/changes/workflow-contract`)
- scenario runner (stage 4): a budget stop is `stopped` and ends the batch; `run --keep <dir>` keeps a scanned copy of a run's work, git log and transcript, never the login; `check-scope.md`, the builder brief and `formal-reasoning` carry the evidence-scope verdict lines, with two scenarios for the verifier and the implementer.
- scenario runner (stage 5): `shape-lint-size` has its first `baseline.json` (3 runs, score 1.0); `small-plan-one-task` now allows `python3 -m pytest` but its confirming run still scored 0.0, so it takes no baseline (D-40); the live deny probe and the Langfuse upload are skipped until `A-4` and OQ-3 are answered.
- scenario runner (stage 6): the check-scope measurement did not run, because three commits of other changes touch the ten files that *before* and *after* may differ in (D-43), so no spend under `A-3` and every line of the `6c68f77a` entry ("A pass now says what it covers") stays as it is, "not measured" (D-44).

- epic-planning, epic-delivery: shaping and planning run in one session (the planner asks the owner for `/compact` at the boundary); the proposal, design and tasks templates follow fixed skeletons in `epic-planning`'s new `references/plan-shapes.md`; delivery decisions go to `## Delivery decisions` in `evidence/decisions-log.md`, no longer to `design.md` (`openspec/changes/lean-shaping-planning`)
- clarity-gate, repo lint: one budget covers `proposal.md`, `design.md` and `tasks.md` together (`skills/clarity-gate/assets/change-budgets.json`), checked by the new `change_budget`; `plan_lint` fails a status banner, a "superseded" note, a history marker and an unresolved `D-n`; the gate gains item 14 *Necessary* and no longer states an item count; `tools/migration_facts.py` proves a rewrite kept every fact. The design-only check `design_budget`, `design-budgets.json`, `.design-budget-exempt` and `.lean-migration-pending` are removed, and the active changes were rewritten to the lean shape (`openspec/changes/lean-shaping-planning`)
- **BREAKING for skills that declare the old keys:** every skill now declares `metadata.type` (`methodology`, `practice`, `policy` or `template`), a blocking check (`skill_type_declared`); `metadata.invocation` and `metadata.posture` are retired and the check reports them. Description caps follow the type (320 for methodology and practice, 200 for policy and template), and the skill template and the method docs say so (`openspec/changes/skill-types/design.md`)
- guardrails and rule-learner: a stage merge inside an EPIC no longer has a session-hygiene rule of its own; the idle bullet says a gap past the cache's lifetime is a reset point and a lead with nothing to do ends its turn. The flow-delivery text test now forbids the compaction-at-merge phrases.
- the adversarial reader (R1, R2): the author takes a piece's criteria from the owning skill's Review profile and drafts at once, with no confirmation question first; the criteria travel with the draft and the owner corrects them on receipt. A scheduled run starts the reader and never sends, and marks the draft *unread* when none can start. A profile may name several roles, read in one batch. Changed in `guardrails`' reader reference, `proposal-writing`, `contract-practice`, `executive-communication`, the post profile, `proposal-writer` and `sales-agent`, with CHK-159..CHK-162 and their scenarios; a text test (`tests/test_reader_criteria_text.py`) forbids the old wording.
- an initiative is shaped and planned on one branch, each EPIC delivered on its own; stage merges keep the branch; notes live in files
- roadmap: an EPIC with a checked task now reads `deferred, stage k of m` when it is in the `deferred-epics` group and `waiting for <ids>, stage k of m` when an EPIC it starts after is not archived, instead of `delivering`. Only `delivering` gives a chip the state `build` and the Gantt bar `active`. Derived from the group and the archive; the yaml gains no status key. EPIC `roadmap-status-label`.
- roadmap: the roadmap is reorganised into six lanes by purpose, and `roadmap-lead` and `scenario-runner` are set to critical priority (`openspec/roadmap.yaml`, both pages regenerated)
- commercial-portfolio: the offer catalogue is a portfolio index (offer, package, document location, status); a price comes only from the package document, never from an approved range, and `sales-operations`, `sales-agent` and `docs/environment/sales-agent.md` read it from there, so a price no package document states is "ask first" (`openspec/changes/commercial-portfolio`)
- agent-contract: every catalogue agent states Goal and Stop, `agent_iteration_contract` is blocking, the agent frontmatter has a schema with a lint check, and `role_agent_or_reason` replaces `role_inventory_report` (a role row may carry `no_agent_reason`) (`openspec/changes/agent-contract`)
- lint-contract: every lint check row names its requirement id and level and has a pass and a fail fixture; `probe_coverage` replaces `trigger_probe_report` (`openspec/changes/lint-contract`)

### Added

- epic-delivery: `scripts/lead-automation.py` prints the two `orca automations create` commands of the "Roadmap lead" automation (a merged pull request and an hourly tick, one precheck, one prompt that names `roadmap-lead.md`); `docs/environment/orca-bot.md` now holds that automation and "Fix failed CI on a stage PR", the install order (create the new ones, then remove "Next stage after merge" and "Plan shaped EPICs"), the Worktree Location setting and `make worktree-setup` as the repository's Orca setup command; the owner's `@manual` acceptance scenarios are `tests/features/roadmap-lead.feature`; rule P-0012 now names one worktree place per tool (`.worktrees/<id>` for git, Orca's folder for Orca)
- meaningfy-git-workflow: `make worktree-setup` links `.venv` and `node_modules` from the main checkout, configures the `roadmap` merge driver and installs three merge hooks (`pre-merge-commit`, `post-merge`, `pre-commit`), so a merge of two branches that both regenerated `docs/development/roadmap.md` and `roadmap.html` raises no conflict and the merge commit carries the regenerated pages; a generator error stops the merge, a foreign hook is never overwritten, and a second run changes nothing (`.gitattributes` names both pages `merge=roadmap`).
- epic-delivery: the Orca bot's two hooks, `stage-feed` (the merged stage's hand-over at the coordinator's first prompt) and `stage-gate` (one hold at the stop when the stage pull request has no valid hand-over), both on the one `check-handover.py`; `docs/environment/orca-bot.md` records the bot's soul, settings, hooks block and three automations; `epic-planning` ends shaping with a draft pull request titled `EPIC`; install the hooks after this release (`openspec/changes/hook-driven-sessions`)
- roadmap: `python -m tools.roadmap next [--json] [--repo PATH]` (also `skillery-roadmap next`) prints the items a lead may start now: `ready` for a gated, non-deferred EPIC whose dependencies are archived, `next` for a delivering EPIC whose hand-over names an unchecked task, `close` for a delivered EPIC awaiting acceptance; it writes nothing (`openspec/changes/roadmap-lead`, stage 3)
- roadmap: the markdown page shows the priority groups like the HTML page: under each initiative one `###` heading per non-empty group with its EPIC table or issue list, then "Implemented EPICs"; issues without an initiative sit under "General". Counts read "1 EPIC" and "1 issue", not "1 EPICs".
- roadmap: the generator is installable and callable from any repo with an openspec spine: `pip install .` (a `pyproject.toml`, package `skillery_roadmap` from `tools/roadmap/`) gives `skillery-roadmap [--repo PATH] [--format md|html|both] [--out FILE] [--base-url URL]`. `--out` writes one file (one format, e.g. the self-contained HTML page); links into the repo are rebased to where it sits, or prefixed with `--base-url`. `python -m tools.roadmap` and `make roadmap` are the same command with the committed pages' defaults; the schema ships in the package as a link to the one source in `openspec/schemas/` (`tools/roadmap/README.md`).
- roadmap: `make roadmap` also writes `docs/development/roadmap.html`, a self-contained page (one inline script, no external font or file): a row per EPIC, a column per wave, a chip per stage from its `tasks.md` (done, being built, ready, waiting), progress figures, and the buttons "Expand all groups" and "Collapse all groups". `openspec/roadmap.yaml` now defines the priority `groups` once (critical, normal, tickets and issues, deferred EPICs, deferred issues); the page shows them inside each initiative, hiding the empty ones. An initiative gives its EPICs a default `group`, an EPIC may name its own, and a new `issues` list holds tickets that have no change folder: each names its `group` and its `initiative` (none puts it under "General") and may carry a GitHub `number`, linked when the file names the `repository`. Archived EPICs leave their group for a derived, collapsed "Implemented EPICs" group of their initiative, and an initiative's notes and branch sit at the top of its fold. `make roadmap` fails on an EPIC or issue without a group, in an unknown group or in a group of the other kind, and on an issue of an unknown initiative. Notes are derived, never typed: each EPIC row shows the first paragraph of the `## Done` section of its `handover.md` (open or archived, cut at 200 characters), and an "Archive log" lists every archived change newest first, dated by its archive folder name. the roadmap tools live in the package `tools/roadmap/`: `derive.py` derives the view, `page.py`, `page.css` and `page.js` only present it; `make test` fails when either page is stale.
- **A pass now says what it covers.** `test-strategy` has a new reference, `check-scope.md`: what to
  ask before you rely on a check, how to score work that was tuned on a sample, how to settle a
  disagreement with a reference tool, and, for twelve activities from code to contracts, what a pass
  misses. Subagents now report what they substituted, builder briefs name the source a task follows,
  and the stage checker fails a replaced mechanism or a gate result older than a change to what
  it covers.
- Added: `omitClaudeMd` (boolean) in the agent schema, allowed only on `delegated` agents and checked by `agent_frontmatter`; no agent sets it (the measurement waits on the spend freeze); the dispatch contract docs name Goal and Stop (`openspec/changes/agent-contract/design.md#d-8`)
- Added: an advisory lint check `agent_mcp_deferred` (BU-5): an agent that lists an MCP tool lists `ToolSearch`, except the `lawyer` safety allowlist; `sales-agent` and the `sales` role gain `ToolSearch` (`openspec/changes/agent-contract/design.md#d-6`)
- Added: a lint check contract (registry row with requirement id and level, a pass and fail fixture pair, a JSON report), documented in governance "Adding a check" (`openspec/changes/lint-contract/design.md#the-check-contract`)
- Added: a pull request names its change folder, checked by pr-trace
- guardrails: a requirements catalogue (`assets/requirements.yaml`, 51 ids: the four skill types, the meta principle MP-1..MP-4, R1, R2 and the skill, bundle, core, skillery, check and linter requirements) with a structural test. R1 now says a model spend is always escalated and nothing is spent until the owner accepts; R2 replaces the four-eyes bullet. SK-5..SK-8 and BU-1..BU-5 are proposed, awaiting the owner.

- `docs/development/token-economy.md`: why the method is cheap, its target shape, how each rule is kept and the reasoning, citing requirement ids only; the method gains principle 13 "One session, one goal" and two Definition of Done lines (the iteration contract, scenario evidence), and governance points to the catalogue.
- roadmap: `openspec/roadmap.yaml` holds the order and grouping of every EPIC (checked by
  `openspec/schemas/roadmap-schema.yaml`), and `make roadmap` generates
  `docs/development/roadmap.md` from it and the change folders: derived positions, a dependency
  graph and a dateless appetite view. `make test` fails on a stale page, an unlisted open change,
  a cycle, or a `Starts after:` line that disagrees with the file.

- phase-opponents (stage 1): a methodology skill may place an adversarial phase read, so the adversarial reader (section 7 of `guardrails`' reader reference, the `adversarial-reader` agent's description and input) is no longer only for pieces that leave the company; four `@manual` acceptance scenarios, two reader scenarios, two probes and `tests/test_phase_opponents.py`. Stage 1 of the change is delivered; the change stays open (`openspec/changes/phase-opponents`)
- roadmap-lead (stages 1 to 7): the tooling of a roadmap lead that picks the next startable item and works a stage: the branch census (`make branches`, printed at session start) that classifies duplicate, prefix, archived and orphan branches and reports unpushed, dirty and merged task branches; `worktree_claim.py` (take, release, show; a claim is taken over only over a clean tree); the lead's precheck, which refuses fork plan PRs and a stage merge while the hand-over note has an open question; and `closeout.py`, which removes an archived EPIC's worktrees and branches and refuses whenever that could lose work (unmerged or unpushed work, a dirty tree, another session's live claim, detached work), with `--dry-run` and an idempotent re-run (`skills/meaningfy-git-workflow/references/branch-lifecycle.md`, `openspec/changes/roadmap-lead`, `openspec/changes/branch-discipline`)
- scenario-runner (stages 1 to 3): the spike, the `compare`, `accept` and `affected` commands, the scenario upload and the delivery-scenario score (`openspec/changes/scenario-runner`)
- bundles: each bundle's `plugin.json` renders the bundles it requires, so installing a bundle installs core and the others it needs
- epic-planning, epic-delivery: the PLAN checks are blocking, and a stage merge is refused while the roadmap pages are stale

### Fixed

- tests: the rulebook and navigator tests no longer leave a `rulebook-home` or `nav-*` folder in `/tmp` on every run (thousands of them used up the inodes of `/`); the rulebook test removes its folder at exit and five navigator tests create theirs through a helper that deletes them (`fix/test-tmp-leak`)
- roadmap: stale `roadmap.md` and `roadmap.html` regenerated, and the merge-ready check no longer lets a stale page through (`fix/roadmap-pages-stale`)
- scenario runner: a kept copy is scanned for every login token and deleted, even behind a read-only folder, and the scan fails closed; the kept-folder walk no longer needs `Path.walk`, which Python 3.11 lacks; a partial repository override must declare `extends`
- pr-trace: it diffs the test merge commit, not the old base, and the validate workflow installs `hypothesis`
- epic-delivery: `merge-ready.sh local-gates` refuses a head whose roadmap pages are stale, so the hand-over commit carries the regenerated pages and `develop` stays green after a stage merges.
- stage-check: gate evidence from an earlier commit stands when no file the item covers changed
  after it; the check no longer asks for the head of the diff range, which failed every stage with
  two tasks (`openspec/changes/evidence-scope/design.md#d-3`)
- the roadmap schema ships without a symlink

## [4.1.3] - 2026-12-14

### Fixed

- navigator: the in-app module still did not load in 4.1.2. The engine allows `$` only as a call,
  `$.noun.event(...)`; passing `$.fs` whole is refused. The two repository readers in `io.ts` now
  build their file port from three `$.fs` calls, and a test fails if `io.ts` uses any `$.noun` as a
  value. Nothing to do on upgrade; run `/reload-plugins`.

## [4.1.2] - 2026-12-14

### Fixed

- navigator: the in-app module still showed "its hooks module did not load" in 4.1.1. The engine
  refuses a `$` passed to a helper bound as a function expression (`const port = ($) => $.fs`);
  `io.ts` now passes `$.fs` directly. Nothing to do on upgrade; run `/reload-plugins`.

## [4.1.1] - 2026-12-14

### Fixed

- navigator: the in-app module now loads (4.0.0 and 4.1.0 showed "its hooks module did not load").
  It imported files that use `node:` modules, which the engine refuses; it now uses the engine's own
  file access, and a test fails if any file it reaches imports anything but relative files and
  `claude-code`. Nothing to do on upgrade; run `/reload-plugins`.

## [4.1.0] - 2026-12-14

Highlights: delivery runs one session per EPIC, and the opponent roles are named agents.

- **Changed behaviour, read before updating:** the navigator mode now defaults to loose. A
  repository that relied on the strict default adds `docs/navigator/epic-delivery.workflow.json`
  with `"mode": "strict"`.
- The agent `checker` is now `verifier`; the new agents `plan-attacker` and `gate-runner` take the
  planning opponent roles. The workflow role token `checker` is unchanged.

### Changed

- `rules.py load` prints a playbook of more than 600 words as its headings and path, not its whole
  text, so a long playbook no longer fills every session of its activity. Add `--full-playbook` to
  print it whole; short playbooks and `--brief` behave as before. Nothing to do on upgrade.

### Added

- Navigator role rules: a subagent's `pkill -f` or `killall` is refused, also inside `timeout` or
  `bash -c`, and a spawn with no model or a sandbox bypass outside the role's commands gets a
  warning. A repository may replace a role's denied commands in `docs/navigator/role-inventory.json`.
  Nothing to do on upgrade; see [Navigator](docs/modules/ROOT/pages/bundles/meaningfy-navigator/navigator.adoc#the-role-rules).
- Test control for parallel sessions: a builder subagent is refused the heavy lanes (`make test`,
  `make validate`, `uv sync` and others) and told to run `make test-changed`; `no-poll-loops`
  refuses waits built from `tail`; `scaffold.sh --test-queue` gives a Python project a shared test
  queue, a `make test-seed` and a testmon-selected `make test-changed`, with a lane-check test.
  Existing projects change nothing unless they rerun the scaffold with the option.
- EPIC delivery runs one fresh session per stage: after a stage merge the lead ends the turn and
  advises starting a fresh session from the hand-over note. `quiet-gate.sh` wraps a gate command and
  prints one `PASS` or `FAIL` line with the commit and the log path, so a gate costs a few lines of
  context. `validate.yml` runs nightly and opens one issue (or comments on the open one) when it is
  red. See [Workflows](docs/modules/ROOT/pages/development/workflows.adoc).
- Fewer fresh contexts per EPIC stage: planning pastes each task's impact lines into `tasks.md`, so
  delivery runs no impact; consecutive small-marked tasks go to one builder; from MEDIUM a narrow
  verifier reads only the fix diff, the accepted findings and the brief items, because the
  correctness lens now checks traceability; the tester names the proving test per invariant and the
  post-hoc test sort is gone. For an installer, stages cost less context and no setting changes.
  Nothing to do on upgrade.
- Cheaper plan attack and gate run: the agent `checker` is now `verifier` (the workflow role and the
  `checker` result line keep their names), and two Sonnet agents, `plan-attacker` and `gate-runner`,
  take the plan attack and clarity-gate run 1 off the large model. `code-reviewer` drops its unused
  Serena tools, `team-lead` drops its GitNexus and Serena tools, and `implementer` can take a task
  list. The one thing an installer may notice: a pinned `meaningfy-building:checker` spawn must
  become `meaningfy-building:verifier`.

### Changed

- **Navigator is loose by default (changed default, BREAKING for repositories that relied on strict).**
  With no workflow file, or files that name no mode or only `loose`, navigator now only warns. A repository
  that wants the refusals adds `docs/navigator/epic-delivery.workflow.json` with
  `{ "name": "epic-delivery", "extends": "epic-delivery", "mode": "strict" }`. A file that cannot be read,
  or two files that disagree, still keep the repository strict; `navigator: strict` still switches one session.
- **BREAKING for repositories that relied on the refusal:** `merge-ready.sh local-gates` no longer
  refuses a merge because a CI check is red; it prints the CI state as advice. Add `merge-on: ci`
  to the repository's rules to restore the refusal.

### Fixed

- `session-retrospective`: the Langfuse report has a new query, Q3c, with cost per model split
  into main thread and subagents, so a lead or a spawn that runs on the most expensive model shows.
- `make lint` now reads the declared appetite of an EPIC (the first size word of `## Appetite`), so
  "LARGE. Not VERY LARGE" is checked against the LARGE `design.md` budget, not the VERY LARGE one.
- `test-suite-care`: `phase_times` appends to its output files, so a `make test` with several
  pytest sessions keeps every session's timings; use a fresh output folder per run.
- `epic-planning`: step 6 now says one subagent writes the spec deltas at LARGE and above, and an
  inline write there is recorded as a decision in `design.md`.

## [4.0.0] - 2026-12-14

**Upgrading from 3.25.** Five changes need your action or a decision. Read the BREAKING entries
below for the detail.

- Navigator strict mode: it is now the default and refuses every over-sized or over-ranked spawn;
  to opt out, type `navigator: loose` or add a `"mode": "loose"` workflow file to your repository.
- Workflow gates: a command gate in your own workflow file now only triggers; change it to a `check`
  gate for it to guard anything, and run checks with `node <plugin>/mods/navigator/gate.mjs`.
- Team lead: it no longer asks before a commit, push, pull request or merge; to be asked again,
  say "ask before each commit and merge for `<id>`".
- Navigator display: the status line, band and buttons are gone; delete any display settings you
  kept, as `config.json` is now `{}`.
- Node: the navigator needs Node 23.6 or later; upgrade Node, or guarded actions are refused.

### Changed

- **BREAKING: reviews run through three lenses, and fewer runs.** `meaningfy-code-review`'s five
  lenses become `correctness`, `design` and `security`: L1 is `security`, L2 is `correctness`,
  L3 to L5 (and any group of them) are `design`, L1+L2 is `correctness` plus `security` on a named
  surface or risk, L2+L3 is `correctness`+`design`. Every stage gets one `correctness`+`design`
  run. From LARGE up a small stage (150 added lines or fewer outside `tests/` and `docs/`,
  Markdown counted, no risk, no security surface, not the last stage) gets none; the checker still
  runs. The last stage from MEDIUM up gets the epic-end set in its place. A security surface gets
  the adversarial tester, and the checker checks the PR's security-surface line. A recorded risk
  gets the deep review, three runs. A report keeps at most five Warnings. A workflow override
  that still names L1 to L5 is reported invalid with this map: rename its lens ids. The lead no
  longer asks you to sign off the test scenarios.

- **The lead runs on Sonnet by default and is offered a compaction sooner.** The `team-lead`,
  `system-architect`, `conceptual-modeller`, `devops-engineer`, `lawyer`, `release-manager` and
  `technical-writer` agents now declare `sonnet`. `guardrails` §5 says which model to start a lead
  session on: Sonnet for TINY to MEDIUM, Opus for LARGE planning. A Sonnet lead hands a hard call
  to one Opus subagent. The hand-over note's Prompt names the model for the next session. The
  navigator now offers a compaction at 100k tokens instead of 150k, still only at a safe point. To
  run a lead on Opus anyway, start a new main session on Opus (`claude --model opus`).

- **BREAKING: the team lead no longer asks before a commit, push, pull request or merge.** In
  `epic-delivery` the lead now holds that grant by default for the EPIC it delivers. Your
  repository's merge policy still decides when a merge is earned: `merge-on: ci`, the default,
  still waits for every CI run on the head commit. To go back to being asked, say "ask before each
  commit and merge for `<id>`" for that EPIC. While building, the lead asks only for a scope change
  or a breaking change to a public interface. Every other choice becomes a `D-n` with its undo,
  which you read in the PR after the merge. A stage that cannot finish stops and leaves a hand-over
  note. It does not ask. Planning (`epic-planning`) now ends with one decision round that holds what
  delivery used to ask.
- **One session runs an EPIC from its first stage to its archive.** After each stage merge, the lead
  offers `/compact` on the hand-over note and goes straight on to the next stage. You no longer
  paste a prompt between stages. `guardrails` session hygiene and `rule-learner`'s session warning
  follow the new rule. The old "Validation review" session is now the occasional **Assessment**
  session. It covers the roadmap, clean-up, the retrospective and the validation review, and it
  never routes work to another session.
- **EPICs wait for EPICs, never stages for stages, and tasks stay small.** A proposal now carries
  `Starts after: <id> archived | none` (the `meaningfy` schema's template). The planner splits a
  task that touches more than `task_max_files` files, carries more than one behaviour or has a HIGH
  impact. Each builder brief carries exactly one task. Three keys are new in `guardrails`'
  `session-thresholds.json`: `task_max_files`, `task_target_minutes` and `task_target_tool_calls`.

- **BREAKING: the navigator is strict by default, and refuses every over-sized or over-ranked
  spawn.** A subagent spawn over the appetite's review set, or one asking a model above yours, is
  now refused in strict and loose mode alike. It is no longer moved to your model, and it cannot be
  accepted. The refusal names the allowed number or model, so Claude retries on its own; you are
  asked nothing. A refused spawn does not count towards the review set. A model Navigator cannot
  rank (missing from `model_rank`, or no thresholds file) is refused too, and Claude retries
  without one. Strict mode is the default in every repository and depends on the workflow's new
  `stage` field. In a building workflow (EPIC delivery, and any workflow without the field), a
  commit, a ship (a push to `main`, `master` or `develop`, a ready or non-draft pull request) or an
  archive whose check has no result, or whose result failed, goes through with a warning. The
  warning is written to the change's `deviations.md` as `warned:<key>`, which accepts nothing, so a
  merge or a publish still refuses. Claude lists it in the PR body and the acceptance demo. In a
  shaping workflow (EPIC shaping, architecting, modelling) or an operating one (DevOps), the same
  action is refused, and so is a command that needs an unanswered consent card. The refusal does not
  tell Claude the way out; you get the exact `navigator: accept …` or `navigator: loose` line.
  Claude may not write `docs/navigator/`, `deviations.md` or the plugin's own files in strict mode.
  **To opt out:**
  - For one session, type `navigator: loose` (or `/navigator mode loose`).
  - For a repository, add a workflow file that names `"mode": "loose"`, for example
    `docs/navigator/epic-delivery.workflow.json` with
    `{ "name": "epic-delivery", "extends": "epic-delivery", "mode": "loose" }`.
  - To waive one failing check, type `navigator: accept <key> "<reason>"`. A check's key ends in
    `@<tree>`, so the waiver covers that exact content only.
  - To change what a check runs, override the gate's `run` in a `docs/navigator/` file that
    extends the workflow. This repository's own files run `make validate` for `full-gates` and
    `docs-gate`.
  - If the navigator itself fails during a guarded action in a repository with `openspec/` or
    `docs/navigator/`, the action is refused; start the session with `NAVIGATOR_DISABLE=1`, or set
    the repository loose.
- **Workflow gates are now checks the runner records (BREAKING for workflow files).** The gates that
  guard shipping, merging, publishing and archiving were commands you typed; a typed command, even
  `echo make validate`, no longer passes them. A gate now passes only on a result for the exact
  content of the tree, recorded by `node <plugin>/mods/navigator/gate.mjs <workflow>/<gate>`; the
  reminder names that command, and committing the same content keeps the result. This covers four
  workflows:
  - **Release:** `validated` runs `make validate` and guards ship, merge and publish; the new
    `approved` gate reads the pull request's review decision live and guards the merge.
  - **EPIC delivery:** `full-gates` runs `make check-all` and guards ship and merge; `acceptance`
    (`evidence/acceptance.md`) and `openspec` (`openspec validate <change> --strict`) guard the
    archive. A delivery still ships and merges one pull request per stage, before the demo.
  - **Documentation:** `docs-gate` runs `make build-docs` and guards ship.
  - **Modelling:** `generate` runs `make generate-models` and guards ship.
  Other gates of these workflows (such as `cut`, `merged` and `published`) stay as triggers that
  guard nothing. A project that wrote its own workflow file with a command gate keeps it as a
  trigger; change it to a `check` gate for it to guard anything. A failed check also stops the
  lead's turn from ending once.
- **The navigator needs Node 23.6 or later.** Its hooks run with Node's built-in type stripping. On an
  older Node the hook cannot load, so a guarded action in a repository with `openspec/` or
  `docs/navigator/` is refused as an engine error; with no Node the hooks cannot run and guard
  nothing.
- **The merge policy is in the manual.** *Working with agents* now explains `merge-on` and
  `ci-lanes` with the one line to put in your `AGENTS.md`; the navigator page says that navigator
  does not read that line. The `merge-policy` spec is now part of the living specs.

### Removed

- **BREAKING: the navigator's display is gone.** The status line, the band and the buttons are
  removed, with their settings and the `band` and `line` verbs. The navigator's `config.json` is
  now `{}`, so you have no display settings left to set; delete any you kept. The navigator speaks
  through hook messages instead: a refusal or warning reaches Claude as the tool's reply and you as
  a message; the start of a session and each prompt carry a reminder of the phase and its checks;
  and when the phase, a check or the stage changes, Claude gets one progress line (change, phase,
  stage n of m, tasks, checks passed, failed and open, the next step), which it shows as a card in
  Orca and as one line elsewhere. `/navigator` keeps `validate`, `check`, `accept` and `mode`, and
  shows the last refusal when typed alone.

### Added

- **See what each review lens cost and caught.** `session-retrospective`'s `epic_report.py` now
  writes `review-cost.tsv`: per epic, stage, role and lens, the runs, tokens, estimated cost,
  findings, accepted and Critical counts. `signals.txt` gains a `REVIEW COST` block with recall per
  lens and a `RECALL MISS` or `SKIP MISS` line for each Critical found after the review. Pass
  `--evidence <change>/evidence/review-cost.md` to count result lines kept in a change's evidence.
  Before archiving an EPIC, the lead copies its rows into `evidence/review-cost.md`, counts only.
  Result lines gain `critical=<n>` and the lead's `role=late` form (`epic-delivery`).
- **Ask which skill serves a goal.** The new `skill-orchestration` skill, in `meaningfy-core`, names
  for a goal the Meaningfy skill that owns the work, the external skill that may help, when to use
  it and the Meaningfy rule that wins over it. Ask "which skill for preparing a negotiation?".
  The Meaningfy rules reach the agent only through this question or a Meaningfy skill: if you
  name an external skill yourself ("use negotiation to …"), it loads alone and nothing checks its
  advice against our rules, so ask the question first.
- **One role inventory for every agent.** `skills/guardrails/assets/role-inventory.json` replaces
  `model-matrix.json` and holds each role's model, effort and tool ceiling. The lint
  `role_inventory` fails when an agent's model, effort or tools differ from its row. `effort` is now
  a field of agent frontmatter (`checker` and `ops-watch` run at `low`, `implementer` at `medium`).
  `make skill-inventory` renders the activity table in `activity-tools.md` and a new page,
  `docs/development/agent-roles.md`, with the role table.
- **Subagents get their rules at their start.** The `rules-first` mod now gives a subagent whose
  role has a rules activity in the role inventory (`implementer`, `code-reviewer`, `checker`) the
  rule lines of that activity when it starts, under `Rules (rules-first):`. The lead pastes rules
  only for other agents or another activity; the builder card's Rules line says so.
- **Audit how subagents ran.** `agent_audit.py agents --inventory <path>` (in
  `session-retrospective`) counts per agent type the runs and models, writes by Bash against Edit
  and Serena, sandbox bypasses, whether rules came at the start, and each Opus run outside its
  role; counts only, never text.
- **`implementer` and `code-reviewer` read Serena diagnostics.** After editing, the implementer
  checks a Python file with `get_diagnostics_for_file` and reports what it fixed and left; the
  reviewer turns a diagnostic the change introduced into a finding. `project-setup` now scaffolds a
  `[tool.pyright]` table in `pyproject.toml` so the diagnostics match the project.
- **Skills and agents point to their external help.** The 18 Meaningfy skills and agents that own
  a goal with external help now say, where it applies, that `skill-orchestration` names it. The
  sales skills no longer restate Voss's or Hormozi's method; they point to `negotiation` and
  `hundred-million-offers` and keep every Meaningfy restriction on them. A skill in no routing row
  is now told which file to add it to.
- **Offers, contracts, posts and client messages are checked before they reach you.** An offer, a
  contract, a post or a client message now starts from criteria you confirm, and the skill asks
  for an adversarial reader to read it before it is handed to you; a sales follow-up drafted with
  `sales-conversations` now points to the same check.
- **A check that every skill has a routing row (for contributors).** `make lint` gains
  `orchestration_coverage`, and the register can render one install command per external skill.
  Both stay silent until the `skill-orchestration` skill lands; nothing changes for installers yet.
- **The three disciplines ship with `meaningfy-core`.** `test-driven-development`,
  `systematic-debugging` and `verification-before-completion` are now our own skills, so you need
  no `superpowers` install. Our agents and skills point to them.
- **See which skill descriptions the model cannot read.** `agent_audit.py listing` (in
  `session-retrospective`) prints which skills show a description in Claude Code's skill listing
  and which show a name only. `docs/environment/setup.md` explains the 1 % budget and the
  `skillListingBudgetFraction` setting.
- **The rule steward reminds you and runs weekly.** At rule load, with Langfuse set up, a nudge tells
  you when the last steward report is over 7 days old; `rule-steward` has a weekly schedule to copy
  (`skills/rule-steward/references/schedule.md`).
- **Diligence: save effort on output, never on understanding.** `guardrails` gains a seventh
  guardrail type: read what the work touches, find the real cause and check the result before
  saying "done"; economy rules (minimal diffs, capped reports, fewer runs) apply to the output only.
  Every subagent brief now carries it, and the method's principles, the root `AGENTS.md` and
  `project-setup`'s `AGENTS.md` template point to it. A project scaffolded earlier can add the one
  line from the template under *How work runs here*.
- **You can now read why skillery has its own workflow engine.** `docs/environment/workflow-engine.md`
  follows one change through the navigator, says what it does not guarantee today, and compares it
  with LangGraph, with skill text or CI alone, and with other Claude Code workflow tools.

- **Import contracts are checked on every pull request.** A project scaffolded by `project-setup`
  gets an exhaustive import-linter `layers` contract over its package (import-linter 2.16), so a
  top-level module no layer lists fails `make check-architecture`. The same target now runs
  `scripts/quality/check_contracts.py`, which also fails an ignored import with no `DEC-n`, `D-n`
  or `ADR-n` comment on the line above it. In an existing project, follow *Adopting the shared
  checks* in `modernizing-existing-projects.md`; fix contracts that name a module that no longer
  exists first, because import-linter 2.16 refuses them.

- **Docs checks: Vale and three writer's checks** (#212 stays open). `technical-writing`'s verify
  phase runs Vale from the project's `.quality/` folder with three rules you marked against the
  house voice (a spaced em or en dash, undefined acronyms, passive voice); its findings go in the PR
  and never block. The docs stage also searches docs and bindings for a changed rule's old wording, runs the
  docs gate once on a planted bad page, and scrubs public pages for client and host names
  (`references/docs-checks.md`). The documentation family of `test-strategy` is now closed.

- **Every catalogue entry and testing-checklist item now names its checker** (#215). A "Checked by"
  value says which tool checks it: Ruff, Semgrep, import-linter, ls-lint, a make target, or
  review only, with the reason. A test keeps each entry honest. The new anti-pattern
  `AP-SPARQL-FROM-STRINGS` comes with its Semgrep rule, and `quality/README.md` lists every check.
- **PLANs now carry an `## Invariants` section** (#143). Each row names a rule that must always
  hold and addresses six write-path kinds: create, update, replace, delete, bulk or import, and
  internal, with a test per path. `epic-planning` asks for invariants in the interview, and
  `clarity-gate` fails a row that misses a kind; no accepted gap waives it.
- **Agents write only the tests a task needs** (#389). Testing-checklist rule 22 says to write one
  test per spec scenario, error-matrix row or rule branch, and stop. Rule 8 asks for a negative
  case per failure branch, not per rule. Rule 10 adds stateful tests and Schemathesis, and a
  property replaces its examples. The adversarial tester names the existing test that already
  proves an invariant before writing one, and reports a row per property. Coverage guidance and
  `bdd-gherkin`'s `Examples:` check follow. New projects get Hypothesis and Schemathesis.

### Fixed

- **A wrapped sleep loop is denied like a bare one.** `no-poll-loops` now reads the script of
  `bash -c`, `sh -c` and `zsh -c` as a command, and looks past `env`, `nohup` and `sudo`, so
  `timeout 120 bash -c 'while …; do sleep 5; done'` is denied too.
- **A merge grant may name your local full gates instead of CI** (#415). `epic-delivery` let no
  grant waive "merge only on green CI", so a lead told "don't wait for CI" had to break the skill.
  A grant may now name a green full-gates run on the PR's head commit as the merge condition; the
  lead records it, merges with `--admin`, and still stops on a red check. Right after a push the
  command may find no checks yet and refuse; the lead runs it again once the PR lists them.
- **`epic-planning` says who attacks and who gates the PLAN** (#417). Steps 7 and 8 cited a rule,
  P-0006, that no installed skill defines. They now state it: at LARGE and above one subagent
  attacks the PLAN and runs gate run 1; at TINY to MEDIUM you do both inline; gate run 2 is
  always inline. A new test keeps skills and agents from citing a repository rule id. When you
  ask for subagents, they attack the PLAN and run both gate runs at any appetite.

### Changed

- **Your repository says how a merge is earned** (#451, #395). Put one line in `AGENTS.md`
  or a rule: `- **Merge policy:** merge-on: ci | local-gates; ci-lanes: all | partial`. Say nothing
  and nothing changes but the merge command (below). `merge-on: local-gates` merges on the full-gates
  result pasted in the PR body when CI cannot run, and refuses if any file but the hand-over note
  changed since, a check ran red or a required review is missing. `ci-lanes: all` drops the second
  local full-gates run: CI on the head commit is that run. A grant may set `merge-on: local-gates`
  for one EPIC; this replaces the grant that names full gates (#415, above).
- **The merge waits for every run on the head commit** (#407). `epic-delivery`'s merge command is
  now `merge-ready.sh`, a read-only script that prints the head commit that may merge, followed by
  a visible `gh pr merge --match-head-commit`. It refuses on a queued run that fails, a cancelled
  run or no run at all, where the old watch-and-merge command could merge on one passing check.
- **An unattended session stops on your questions** (#412). In a scheduled or non-interactive run,
  a question that is yours stops the stage before the merge and waits under *Open* in
  `handover.md`, even with a merge grant. The lead goes on only when the PLAN or grant marks the
  item `reversible: <how to undo>`, and never for anything that leaves the company.
- **Skill descriptions are capped so they fit the listing.** An entry skill's description is at
  most 320 characters, a reference skill's 200, and all listed descriptions together 19,000.
  Each skill declares `metadata.invocation` (entry, reference or procedure).
- **Procedures are typed by you.** `rule-steward` and `session-retrospective` no longer fire on
  their own; type `/meaningfy-core:rule-steward` or `/meaningfy-building:session-retrospective`.
- **`superpowers` is optional.** Only contributors need it, for `writing-skills`. If it is
  installed, switch it off unless you contribute: its same-named skills duplicate ours.
- **A project's own review set needs no decision per change.** The `code-reviewer` agent now accepts
  several lenses in one run when the brief cites an active rule of the project's rulebook that names
  them (for example "one L2+L3 pass per stage"), as it already did for a `D-n`. If your project
  copied such a rule into a delivery decision of each change, cite the rule's id in the brief
  instead.

## [3.25.0] - 2026-11-29

### Removed

- **The opencode distribution is retired.** The catalogue now installs on Claude Code only.
  If you use opencode, pin `meaningfy-ws/skillery#v3.24.0`, the last release that carries it.
  What was removed, why, and how to bring it back: [`docs/environment/opencode-retired.md`](docs/modules/ROOT/pages/environment/opencode-retired.adoc).

### Changed

- **The gate ladder, and test sessions that do not collide** (#365, #364).
  - `test-strategy` now has the gate ladder: who runs which gate, which runs queue, and the seed's testmon traps.
  - `project-setup`'s testing reference keeps parallel test sessions apart: one compose project and free port per session, the container plugin loaded only in container folders, and lane conventions.
- **Fewer test runs in an epic** (#390, #393).
  - `test-strategy` says to run a check only when its result is uncertain.
  - In `epic-delivery`, the task gate is now the tests the change selects plus lint, types and architecture. It used to be the full gates.
  - T1 re-runs tests only when the outcome is in doubt, and T2 runs only the shared file's tests.
  - Builders working in parallel in one worktree run no test gate. The lead's full gates run the stage's tests once.
  - A project that wants the full gates per task keeps them by naming them as its task gate in `AGENTS.md`.
- **Rules learned in project repositories, moved into the skills that own them** (#368–#383):
  `meaningfy-git-workflow` resolves a generated-file conflict from its sources, keeps a binary
  model file on one branch at a time and rebases before each PR when sessions run in parallel;
  `cosmic-python` keeps technology-bound DTOs out of `models/`, adds OpenTelemetry logging practice
  and says which values belong in the settings model; `epic-delivery` pins a co-developed library
  to a release tag, never names the consumer in the library, and keeps builders out of the main
  checkout with absolute worktree paths; `spec-stewardship` reconciles `proposal.md` before the last
  merge; `guardrails` starts independent steps while a long run waits; `modelling-conventions`
  verifies reused vocabulary terms, adds the "fact stated twice" anti-pattern and reads "simpler"
  as smaller; `technical-writing` reuses specs, good passages and the existing example;
  `conceptual-modelling` makes generated diagrams the reference and updates the docs with the model.

## [3.24.0] - 2026-11-22

### Added

- **`ui-testing`**: rules for UI tests in Cypress or Playwright (#230). Nine rules with their
  sources, one line per tool, and the accessibility, browser and broken-screen checks; checklist
  rule 2 of `cosmic-python` now points to it.
- **`project-setup`**: `--ui-tool playwright|cypress|none` records a product's UI tool and writes its
  config, make target and `AGENTS.md` line (#230).

## [3.23.0] - 2026-11-22

### Added

- **Manual test scenarios are Gherkin features.** `bdd-gherkin` states that a check a person runs
  is a `.feature` tagged `@manual` in `tests/manual/`, with no step definitions and its runs
  recorded as evidence; `epic-planning`, the clarity checklist, `test-strategy` and the acceptance
  demo point to it, and the scaffold creates `tests/manual/` (#304).
- **The adversarial tester runs right after the riskiest task.** From LARGE up, the lead names the
  stage's riskiest task in Prepare and the tester runs on that task's diff right after its
  commit, again at Challenge only if the rest of the stage still needs it (#144).
- **A scaffolded repository's CI is light; its local gate runs in parallel.** CI runs the spec
  check and the linters only; `make check-all` runs its checks as separate targets with
  `make -k -O -j$(JOBS)`, and the PR body carries its result line (#197).
- **The devops engineer follows a repository's own instructions.** `devops-engineer` now loads
  `corpus-repository`, as the lawyer does, to read and follow the `AGENTS.md`, docs and checks of
  each infrastructure repository (#187).

### Fixed

- **Installs from `releases` work on Windows.** The release workflow publishes real files under
  `bundles/`, never symlinks, which git on Windows checked out as text files so no skill loaded
  (#176).
- **The navigator speaks plainly and keeps a change's gates.** Its warnings name a subagent by
  type and task and carry no config key; a change's passed gates survive a switch to another
  branch and back (#206, #207).
- **Workflow gates match their own phase.** The architecting workflow gated each phase on the next
  phase's artefact; the release runbook gains the validate step its workflow had (#225).
- **The lawyer no longer holds Overleaf write tools.** `lawyer` gets the Overleaf connector's
  read tools only and changes a contract through the repository's own git flow, as the contract
  repository requires (#194).
- **The lawyer's refusals are enforced, not only written.** A new `lawyer-refusals` hook in
  `meaningfy-legal` denies, for the lawyer only, a command that sends, signs or registers a
  contract, an Odoo command line or client, and any `mcp__odoo__*` tool, and tells him to ask the
  owner. His `Agent` tool now starts only `Explore` and `checker`. Both work on Claude Code only;
  on opencode the refusals stay prose, recorded in the compatibility gaps (#186).

## [3.22.1] - 2026-11-22

### Fixed

- **The merge step no longer merges a pull request without green CI.** `epic-delivery`'s
  watch-and-merge command gains a guard between the watch and the merge: the PR must list at
  least one check and every check must have passed. `gh pr checks --watch` exits 0 when a newer
  push cancelled the run, and a pipe after it hides its failure when no check is registered yet;
  in both cases the merge used to follow (#283, #337).
  Step 4 also groups the findings of all lenses by `file:line` before deciding them (#145).
- **A scaffolded project's `AGENTS.md` budget is enforced.** `project-setup`'s `make
  check-bindings` (run by `check-quality`) fails when `AGENTS.md` is over the figure in its
  first-line `size budget` comment, counted in characters as skillery's own lint does (#263).
- **`skillery-feedback` files a defect with the `bug` label**, the one the defect form uses; the
  `request` label now exists for the request form (#260).

## [3.22.0] - 2026-11-22

The five build stages of `skillery-performance-improvement`: the method spends fewer tokens per
turn without dropping a gate. No BREAKING change; every previous default is one flag away (the
five-lens review set, the full checklist).

### Added

- **A Langfuse usage report, and the series that compares skillery's cost over time.**
  `session-retrospective` gains `references/langfuse-report.md`: the eight queries that measure
  tokens, context per call, spawns and tool calls over a window, with their exact arguments, the
  pinned fields, the gates-passed source and the sanitation inventory procedure.
  `docs/practice/ai-coding/usage-reports/` starts the series with the 2026-11-22 baseline (6.9 B
  tokens in a fortnight, 96.5 percent of them cached context) and one machine's inventory. Stage 1
  of `skillery-performance-improvement`; the baseline's numbers are what the next stages are
  measured against.
- **Session hygiene decides in tokens, and a fixer has a bound.** `session-thresholds.json` gains
  `fresh_offer_min_tokens`, `compact_offer_tokens`, `context_warn_tokens` (the percent keys stay
  as the fallback) and `fixer_max_red_runs`; the navigator reads the token count from the session
  usage, prints the number and unit it used, and warns when one subagent runs the full gates more
  than the bound. `epic-planning` caps the question rounds by appetite, compacts once the proposal
  is saved and makes the fresh session per EPIC mandatory; `epic-delivery` bounds the fixer with a
  `blocked` report and lets the lead read `git diff --stat`; `rule-learner` flags a candidate rule
  that keeps a session past a stage boundary. Stage 2 of `skillery-performance-improvement`.
- **Verification scaled to the appetite.** The review set is data in `epic-delivery`'s workflow
  file: from MEDIUM up two grouped runs (L1+L2; L3+L4+L5) by default, five single lenses from
  LARGE up when the lead's mark carries `risk=recorded`; the navigator reads the mark and sets
  its over-spawn ceiling from it. `meaningfy-code-review` makes the grouped run its default and
  the five lenses the opt-in deep review. The lead applies a light chore itself (at most ten lines
  in files already read, `lead-fixed:` in the commit body), sends independent spawns in one
  message, ends every brief with the report shape, merges checker and cold reader when no how-to
  page changed, and runs GitNexus at two points of a stage; `implementer` and `code-reviewer`
  lose the GitNexus tools; the tester is opt-in. P-0006 is scoped by appetite. Stage 3 of
  `skillery-performance-improvement`.
- **The delivery workers start lighter, and a model per role.** `guardrails/assets/model-matrix.json`
  maps each role to a model and `make lint` holds every agent to it (`code-reviewer` and
  `infra-reviewer` move to sonnet); `implementer` and `code-reviewer` preload
  one skill each and name their tools exactly, with no `Skill` tool; the four bundle-specific
  workers (`infra-reviewer`, `proposal-writer`, `ops-watch`, `sales-agent`) keep their preloads
  until measured; the new `stage-check` skill
  and `checker` agent own and run the stage check; `epic-planner` drops `stream-coding`. The
  clarity checklist is the Meaningfy one (3 KB, minimums by appetite) and `make lint` holds an
  active change's `design.md` to its appetite's budget. Builders are briefed from the new builder
  card, with the rules pasted from `rules.py load --brief` and the five Serena essentials. Stage 4
  of `skillery-performance-improvement`.
- **Quiet tools.** A tool call returns a result, not a log: `guardrails` §6 states the principle
  and the new `quiet-tools` mod of `meaningfy-core` warns, never denies, when a Bash command
  reads a file with `sed -n`, `cat`, `head` or `tail`, greps a path, or runs `pytest -v`.
  `project-setup`'s templates give a new repository quiet gates (`pytest -q -rfE`, coverage to
  xml), an AGENTS template cut to what is specific to the repository with a five-row gate table,
  `make check-bindings` against a GitNexus block in `CLAUDE.md`, and a Serena project file for
  the archetype's languages. The stage loop allows `gh pr merge --auto` only at the merge step,
  after the hand-over note and the approval, in place of the watch, and only where the repository
  has required checks. Stage 5 of `skillery-performance-improvement`.

## [3.21.0] - 2026-11-17

### Added

- **The `no-shell-edits` mod stops edits through the shell.** `meaningfy-core` now denies a Bash
  command that writes or reverts a file in place: `sed -i`, `perl -i`, an inline python or node
  script that writes a file, a `cat`/`tee` heredoc outside `$TMPDIR`, and `git checkout` or
  `git restore` of a file. The message points to Edit or Serena. opencode gets the same check.

### Changed

- **Builder worktrees live where the session can edit.** `epic-delivery` puts each builder's
  worktree in a git-ignored `.worktrees/` (or a folder added to the session), and every builder
  brief carries the line "Edit or Serena only; Bash runs commands". A worktree beside the
  repository had sent builders to `python3 - <<E` edits under the sandbox bypass.
- **Every brief names its tools.** `epic-delivery` adds a *Tools* item to what every brief names:
  reviewers, checkers and testers read code with Read, Grep and Serena rather than `sed -n` and
  `grep | head` chains, and a sandbox bypass names the commands it covers. The code-reviewer agent
  says the same.
- **The tools table names Serena's real tools** (`find_symbol`, `replace_symbol_body`,
  `replace_content`, …) and drops the Bash fallback for editing a file.

## [3.20.0] - 2026-11-17

### Added

- **The wondel skills are registered per bundle** (EPIC `orchestrate-external-skills`, stage 1b).
  The setup guides now list the wondel skills for `meaningfy-sales`, `meaningfy-consulting` and
  `meaningfy-core`, pinned to the commit Meaningfy read in full, with telemetry off. Until
  `skill-orchestration` ships, they inform reasoning only; on a conflict the Meaningfy skill that
  owns the subject wins, and two strategy and management skills may also guide executive writing.
- **`test-suite-care` gains a map refresher and a covered-files report.** `refresh_map.py` keeps
  the scenario map in step with the collected tests and leaves it untouched when the collection
  failed or was filtered; `overlap.py --files` lists the files each test covers.

### Changed

- **`test-suite-care` learns from its first trial.** Slow tests are confirmed by running each
  alone, a fixture's saving is measured before it is proposed, a merge keeps the case a mutation
  run shows matters, lanes come from your `make` targets and CI, and a moved test names the CI lane
  that still runs it. The report template has one decided fix per row. It no longer offers to
  judge checks that are not code (a reader, a checklist): that part of its EPIC was dropped.
  Fixture timings always go to a separate file (`phases.jsonl.fixtures`, or one per xdist
  worker), so `phases.jsonl` holds only phase timings.
- **Delivery guidance from the same trial.** In `epic-delivery`, the lead makes each builder's
  worktree itself, parallel builders get their own scratch folders and the merge waits for CI to
  have run on the pull request; an adversarial test's docstring records the defect it found.
  `project-setup` sets pytest-timeout's `signal` method under xdist. `epic-planning`'s PLAN names
  the CI lane of every moved test. `cosmic-python` rule 6 keeps polyfactory as the default and
  names `model_copy(update=…)` as the smell.

## [3.19.0] - 2026-11-16

### Added

- **`test-suite-care`** in `meaningfy-building` (EPIC `test-suite-care`, stage 1). When your test
  suite is slow or large, it measures where the time goes (two read-only scripts), maps each test
  to the scenario it serves and proposes cuts in three classes, cheaper set-up first; you decide
  each one. The testing checklist of `cosmic-python` gains rules 17 to 21 and a Sources table;
  scaffolded projects get `make test-fast`, `make test-changed`, `make profile-tests` and a `slow`
  marker; `epic-delivery` distils a stage's adversarial tests in the fix pass. How to run an audit
  on your project: [`docs/practice/ai-coding/test-suite-audit.md`](docs/modules/ROOT/pages/practice/ai-coding/test-suite-audit.adoc).

## [3.18.0] - 2026-11-16

### Fixed

- `session-retrospective` keeps its private output safer: the digest folder is made readable by you
  only, a symlink left in it is replaced instead of written through, and the report refuses a
  digest folder inside a git working tree as the digest does. A mark line inside a `~~~` code block
  is now ignored, by the scripts and by the navigator, like one inside a backtick block.

### Changed

- **The sales skills are lean** (EPIC `lean-skills`, stage 4). All seven `meaningfy-sales` skills
  take the lean shape; `sales-operations` drops from 30 KB to 24 KB and `sales-conversations` from
  28 KB to 24 KB. The five route files of `sales-pipeline-custody` are one `references/routes.md`,
  and its lead sources sit in `odoo-crm-conventions.md`; the skill keeps its pipeline rules under a
  recorded exception. The proposal and SoW templates and the PERT worksheet you copy now sit in
  `assets/`. Every check id is unchanged.
- **Every skill is lean** (EPIC `lean-skills`, stage 5). The consulting, core, devops, rules and
  vault skills take the lean shape; `writing-antipatterns` drops from 48 KB to 23 KB,
  `semantic-consulting-coach` from 56 KB to 32 KB, `rulebook`, `service-reliability` and
  `stack-operations` to 24 KB. The prose of all skills is now 0.89 MB, from 1.30 MB. No skill is
  waiting for its rewrite any more: `skill-budget.yaml` lists only the five recorded exceptions,
  and a new or changed skill must meet the standard. Templates you copy (the Decision Package,
  the vault permission files) now sit in `assets/`; every check id is unchanged. A skill that
  tells the agent to use an external plugin (`superpowers`, `code-review`, `commit-commands`, the
  obsidian plugin) now says what to do when it is not installed.

## [3.17.1] - 2026-11-16

### Fixed

- **The lead now writes the mark line.** In 3.16.0 and 3.17.0 the rule sat too deep: in walked
  sessions the delivery lead briefed workers with no mark, and planning wrote it into a file.
  `epic-planning` now opens its workflow with *Mark first*, and `epic-delivery` asks for the line in
  the first reply of a stage, so `session-retrospective` reads phase and stage instead of guessing
  them.

## [3.17.0] - 2026-11-16

### Changed

- **The engineering skills are lean** (EPIC `lean-skills`, stage 3). `architecture` drops from
  141 KB to 24 KB and `project-setup` from 137 KB to 24 KB; `linkml-engineering`,
  `conceptual-modelling`, `modelling-conventions`, `formal-reasoning`, `epic-planning`,
  `clarity-gate`, `ci-cd-delivery` and `meaningfy-release` take the lean shape. Templates you
  copy now sit in each skill's `assets/` (the ADR and use-case templates of `architecture`, the
  settings resolver of `project-setup`). `epic-delivery` and `test-strategy` keep their method
  tables under a recorded exception. Every check id and every cited file name is unchanged.

### Fixed

- **`rules-first` no longer blocks an ordinary memory edit, and is harder to get past** (#272).
  An edit that adds a line such as `type: user-facing docs` to a project note was refused as a
  `user` note; the type is now read as a whole word. A `feedback` or `user` note is now refused
  whatever the case (`Feedback`), wherever its `type:` sits in the frontmatter, when written as a
  block value, a quoted key, a tagged or anchored value (`!!str feedback`, `&a feedback`), an
  indented plain value or after padding; in a sub-folder of the memory folder; through a
  symlinked `~/.claude` or memory folder; on macOS whatever the case of the path; and on Windows
  paths with backslashes. An edit that only changes the value (`project` to `feedback`) is refused
  too, because the edit is applied to the note before its type is read. The denied types and the
  message now live in the rulebook skill (`assets/memory-deny.json`). The session block waits up
  to 15 s for `rules.py where` instead of 5 s, so a busy machine no longer drops the store lines.
  `rules.py where` now says "add or replace" the rules line, and `rules.py stats` counts each
  `rules.py` call of a command, writes and usage alike. A plain mod with a `config.json` no longer
  replaces a modules mod's settings in the generated plugin. The `project-setup` template says
  `.claude/memory/MEMORY.md` is a repository file, not the CLI's memory.
- The `no-poll-loops` timing tests take the best of three runs, so a loaded machine no longer
  fails them (#268).

## [3.16.0] - 2026-11-15

### Changed

- **`cosmic-python` is lean** (EPIC `lean-skills`, the pilot). The skill drops from 126 KB to
  about 20 KB: it keeps the layer contract, component organisation, what to test per layer and the
  code-principles catalogue. The catalogue gains a clean-code and SOLID table (`CC-NAMES` to
  `CC-DIP`) and three house rules found in the old examples (`BP-ABC-INTERFACES`,
  `BP-INJECT-ADAPTERS`, `BP-STRICT-BASE-MODEL`); every existing id is unchanged. The seven copied
  example files are gone: the new page `docs/practice/engineering-standards/worked-examples.md`
  links the same patterns in the public `mapping-suite-sdk`. Tooling and CI advice now lives only
  in `project-setup`. If you cite a `cosmic-python` id, nothing changes for you.

### Added

- **The book rule sets are registered per bundle** (EPIC `orchestrate-external-skills`, stage 1a).
  Eight sets from Meaningfy's fork of `agent-rules-books` are now in `dependencies.yaml`: four for
  `meaningfy-building`, four for `meaningfy-architecture`, each read in full before it was
  registered. If you install either bundle, run its command from the new section "External skills
  of your bundles (per role)" in your CLI's setup guide, together with the rows of the bundles it
  requires; it pins the commit Meaningfy read and turns the installer's telemetry off. Until the
  `skill-orchestration` skill ships, these sets inform reasoning only and `cosmic-python` wins on
  any conflict. On opencode the install is not yet verified.
- New skill `session-retrospective` in `meaningfy-building`: after an EPIC, run two scripts over
  your local agent transcripts and read where the time and cost went, per phase, stage and review
  round. The digest is written outside any repository and the script refuses a folder inside one.
- The lead of an EPIC now writes a mark line (`mark: change=<id> phase=<phase> stage=<n>`) at the
  start of each stage; on Claude Code the navigator warns once when a worker is dispatched without
  one, and `session-retrospective` reads the marks instead of guessing the phase.
- **Preferences go to your rulebook, not Claude Code's memory** (EPIC `rules-first-memory`, stage
  1). `meaningfy-core` now ships a second hook mod, `rules-first`. At session start it tells the
  agent where your rules are stored (vault, repository) and that a preference or correction you
  state goes to `rule-learner`'s approval card, never to the CLI's memory. It also denies a write of
  a `feedback` or `user` note into Claude Code's auto-memory folder and tells the agent to draft a
  rule instead; project notes and references are still allowed. Notes already in your memory are
  left for you to move. `rules.py where` now reports whether your global instructions carry the
  routing policy, and `rules.py stats` counts rules written and memory writes denied. opencode gets
  neither hook (recorded as a gap in `docs/environment/dual-cli/compatibility.md`).
- **The routing sentence is in the global policy and the project template** (EPIC
  `rules-first-memory`, stage 2). The rules line of `docs/environment/global-prompt.md`, the
  `AGENTS.md` template of `project-setup` and the rules pointer `rules.py` writes into a new
  repository now say: "Preferences and corrections go to the rulebook, never to the CLI's memory;
  project state goes to the spine and the repository's docs." To make `rules.py where` report
  `routing policy: present`, replace the rules bullet in your global instructions
  (`~/.claude/CLAUDE.md`, `~/.config/opencode/AGENTS.md`) with the updated one. An existing
  repository's pointer line is not changed.

### Changed

- **BREAKING for a caller that relied on the implementer checking impact itself** (EPIC
  `delivery-process-and-tools`, stage 2). `implementer` now preloads only
  `superpowers:test-driven-development` and loads its other four skills when the task needs them
  (`cosmic-python` in a Python repository), so each worker starts smaller. It no longer runs the
  impact check or refuses a HIGH or CRITICAL edit: the lead checks impact once per task, before the
  brief, and `team-lead` now carries the GitNexus tools for it. One table in `guardrails`
  (`references/activity-tools.md`) names the recommended tool for each activity on each CLI, with
  a fallback; agents point to it (v3.15.0 already pointed to it before it existed), and a lint
  check fails when the table names a tool an agent cannot call. Serena on opencode is still
  unverified (a recorded gap).
- **BREAKING for a project whose `AGENTS.md` is over 12,000 characters** (EPIC
  `delivery-process-and-tools`, stage 3). The `AGENTS.md` template now opens with
  `<!-- size budget: 12000 characters -->`, carries four habit lines (never poll, edit with the edit
  tool, read a range, batch known reads) and a pointer to the tool table instead of "code tools are
  mandatory", and says the lead runs impact and the change check once per task, re-indexing with
  `--skip-agents-md`. A new lint check, `binding_size`, fails when this repository's `AGENTS.md` or
  the template is over the budget; a scaffolded project inherits the comment. This repository's
  `AGENTS.md` drops from about 14,800 to 11,200 characters and `CLAUDE.md` to under 600, so every
  session starts lighter.
- `code-reviewer` now always ends its report with the result line
  (`result: stage=… role=reviewer lens=… findings=… accepted=-`), even when the brief does not
  spell it; `implementer` loads `cosmic-python` before its first edit in a Python repository. Both
  were found by hand runs of their scenarios. `hooks.yaml`'s GitNexus intents now say once per
  task, as `AGENTS.md` does (#261).

### Fixed

- **A fresh `project-setup` skeleton passes its own `make test`.** Its only measured module, the
  `__main__.py` entry stub, failed the 80 % coverage gate at 0 %. The stub now carries
  `# pragma: no cover`; remove it when you replace the stub. The gate itself is unchanged.
- **`project-setup` now explains the shared checks it scaffolds** (EPIC `harden-checks-and-tests`,
  stage 1, prose side, `project-setup` part). `config-files.md` gains § *Suppressions* (a `# noqa`
  or `# nosemgrep` names its code and ends with ` -- <reason>`), the page the Semgrep rule
  `mfy-suppression-without-reason` already cites. `modernizing-existing-projects.md` gains
  *Adopting the shared checks*: one target per pull request, Ruff's new codes in three steps, never
  `ruff check --add-noqa`. The layout, CI walkthrough, checklist and template table name
  `.quality/`, `.semgrepignore`, `scripts/quality/` and the three new targets; a leftover Poetry
  line in `layout.md` is gone.

## [3.15.0] - 2026-11-15

### Added

- The lean skill standard (EPIC `lean-skills`, stage 1), for anyone writing or changing a skill:
  [`creating-skills.md` § *The lean standard*](docs/modules/ROOT/pages/development/creating-skills.adoc#the-lean-standard)
  sets three tiers (body, references, material), a budget of 24 KB of prose per skill (body plus
  `references/`) with a 6 KB body target, the body's shape, how content is sorted, and five
  practices. `make validate` now fails a skill over budget (`prose_budget`) and a pointer to a
  reference that is not one sentence "Read `<file>` when `<situation>`: it adds `<what>`."
  (`reference_pointers`). Skills that predate the standard are listed in `skill-budget.yaml`
  under `pending` until their rewrite; a new skill must meet the standard on arrival. The
  advisory body note now reports bodies over 6 KB.

- Shared quality checks for new projects (EPIC `harden-checks-and-tests`, stage 1): a project
  scaffolded by `project-setup` fetches skillery's `quality/` folder at the release it pins and
  runs it with `make check-quality`. That target now also fails on: SPARQL built from strings;
  an exception class defined outside `exceptions.py`; a real sleep or an RDF string comparison
  in any test; a network call in a unit or feature test; a file named `utils.py`, `helpers.py`, `port.py`,
  `factory.py`, `manager.py` or `errors.py`; a `# noqa` or `# nosemgrep` without a reason; a
  missing required file or `make` target; and an I/O package (such as `requests` or
  `SPARQLWrapper`) imported in the `domain` layer. Ruff now also flags requests without a
  timeout, naive `datetime`, a blind `except`, environment reads outside the config module, magic
  values in comparisons, functions with too many arguments, branches or statements, and
  composite assertions (issue #215). Two Semgrep rules and four pinned external rule sets only
  print their findings. How an existing project adopts the checks follows in a later release.
- `test-strategy` (EPIC `test-strategy`, stage 1; bundle `meaningfy-core`): a new skill that says,
  for any activity (code, a doc, a post, an offer, a contract clause, a model), how the work
  succeeds or fails before you start, and carries the matrix of which check answers which question
  per activity family. Use it when you need to choose the checks for a piece of work.
- Every phase of the nine default workflows now declares how it succeeds and how it fails
  (`criteria`; EPIC `test-strategy`, stage 2). A repository's own workflow file may add them, and
  nothing breaks if it does not.
- `AGENTS.md`, and the `AGENTS.md` of a new project, now mandate stating how work succeeds and
  fails before starting it, and point to `test-strategy`.

### Changed

- `project-setup` now scaffolds projects with **uv** instead of Poetry: `pyproject.toml` builds
  with `uv_build`, `make install` runs `uv sync --all-groups --locked` (it never rewrites
  `uv.lock`; run `make lock` after changing a dependency, and it says how to install uv when it is
  missing, instead of calling `pip`), every tool runs through `uv run`, and CI, the release build
  and the Dockerfile use uv. An existing project migrates by the short steps in the skill's
  modernisation guide.
- **BREAKING for a team lead that compacted between stages or relied on five lenses at MEDIUM**
  (EPIC `delivery-process-and-tools`, stage 1). In `epic-delivery`, a stage now ends with a
  hand-over note (`assets/templates/handover.md`), committed as its pull request's last commit.
  One background command then watches the checks and merges, and the next stage starts in a
  fresh session from the note's prompt, with no compaction between stages. Only Critical
  findings are fixed: the rest are listed as "under the floor", and a stage has one fix pass.
  Anything the checker finds unmet afterwards goes to you. MEDIUM takes two reviewers by default
  and five when a risk is recorded; the small-stage allowance starts at LARGE. The adversarial
  tester runs on a stated condition. The lead runs the impact and change checks once per task.
  In `epic-planning`, the clarity gate runs at most twice at any appetite, each verdict goes to
  `evidence/clarity-gate.md`, and a shaping session ends with each PLAN gated. A delivery
  session no longer warns that the clarity gate has not run.
- `implementer` and `code-reviewer` have a fixed tool list again: the file, search, shell and skill
  tools, plus the code tools of the `serena`, `ast-grep` and `gitnexus` MCP servers, loaded on
  demand. Since v3.12.0 they carried every tool of the session, which made each worker start
  larger. In a test session the start shrank by about 11,500 tokens per worker. If your project's
  code-intelligence servers have other names, the workers no longer reach them: tell us through
  `skillery-feedback`. On opencode nothing changes.
- Verification and validation are now defined in `test-strategy`, not in `epic-delivery`. Its
  `verification-validation.md` keeps the acceptance demo, the validation review and the evidence
  folder.
- The test-data rule (build test data with polyfactory factories) is now stated once, in the
  `cosmic-python` testing checklist.

## [3.14.0] - 2026-11-13

### Added

- `meaningfy-navigator` follows the worktree you work in (#185): when Claude edits a file in
  another worktree of the same repository, inside the checkout (`.claude/worktrees/…`) or beside it,
  the band moves to that worktree's branch and change. A subagent's edits count in its own worktree,
  and `/clear`, `/resume` and `/branch` keep the worktree followed. Details names the tree read
  (`reading <path> · <branch>`). See [Worktrees](docs/modules/ROOT/pages/bundles/meaningfy-navigator/navigator.adoc#worktrees).
- `meaningfy-navigator`: the release workflow starts from its commands: creating a `release/` or
  `hotfix/` branch, `gh release create v1.2`, or pushing a version tag. A local `git tag` does not.
- `meaningfy-navigator`: the unused-skill check judges each agent apart, so a skill preloaded into a
  subagent is that subagent's, not yours.
- `epic-delivery` (#148): from MEDIUM up, a stage of at most 600 added lines may be reviewed by two
  reviewers (L1+L2, L3+L4+L5) instead of five, when the lead judges the risk low and records the
  decision under `## Delivery decisions` in the change's `design.md`. `code-reviewer` accepts several
  lenses when the appetite or that recorded decision allows it. Recording such a decision no longer
  marks the clarity gate stale. Reinstall `meaningfy-building`. See
  [Review sets](docs/modules/ROOT/pages/development/workflows.adoc#review-sets).
- Every default workflow that names a lead has a scenario and a test that its lead activates it
  (#188). Tolic the lawyer's live trial in a contract repository is still open: report what is off
  with `skillery-feedback`.

### Changed

- **BREAKING (display)** `meaningfy-navigator`: the band has a new layout. Folded, it shows three
  lines: now (phase, stage, running subagents as `<task> → <type> (<time>)`), `next: <command>`
  with **Next step**, and `⚠ <n> warnings · <most severe>` with **Back on track**, **Details** and
  **Hide**. **Details** adds the tree read, the gates in the phases row, every warning ranked by
  severity, an **Accept: <message>** button per acceptable warning, **Reconcile EPIC**, **Archive
  check**, **Validate**, **Review**, **Switch to strict**/**Switch to loose** and **Less**. **Unfold**,
  **Fold** and **Mode** are gone. The status line reads `no change for branch <branch>` or
  `no repository` where it read `no open change`. See
  [What you see](docs/modules/ROOT/pages/bundles/meaningfy-navigator/navigator.adoc#what-you-see).
- `meaningfy-navigator`: the change is the one your branch names, matched on whole parts of the
  branch name; with none it follows nothing instead of the most recently edited change. An archived
  change is followed only if the session was following it.
- `meaningfy-navigator`: the phase moves to `archive` when the change's pull request is merged with
  every task ticked (a stage's merge with tasks open moves nothing) and when the change is archived.
  Switching to another change drops the old change's gates and warnings and places you in the new
  one's phase.

## [3.13.0] - 2026-11-11

### Added

- Three lead agents you start as your session: `team-lead` (Radu the team lead, delivers a gated
  PLAN with `epic-delivery`), `release-manager` (Nelu the release manager, cuts and publishes a
  release with `meaningfy-release`), both in `meaningfy-building`, and `technical-writer` (Viorica
  the technical writer, writes docs with `technical-writing` and a cold reader) in `meaningfy-core`.
  Each workflow now names its lead, so navigator shows the workflow when that lead starts.
- Every agent has a persona name in its role line and description (Ionut the implementer, Mircea
  the reviewer, Ana the architect, …); dispatch names are unchanged. Two new `make validate` checks:
  `agent_persona` and `workflow_lead` (each workflow has exactly one lead).
- New bundle `meaningfy-legal`: Tolic the lawyer (`lawyer`), a lead you start in your own contract
  repository, drafts, revises and aligns contracts and proposes clause changes, each on a branch
  with a PR you approve. He never sends, signs or registers a contract without your confirmation of
  that one action, never uses Odoo, and lists the points a qualified lawyer should see. His method
  is the `contract-practice` skill, with a provisional contract workflow that has no gates until your
  repository adds its own. Released without a live trial: report what is off with
  `skillery-feedback`. Install with `/plugin install meaningfy-legal@meaningfy-skillery` (Claude Code)
  or `skillery-opencode install meaningfy-legal` (opencode); the Overleaf MCP server is optional.
- `meaningfy-core`: the `corpus-repository` skill, how any worker uses a repository of house
  material by that repository's own instructions (read its `AGENTS.md` first, use its commands,
  stop on its checks, never edit what it declares immutable).

### Fixed

- `AGENTS.md` names skillery's narrow checks (`make lint`, `make skill-inventory`, `make bundles`,
  `make mods`), and `project-setup`'s AGENTS template asks for each repo's cheap static checks
  among its narrow checks, so the first full-gates run is green (lean-delivery finding F-1).
- CI: `validate` installs only `pyyaml` and `pytest`. The reasoning engines (clingo, SWI-Prolog)
  and the LinkML toolchain are no longer installed, so their tests skip in CI and run in local
  `make validate`; an apt mirror outage can no longer stall CI. A PR now runs `validate` once, not
  twice: `push` triggers only on `develop` and `main`.
- `workflows.md` no longer says strict mode will block "with its stage 3"; navigator blocks in
  strict mode today.

### Changed

- **BREAKING** — `epic-planner` (Vasile the planner) is now a lead on both CLIs (a primary agent on
  opencode): start it as your session and answer its questions there; it can no longer be dispatched
  as a subagent. To finish a PLAN inside an epic session, load `epic-planning` in that session
  instead. Reinstall `meaningfy-building`.
- `epic-delivery`: the acceptance demo is no longer provisional — its first real run (lean-delivery)
  was accepted. The validation review and the scenario sign-off stay provisional.
- `system-architect` and `conceptual-modeller` may now spawn subagents (they gain the `Agent` tool,
  `task` on opencode) to survey a codebase or vocabularies, or to check a finished artefact; they
  still never hand their whole job to another agent. Reinstall `meaningfy-architecture` to get it.
- Authors: every `lead` agent must list `Agent` in its `tools` and not deny it (`make validate` fails
  otherwise). The agent template has a new § *Workers* (persona names, activity skills, one lead per
  workflow, material kept in its own repository); `creating-skills.md` explains activity and
  know-how skills and the three edits that add a workflow; `workflows.md` names each workflow's
  lead. The README marks the skills that host a workflow *(workflow)*.
- `epic-delivery` and `project-setup`'s AGENTS template: Serena (symbol-level reading and editing)
  and ast-grep (structural search and rewrite) are now mandatory on every programming task; grep is
  the declared fallback only. Files are read and edited with the CLI's file tools, never with
  `cat`, `sed` or `python` heredocs.

## [3.12.0] - 2026-11-10

### Added

- `meaningfy-core` and the opencode plugin: a hook that denies a Bash sleep loop (`while`, `until` or
  `for` with `sleep`, or `watch -n`) with a message to run the command in the foreground, or once in
  the background and wait for it. A single `sleep`, `gh pr checks --watch` and `wait` still run.
  If the check fails, the command runs.
- `technical-writing`: a documentation workflow (inventory, write, verify, cold-read, publish) that
  navigator follows when the skill is loaded, for the docs stage of an epic session or on demand.
  Architecture pages are brought to as-built and no ADR status changes. Its Quick Start walks
  through a worked docs stage.

### Changed

- `epic-delivery`: each builder now runs its task gate once and reports the command, exit code,
  counts and duration. The lead reads the diff and that report and re-runs a gate only on a named
  trigger, instead of after every task; the reviewer reads the stage's gate report and no longer
  re-runs the suite. Open questions go to the developer in one round. After the last stage the order
  is accept, the docs the EPIC owes, then archive; the acceptance demo can be skipped below LARGE,
  with the skip recorded, and is mandatory from LARGE.
- `guardrails`, `meaningfy-code-review`, `epic-planning`, `clarity-gate`, `cosmic-python`,
  `project-setup`: the verifiable subagent report, a rule against sleep loops when waiting, a limit
  of two clarity-gate runs on a TINY or SMALL PLAN, a flaky-test item in the testing checklist, and a
  Checks block in the generated `AGENTS.md`.
- **BREAKING** `meaningfy-navigator`: the EPIC delivery workflow's `verify` phase is now `accept`
  (the acceptance demo's evidence file ends it), and its `validate` gate is `full-gates`, which by
  default is `make check-all`. A repository file in `docs/navigator/` that `extends` `epic-delivery`
  and names `verify` or `validate` must rename them to `accept` and `full-gates`; because `extends`
  replaces `gates` whole, a file that sets the command also lists `acceptance` (glob
  `openspec/changes/*/evidence/acceptance.md`) beside the other gates. A repository whose full checks
  are another target, such as `make validate`, sets it in `full-gates`; the documentation workflow's
  `docs-gate` is `make build-docs` by default and is overridden the same way. See
  [Workflow files](docs/modules/ROOT/pages/development/workflows.adoc#workflow-files).
- `implementer` and `code-reviewer`: no tool list, so they use the session's tools (MCP included),
  and neither can start another agent. On opencode both get the skill tool and a denied `task`
  permission. The reviewer's L2 text reads the stage's gate report.

## [3.11.0] - 2026-11-09

### Added

- `meaningfy-navigator`: an EPIC shaping workflow (explore, variants, decide, propose, design,
  revise), split out of build-tier. Three more workflows: conceptual modelling (elicit, model,
  generate, validate) and release (branch, bump, validate, merge, publish, back-merge) now show their
  phase and warn on a skipped step; architecting, now titled Architecture, is rewritten to run
  drivers, use cases, C4, decide and domain, then hands over to conceptual modelling. Writing the
  file a phase waits for (a use case, a C4 view, a model file) now moves the session to the next
  phase. A repository changes where those files live with `extends`; see the navigator guide.

### Changed

- **BREAKING** `meaningfy-navigator`: the build-tier workflow is renamed `epic-delivery`. A repository
  file in `docs/navigator/` that extends `build-tier` must rename the file and its `extends`;
  otherwise the band reports the error and strict mode is lost.
- **BREAKING** `meaningfy-navigator`: the shaping phases moved to the new `epic-shaping` workflow;
  `shape`, `plan` and the variant `exploratory` are gone, and delivery starts at `ready`. A
  repository file that names `shape`, `plan` or `exploratory` must use the new names.
- **BREAKING** `meaningfy-navigator`: architecting's `explore` and `elicit` phases are removed, and it
  no longer activates on `conceptual-modelling` or `conceptual-modeller`. A repository file that
  extends it and names those phases keeps its own phases.

## [3.10.1] - 2026-11-09

### Fixed

- `meaningfy-navigator`: **Next step** and the band's other action buttons run their command again;
  they failed with "a text beginning with / would run a command".

### Changed

- `meaningfy-navigator`: the band shows state in colour: done in green, the current stage or phase
  in bold accent, to do dim, failed in red, warnings in amber. Each row fits on one line, warnings
  are listed one per line (at most four), and files changed outside the PLAN are grouped into a
  single warning. **Next step** is drawn as the primary button.

## [3.10.0] - 2026-11-09

### Added

- `meaningfy-navigator` (Claude Code only, CLI and desktop): a new bundle holding the `navigator`
  mod. It pins a status line with the open change, its appetite, the workflow phase and the task
  progress, and draws a band above the prompt with the running subagents, the skills loaded, the
  stages and phases, and warnings when a workflow step is skipped (a commit in `apply` without
  `test-driven-development`, a DevOps apply with no answered consent card). **Next step**, **Back
  on track** and **Validate** type the command that moves the work on. It also catches plan drift
  (files changed outside the EPIC and PLAN) with **Reconcile EPIC**, **Accept** (a reason in the
  change's `deviations.md`) and **Archive check**; flags subagent and session-hygiene slips and
  offers **Compact now** or **Fresh session** at safe points; and, in a repository that declares
  `"mode": "strict"`, refuses a commit, archive or spawn that breaks the workflow, naming the way
  out. **Mode** switches loose ⇄ strict for the session. `/navigator band`, `line`, `validate`,
  `check`, `accept` and `mode` do the same by hand; the plugin settings hold the defaults. Install with `/plugin install meaningfy-navigator@meaningfy-skillery`; guide in
  `docs/environment/navigator.md`.
- Workflow files: the phases of build-tier delivery, architecting, DevOps and sales are JSON files in
  `epic-delivery`, `architecture`, `infrastructure-operations` and `sales-operations`; a repository
  overrides them in `docs/navigator/`. The review set per appetite now lives only in the build-tier
  file, and `dependencies.yaml` lists the external skills a catalogue file may name (`skills:`).
- `guardrails`: the subagent and session-hygiene thresholds are data,
  `skills/guardrails/assets/session-thresholds.json`; the skill names the keys. `spec-stewardship`
  archives a change only with no open plan drift or each deviation recorded. `hooks.yaml` gains a
  `mod` mechanism and the four `navigator-strict-*` intents.

### Changed

- `epic-planning`: shaping now asks one risk question (what could go wrong, how likely, how bad,
  what we do), recorded as `RISK-` entries in the PLAN's Risks / Trade-offs, and the PLAN gets an
  adversarial pass (find the input or false assumption that breaks it) before the clarity gate.
- `guardrails`: the coordinator now chooses a subagent's model on every spawn: haiku for lookups and
  mechanical edits, sonnet for well-specified building or a single-lens review, opus for design and
  judgement; one model up when unsure or when a cheaper run fails its check. `epic-delivery`'s team
  table names the model of each role.

## [3.9.0] - 2026-11-08

### Added

- `epic-delivery` (meaningfy-building): how the main session leads a lean agent team through a gated
  PLAN to a merged, accepted, archived change. The review and check steps scale with the EPIC's
  size, people validate once per EPIC, and a gap in one of our libraries is never worked around
  while a gap in an external library is a recorded decision.
- `guardrails` *Session hygiene*: when to start a fresh session and when to compact (after a commit,
  at a task or phase boundary, never mid-step), with the commands per CLI in
  `docs/environment/dual-cli/context-commands.md`; mandated in the project `AGENTS.md` template.
- `cosmic-python` testing checklist; architecture index-page shape; `develop/` runbook pages and a
  "How work runs here" block in the `project-setup` templates; `docs/practice/ai-coding/working-with-agents.md`.

### Changed

- Commit bodies now give the why, the what and a trace line (`meaningfy-git-workflow`).
- Code review: L3 checks each touched ADR's Confirmation; small changes get one combined pass.

## [3.8.1] - 2026-10-30

### Fixed

- Claude Desktop now syncs `vault-project`, `vault-promote` and `vault-resume` without warnings: their
  descriptions no longer contain `<` or `>`, and `make validate` rejects a skill description that does.
- `rule-steward`'s usage count works on Langfuse v4 servers in `events_only` mode: `stats` now reads
  `GET /api/public/v2/observations`, page by cursor, instead of the endpoint those servers no longer serve.
- New guide [`docs/environment/langfuse-setup.md`](docs/modules/ROOT/pages/environment/langfuse-setup.adoc): install the Langfuse
  plugin for the CLI and Claude Desktop, tag traces with your user id, and check that traces arrive.

## [3.8.0] - 2026-10-29

### Added

- **Your rules for agents, in every session** (`meaningfy-core`: `rulebook`, `rule-learner`,
  `rule-steward`, experimental). State a rule or correct the agent in any session, and it is offered
  back in one approval card when you wrap up; approved rules are loaded for the activity at hand,
  checked on outputs, and the vault's rules are reviewed weekly from Langfuse usage. Rules live in
  your vault (`08 How to/Rules/`) by default. In a git repository they can live in the repository's
  `docs/rules/` instead (ids `P-NNNN`, shared through git); the card's Store column defaults to the
  repository there, so answer `N to vault` for a personal preference. `load` reports a
  `CONFLICT R-… vs P-…` when a team rule and a personal rule disagree, and `rules.py where` shows the
  stores a session sees. To use them: add the rules line of
  [`docs/environment/global-prompt.md`](docs/modules/ROOT/pages/environment/global-prompt.adoc) to your global
  instructions, set `MEANINGFY_VAULT` (also in the `env` key of `~/.claude/settings.json` if you use
  the Desktop Code tab), and the `LANGFUSE_*` settings for the weekly review
  ([`docs/environment/setup.md`](docs/modules/ROOT/pages/environment/setup.adoc)). Claude Desktop chat and claude.ai cannot
  reach your vault. Guide: [`docs/environment/rules.md`](docs/modules/ROOT/pages/bundles/meaningfy-core/rules.adoc).
- **`formal-reasoning` (`meaningfy-architecture`, experimental).** When a question has an exact answer,
  your agent runs a quick test on an engine instead of reasoning in prose: clingo for rule sets
  (conflicts, dead rules, minimal fixes), SWI-Prolog for closure and competency questions over a
  knowledge base. One script runs the tests, agreed before the run, and prints each rule's
  paraphrase beside it. Install the engine you need first
  ([`docs/bundles/meaningfy-architecture/README.md`](docs/modules/ROOT/pages/bundles/meaningfy-architecture/index.adoc#reasoning-engines-for-formal-reasoning-optional));
  the skill never installs it, and says so in one line when none is present.
- **A guide to the voice and communication skills** ([`docs/environment/communication.md`](docs/modules/ROOT/pages/bundles/meaningfy-core/communication.adoc)):
  which skill owns what, the registers and channel profiles, what is covered and what is not yet
  (the quotation skeleton, most channel profiles), the guardrails, and how to add a register, a
  channel or a genre.

### Fixed

- `meaningfy-voice`: its description named the registers "teach, persuade, bind"; they are teach,
  decide, bind, as the profile says.

## [3.7.0] - 2026-10-27

### Added

- **Subagent dispatch rules in `guardrails` (`meaningfy-core`).** Your coordinating agent now has
  rules for subagents: spawn one only when it pays, start it fresh from a short brief (paths, not
  pasted content), let it use its declared model or yours, take back a ten-line base report, and
  have finished work checked by a second, fresh subagent. `AGENTS.md`, and the `AGENTS.md` that
  `project-setup` writes, point to them, so they apply from the first spawn of a session.
- **Every agent states how it reports back.** Each catalogue agent has a `## Report` section: the
  base report plus the fields of its job; `make validate` rejects an agent without one.

### Changed

- **An EPIC's appetite is a size, not a duration.** `TINY`, `SMALL`, `MEDIUM`, `LARGE`,
  `VERY LARGE` or `HUGE`, each saying how deep and how extensive the solution may be (defined in
  `epic-planning`). The vault's work-shape uses the same names without weeks.
- **Plain-language EPIC and PLAN templates.** The OpenSpec templates `project-setup` installs drop
  method jargon ("golden thread", "altitude", "the bet", acronym lists); headings are unchanged. Key
  decisions now name the alternative rejected; the design's anti-patterns are a don't / do instead /
  why table, and its error matrix says how each failure is detected.

### Removed

- `epic-planning/references/epic-template.md`, an older second template that contradicted the
  skill; its useful parts moved into the OpenSpec templates.

## [3.6.0] - 2026-10-27

### Added

- **DevOps agents and four skills in `meaningfy-devops`.** Install the bundle to operate Meaningfy's
  infrastructure with an agent even if you are not a devops engineer. Start `devops-engineer` in a
  checkout of `infrastructure-stacks` (with `cloud-infrastructure` beside it): it plans each change,
  has `infra-reviewer` read it, and applies nothing until you answer yes to a plain-words consent
  card. `ops-watch` runs the daily check-up and answers alerts alone, acting only where the
  unattended-action policy says so and reporting to `#infra-alerts` and GitHub issues. Skills:
  `infrastructure-operations`, `stack-operations` (with a compose check, `check_stack.py`),
  `service-reliability` (with the policy decider, `decide_action.py`) and `infrastructure-security`.
  Setup: [`docs/environment/devops-agents.md`](docs/modules/ROOT/pages/bundles/meaningfy-devops/devops-agents.adoc).
- **`skillery-feedback` in `meaningfy-core`.** Say "report this to skillery" when a skill or agent
  lets you down, or "we need a skill for X": the agent collects the prompt, the output and the
  version, removes anything private, shows you the draft and files the issue on
  `meaningfy-ws/skillery` once you agree.

### Changed

- **`ci-cd-delivery` requests deploys from the stacks repository.** The app repo no longer points at
  a `devops-toolkit` reusable workflow; it asks `infrastructure-stacks` to deploy a pinned image (a PR
  that bumps it, or a dispatch), and `stack-operations` owns the deploy from there.

## [3.5.0] - 2026-10-27

### Added

- **The sales agent and five sales skills in `meaningfy-sales`.** Install the bundle to get
  `sales-agent`, which grooms your Odoo pipelines every working day, prepares meetings and drafts,
  and asks you only through decision cards at the top of its run note. Its skills: `sales-operations`,
  `sales-pipeline-custody`, `sales-accounts`, `sales-qualification`, `sales-conversations`. It needs
  Odoo, Google Workspace and a `sales-config.yaml` in your vault; setup and scheduling are in
  [`docs/environment/sales-agent.md`](https://github.com/meaningfy-ws/skillery/blob/v5.6.0/docs/modules/ROOT/pages/bundles/meaningfy-sales/sales-agent.adoc).
  Its daily note is one file a day: a morning plan (whom to talk to, answer or chase, re-checked
  against Odoo so finished work is not carried) and an evening record that gives every deal touched
  a next step. Every item needing attention is listed, ranked P1–P3 with day-over-day counts; the
  weekly review and plan caps your daily actions. Say "Owner: <deal> is won" or "lost" and it is
  done. Your booking link and an offer catalogue note (offerings, commercial structures, approved
  prices) live in your vault configuration.
- **Decision cards.** `executive-communication` now owns the shape of a request a reader decides
  later and alone; `meaningfy-voice` gains the outreach-email channel.

### Changed

- **The offer ladder is renamed:** the Light tier is now the **discovery workshop**, the Deep tier the
  **Proof of Value**, and the build that follows it **Scaling**. What each includes is unchanged.
- **Qualification has one owner:** `sales-qualification` holds the prospect questions;
  `semantic-consulting-coach` keeps the coaching posture, and `proposal-writing` starts from a
  qualified need.

## [3.4.0] - 2026-10-27

### Fixed

- **Claude Desktop can add the marketplace.** Add `meaningfy-ws/skillery` in Claude Desktop (it reads
  the default branch, `develop`) and install any bundle. The cause was a missing
  `.claude-plugin/plugin.json` in each bundle, which claude.ai's marketplace sync needs; every bundle
  now ships one. Install ids are unchanged.

### Changed

- **`bundles/` is committed on every branch, `develop` included**, as generated links into `skills/`
  and `agents/` plus one `plugin.json` per bundle, so the default branch is always installable on
  Claude Desktop.
- **Each bundle's version lives in its `plugin.json`** (from `VERSION`); `/plugin` still shows the
  release number.

### Action needed (contributors)

- **Run `make bundles` after any change to `bundles.yaml` or the root `VERSION`** and commit the
  result; `make validate` fails on a stale link or `plugin.json`. Never edit `bundles/` by hand.
- **Test unreleased work from GitHub, not a local folder:** the Claude Code CLI skips symlinked agent
  files when a marketplace is added from a local path.

## [3.3.1] - 2026-10-27

### Action needed (users)

- **Install from the `releases` branch** (it replaces `dist`): on Claude,
  `/plugin marketplace remove meaningfy-skillery`, then
  `/plugin marketplace add meaningfy-ws/skillery#releases` and reinstall your bundles; on opencode,
  use `git+https://github.com/meaningfy-ws/skillery.git#releases`. A marketplace added from
  `develop` (the default) or `#dist` does not follow releases.

### Changed

- **`/plugin` shows the release number** (each bundle carries `VERSION`) instead of a commit id.
- **Release tags are on the `releases` branch**, so `meaningfy-ws/skillery#vX.Y.Z` installs one exact
  release (from the next release on).
- **Bundles on `releases` are real files, not symlinks**, so the marketplace syncs on claude.ai and
  Claude Desktop too (re-add it there after the next release), and Windows no longer needs
  `core.symlinks`.

### Action needed (contributors)

- **[`docs/development/releasing.md`](docs/modules/ROOT/pages/development/releasing.adoc) is the release convention:**
  `.github/workflows/releases.yml` (was `dist.yml`) publishes `releases` and tags it when a
  `release/X.Y.Z` merge lands on `main`; do not tag by hand.

## [3.3.0] - 2026-10-27

### Action needed (users)

- **opencode installs now come from the `dist` branch too:** replace `#develop` with `#dist` in the
  `npm exec --package='git+https://github.com/meaningfy-ws/skillery.git#…'` command and in
  `npx skills add meaningfy-ws/skillery#…`. Only released skills and agents are installable on
  either CLI.
- **Claude Code installs now come from the `dist` branch.** `develop` no longer carries the
  generated `bundles/` tree, so a marketplace added from `meaningfy-ws/skillery` stops loading the
  bundles. Re-add it once: `/plugin marketplace remove meaningfy-skillery`, then
  `/plugin marketplace add meaningfy-ws/skillery#dist`, then reinstall your bundles
  (`/plugin install <bundle>@meaningfy-skillery`). `dist` moves at each release; later updates work as
  before with `/plugin marketplace update`. opencode installs are unchanged.
- **`proposal-writing` and `estimation` moved from `meaningfy-consulting` to the new
  `meaningfy-sales` bundle**, which requires `meaningfy-consulting`. If you use either skill, install
  `meaningfy-sales`: on Claude, `/plugin install meaningfy-sales@meaningfy-skillery`; on opencode,
  `skillery-opencode install meaningfy-sales`. `meaningfy-consulting` keeps
  `semantic-consulting-coach`, `decision-package` and `executive-communication`.

### Added

- **`meaningfy-voice`** in `meaningfy-core`: the Meaningfy company voice profile as its own
  foundation skill, so every skill that writes for Meaningfy loads the same voice. Installing
  `meaningfy-core` brings it.
- **Three agents:** `system-architect` and `conceptual-modeller` (in `meaningfy-architecture`) are
  thinking partners that design a system or build a domain model with you, saying what they think
  and plan before each step; `proposal-writer` (in `meaningfy-sales`) turns a client's requirements
  into a proposal or offer email. All three are `experimental`.
- **`docs/future-features.md`:** every feature still to build, which use
  cases it serves, the material it needs, and the change that will build it. It replaces the roadmap
  in `docs/catalogue-architecture.md`.
- **Voice channel placeholders** in `meaningfy-voice` (`references/channels/`: LinkedIn, blog,
  offer, internal message); until each is written, the default voice applies.
- **Three more use cases:** advisory engagement (UC-W22), client delivery and project management
  (UC-W23) and content creation for LinkedIn and blogs (UC-W24); every skill now serves at least one
  use case.
- **The use-case catalogue** (`use-cases/`, 21 White use cases) and its gap map
  [`docs/use-cases.md`](docs/modules/ROOT/pages/development/use-case-gap-map.adoc): what the catalogue serves today, by area and status.
- **Four `area` facet values:** `operations`, `business`, `legal`, `design`.
- **[`docs/catalogue-architecture.md`](docs/modules/ROOT/pages/development/catalogue-architecture.adoc):** the catalogue's model, where
  each part lives, and the proposed target bundles, agent roster and roadmap.
- **[`evals/README.md`](tests/evals/README.md):** how to run a skill's trigger set or an outcome suite, and
  that every model run is approved with its estimate first.

### Changed

- **Every use case is written out in full:** who is served and how, the steps (with the points
  where you decide), what comes out, how success is shown, how a miss becomes a fix, and what is
  released or planned. Each says how confident its text is and what only the owner can answer.
- **`project-setup` now copies the OpenSpec `meaningfy` schema when installed:** the schema ships in
  the skill (`assets/openspec-schema/meaningfy/`); the old path never resolved.
- **`semantic-consulting-coach` carries Meaningfy's engagement lifecycle**
  (`references/engagement-lifecycle.md`, moved from `docs/ai-sales/`), so an installed coach has
  the commercial model it applies.
- **`linkml-engineering` ships its Neo4j generators** in `scripts/linkml_neo4j/`, so an installed
  skill has them. `project-setup`'s `scaffold.sh --neo4j` takes their folder from
  `--linkml-generators` (or `LINKML_NEO4J_DIR`) when the skills are installed.
- **Installed skills no longer carry links that lead nowhere:** links into this repo's docs and
  five broken links to old skill paths are gone; each skill states the fact or names the skill.
- **The README's documentation section has three doors:** Install, Use (starting from the use cases)
  and Develop.
- **UC-W8, UC-W19 and UC-W20 are full use cases:** stakeholders, preconditions, minimal guarantees
  and a main success scenario, which their agents' scenarios follow. UC-W19 and UC-W20 are now
  `covered`; UC-W8 stays `partial` until the company-style PDF exists.
- **`linkml-engineering` and `modelling-conventions` have trigger probes** against their
  neighbours, so a request about LinkML authoring or modelling conventions is checked to reach the
  right skill.
- **Related links between skills are now reciprocal or deliberately one-way:** nine pairs gained
  their return link; eleven stay one-way as a "see also" sentence.

### Action needed (contributors)

- **A use case follows [`docs/development/use-case-template.md`](docs/modules/ROOT/pages/development/use-case-template.adoc):**
  the Cockburn core plus Extensions, Out of Scope, Artefacts, Evidence, Feedback Loop, Slices and Open
  Points (with a confidence rating); `use_case_catalogue` fails a missing section.
- **A skill or agent in no bundle is work in progress, not an error.** It may live on `develop`; the
  catalogue map lists it under "Unreleased (WIP)", `dist` leaves it out of every release, and nothing
  released may delegate to or load it (`wip_isolation`). Listing it in `bundles.yaml` releases it.
- **Folders moved (git history follows each file):** `docs/development-method.md` →
  `docs/development/README.md`, the method's one home, which also holds `docs/catalogue-architecture.*`,
  `spec/*.md` (now `creating-skills.md`, `governance.md`, `agent-template.md`, `skill-template.md`,
  `agent-skills-spec.md`), the spine docs (`spine/README.md` → `spine.md`) and the hook docs;
  `spine/golden-thread.md` → `skills/epic-planning/references/`; `spine/openspec-version.txt` →
  `openspec/`; `hooks/inventory.yaml` → `hooks.yaml`; `prompts/global-prompt.md` →
  `docs/environment/` (the AGENTS template is `project-setup`'s); `evals/` → `tests/evals/`;
  `docs/{ai-coding,ai-consulting,ai-sales,engineering-standards,philosophy}/` and
  `docs/roles-and-raci.md` → `docs/practice/`; `tools/linkml_neo4j/` →
  `skills/linkml-engineering/scripts/linkml_neo4j/`. Only `skills/`, `agents/`, `use-cases/`,
  `openspec/`, `docs/`, `tools/`, `tests/`, `.github/` and `.claude-plugin/` may sit at the top level
  (`top_level_folders`), and a skill may link nothing outside its own folder (`cross_skill_paths`).
- **`bundles/` is no longer committed:** it is git-ignored, `make bundles` creates it locally, and
  `.github/workflows/dist.yml` publishes it on `dist` at each release. To test unreleased work on
  Claude Code, push a throwaway branch with the tree force-added (`git add -f bundles`).
- **The `purpose` facet now names Meaningfy's activities:** `software-development`, `modelling`,
  `client-delivery`, `advising`, `content`, `offers`, `proposals`, `crm`, `devops`, `knowledge`
  (`facets.yaml`). `writing`, `offering`, `planning`, `building`, `quality` and `delivery` are gone;
  every skill and agent is re-tagged, and a new skill or agent picks the activity it serves.
- A skill never links into another skill's folder; it names the skill (`cross_skill_paths` in
  `make validate`). A resource two skills need moves into a foundation skill.
- A file in `use-cases/` must pass `use_case_catalogue`; `make skill-inventory` renders the gap map.
- **The `dist` branch** is published by `.github/workflows/dist.yml` on each release tag `v*`: the
  release's tree plus the generated `bundles/` links, one appended commit per release, tagged
  `<tag>-dist`. Its commits never enter `develop`; never edit or force-push it.
- **External dependencies live in [`dependencies.yaml`](dependencies.yaml)**, one entry each (source,
  pin, provenance, opencode status, per-CLI install). The dependency tables in
  `docs/environment/dual-cli/compatibility.md` and `mcp-setup.md` are generated from it by
  `make skill-inventory`; edit the register, not the tables (`dependencies_register` and the drift
  test in `make validate`).
- A `partial` or `missing` use case must name a `change` listed in `docs/future-features.md`
  (`use_case_changes_registered` in `make validate`).
- Every skill and agent must appear in some use case's `served_by` (`use_case_coverage` in
  `make validate`); a new one comes with its use case.
- A skill's trigger set lives in `evals/triggers/<skill>.json` (20 queries, seeded from its probes);
  `executive-communication` has the first one.

## [3.2.0] - 2026-10-26

### Action needed (users)

- **If you use `meaningfy-building`, also install `meaningfy-architecture`.** The developer bundle
  now declares it as a requirement: `cosmic-python` and `project-setup` hand off to the architecture
  skills. On Claude: `/plugin install meaningfy-architecture@meaningfy-skillery`; on opencode:
  `skillery-opencode install meaningfy-architecture`. The catalogue map lists every bundle's
  requirements.

### Action needed (contributors)

- Every skill and agent now declares six facets under `metadata` (`purpose`, `area`, `subject`,
  `posture`, `stage`, `maturity`), each from the vocabulary in `facets.yaml`; `metadata.category` is
  gone. `make validate` fails a missing or unknown value.
- A skill named on another skill's `**Delegates:**` line in a different bundle needs that bundle in
  `requires:` in `bundles.yaml`; `meaningfy-core` requires nothing, and cycles fail validation.
- A new documentation file needs a row in the register (`docs/development-method.md` §8).
- `make validate` now rejects skill frontmatter keys outside the Agent Skills specification (except
  the Claude-only `argument-hint` and `disable-model-invocation`), non-string `metadata` values, and
  descriptions over 1,024 characters. Put a skill version under `metadata.version`, not at the top
  level.

### Changed

- Five skills point to neighbours in other bundles as "related" instead of handing off to them
  (`guardrails`, `estimation`, `executive-communication`, `linkml-engineering`, `vault-setup`), so
  installing one bundle never leaves a hand-off dangling.
- The skill-development method now cites the published methods instead of restating them:
  superpowers `writing-skills` for writing and testing a skill, the agentskills.io specification for
  format, size and descriptions, and OWASP Agentic Skills Top 10 for third-party content.
- Tests are proportionate: a new skill, a boundary move or a discipline rule needs a baseline run; a
  wording, link or description change needs probes only.
- Descriptions say what a skill does and when to use it ("Use this skill when…"); 600 characters is
  the target, reported as an advisory note.
- A rule that must hold every time is a hook in `hooks/inventory.yaml`, not skill prose.
- One authoring guide: `spec/CREATING_SKILLS.md` (CONTRIBUTING.md is now a short entry page; the
  authoring texts went from 1,414 to about 700 lines).

### Added

- The catalogue map (`docs/skill-inventory.md`) shows skills **and agents** by bundle and by facet
  (purpose, area, subject, posture, stage, maturity), with each bundle's requirements.
- The documentation register in `docs/development-method.md` §8: every doc, whether generated or
  hand-written, and what it owns.
- An on-demand GitHub Actions workflow, `plugin-eval`, that runs `claude plugin eval` for one bundle
  with a cost ceiling; it never runs on pull requests or releases and needs the `ANTHROPIC_API_KEY`
  repository secret. A first suite lives in `evals/meaningfy-consulting/`.
- Advisory notes for long descriptions and for skills over the specification's size budget.

## [3.1.0] - 2026-10-26

### Action needed (repos scaffolded with `project-setup`)

- `project-setup` now makes `AGENTS.md` the canonical agent instructions and `CLAUDE.md` a thin
  pointer that imports it, as two regular files. If your repo has the old symlink
  `AGENTS.md -> CLAUDE.md`: remove the symlink, move the content of `CLAUDE.md` into `AGENTS.md`, and
  make `CLAUDE.md` a pointer (`@AGENTS.md`). Repos that are not converted keep working; re-running the
  scaffold reports the symlink instead of replacing it.

### Action needed (vault owners)

1. **Re-run `vault-setup`** from your owner folder. It adds the `.trash/` folder, the root
   `README.md`, the `impact-filter` and `work-shape` templates and the new `skill-change` template,
   and reports the permission changes below. It never overwrites a file you have; compare and copy
   what it reports.
2. **Update your permission settings:** `mv` and `rm` now ask instead of being denied, and the
   scheduled `vault-daily` command line gains `--disallowedTools "Bash(mv:*)" "Bash(rm:*)"` (see
   `vault-setup`'s `scheduler.md`).
3. **Remove your local rules** for `artefacts/`, `07 Perso/` projects and `04 Daily/<agent>/` from
   your vault's `AGENTS.md` ("Vault-specific conventions"): the skills now carry them.

### Added

- **Vault:** you can ask an agent to delete, move or rename notes in the session. It lists the paths,
  names the notes that will show a broken link, moves deleted notes to `.trash/`, and works with
  Obsidian closed when the note's name is unique.
- **Vault:** personal projects live in `07 Perso/` (private, never shared); every project keeps its
  standing files at the root and everything else in `artefacts/`; deployed agents write their run
  notes in `04 Daily/<agent>/`.
- **Vault:** new kinds `impact-filter` and `work-shape`; `vault-promote` checks a kind's required
  sections as well as its properties.
- **Vault:** a root `README.md` that tells a person what each folder is for; agents answer questions
  about your projects from the vault, not from chat memory.
- **Writing:** `writing-antipatterns` flags claims that promise more than the method delivers (U7)
  and verbs impossible for their subject (U8), and treats negative framing by genre (A14).
- **Writing:** `executive-communication` asks for the register first (teach, decide or bind). For a
  quotation, SoW or tender it writes only the cover message and keeps the formal register.

### Changed

- The vault skills resolve projects and move notes through one rule in `vault-conventions`.
- The engineering-standards and dual-CLI setup docs are shorter: they link to the skills instead of
  restating them.
- **`project-setup`:** a scaffolded repo now gets `AGENTS.md` as the canonical agent instructions and a
  thin `CLAUDE.md` that imports it, as two regular files. There is no symlink any more. If your repo
  has `AGENTS.md -> CLAUDE.md`, replace the symlink: move the content into `AGENTS.md` and make
  `CLAUDE.md` the pointer.
- `docs/engineering-standards/coding-prompt.md` keeps its full text; its header now explains that
  `prompts/global-prompt.md` is only a pointer, so there is nothing to keep in sync.
- `prompts/CLAUDE.md.template` is renamed `prompts/AGENTS.md.template`, after the file it fills.
- A vault `skill-change` note now has the fields of the GitHub defect form, so it can be filed as an
  issue by copying.

## [3.0.0] - 2026-10-26

### Action needed

1. **Claude, if you use `epic-planner`, `implementer` or `code-reviewer`:** these agents now come
   only with the `meaningfy-building` bundle. The ids `meaningfy-core:code-reviewer`,
   `meaningfy-consulting:…`, `meaningfy-architecture:…` and `vault-assistant:…` for them disappear.
   Install `meaningfy-building` to keep them.
2. **Claude, everyone:** run `claude plugin marketplace update meaningfy-skillery`, then
   `claude plugin update <bundle>@meaningfy-skillery` for each bundle you have. No reinstall is
   needed.
3. **Windows:** enable Developer Mode and run `git config --global core.symlinks true`. If you added
   the marketplace before that, remove and re-add it (`claude plugin marketplace remove
   meaningfy-skillery`, then `claude plugin marketplace add meaningfy-ws/skillery`): an update keeps
   the bundle links as text files, and the bundle then loads no skills.
4. **opencode:** rerun your install command. With `--global` or `--project` it now also installs the
   bundle's agents; if an agent file of the same name is already there and the installer did not
   put it there, it stops and names the file (move it, or rerun with `--force`). The
   `OPENCODE_CONFIG_DIR=.opencode` direct-checkout route is gone; from a
   checkout, run `node tools/skillery-opencode.mjs install <bundle> --project` instead.
5. **Cowork / Claude Desktop:** this layout was verified on the Claude Code CLI only. If a bundle
   loads different skills or agents there, report it with the Defect issue template.

### Changed

- **Bundles are declared once, in `bundles.yaml`.** Claude bundles now load exactly their own skills
  and agents: 3 agent registrations instead of 15, and a plugin cache of about 1.9 MB instead of
  about 57 MB. opencode installs skills straight from `skills/`, and renders the bundle's agents at install time
  (`--global` / `--project`; `--target` installs skills only). Rerunning `skillery-opencode install`
  removes the skills and agents it installed earlier that no installed bundle carries any more.
- **12 skill descriptions are quoted** (`conceptual-modelling`, `estimation`,
  `executive-communication`, `proposal-writing` and eight `vault-*` skills) so strict loaders
  (opencode, `npx skills`) read them instead of skipping them. The wording is unchanged.
- **Agents follow one written standard** (`spec/agent-template.md`), checked by `make validate`.
  `implementer` no longer commits: it reports, you commit. `code-reviewer` reviews one lens per
  dispatch; ask for a lens (L1–L5), or five for a full review. `epic-planner` returns question rounds
  for you to answer instead of asking mid-run.
- **opencode agents** are rendered from their declared `type` (`mode: subagent` for all three), load
  their skills through a body line instead of an unsupported `skills` field, and get a theme colour.

### Removed

- The committed `.opencode/` tree, `opencode.json` and `make generate-opencode`.
- The opencode direct-checkout route (`OPENCODE_CONFIG_DIR=.opencode`).
- The committed `PARITY.md` / `GAP.md` reports; run `make opencode-report` to print them.

## [2.11.0] - 2026-09-15

### Changed

- **The Meaningfy lifecycle is redefined as three parallel `ai-*` domains**, each with one runbook,
  one Definition of Done and role playbooks: `docs/ai-coding/` (build, tightened; the build plane
  ADLC/MDLC-lite/SDLC replaces the retired two-tier framing), `docs/ai-sales/` (the commercial process,
  new) and `docs/ai-consulting/` (advisory and discovery methodology, new, with named extension points
  for maturity assessment, Wardley mapping and enterprise/process modelling). The Definition of Done
  splits into a Builder's DoD and a Shipper's DoD, and six Meaningfy roles with a RACI matrix are added,
  including the Work Shaper.
- **Commercial model corrected** in `semantic-consulting-coach`, `decision-package` and
  `proposal-writing`: presale is the only free stage; Discovery & Onboarding replaces the P0/P1 labels
  with a Light workshop or a Deep assessment; the outcome is Semantic Layer adoption in six sellable
  building blocks.
- **Environment and tooling docs moved** into one `docs/environment/` cluster (dual-CLI, OpenSpec setup,
  environment setup); `docs/engagement/`, `docs/how-we-work/` and `docs/services/` are retired.

### Fixed

- **`repo_lint` link check**: link targets may hold one level of parentheses and are percent-decoded
  before the existence check, so a filename such as `Handbook (2026) (1).pdf` resolves.
- **Spine validation**: six requirements in the in-flight lifecycle changes now carry their SHALL on
  the first line, as the pinned openspec 1.4.1 requires (no wording changed).
- **`vault-setup`**: the scheduled `vault-daily` run can read mail and calendar and write its note
  headless (read-only connector tools and memory `recall` allowed; `--permission-mode acceptEdits`),
  and the final check covers trusting the vault folder in Claude Code.

## [2.10.0] - 2026-09-15

### Added

- **`vault-assistant` workflow bundle (nine skills).** The skills that maintain a personal Obsidian
  vault: `vault-setup` (bootstrap and check a vault and its tooling), `vault-conventions` (kinds,
  properties, links, binaries, memory etiquette), `vault-project` (charter gate, close and archive),
  `vault-resume` and `vault-capture` (session start and end), `vault-promote` and `vault-tidy`
  (curation after a yes, moves through the Obsidian CLI), `vault-planning` (year, quarter OKRs,
  month, week) and `vault-daily` (the morning note, drafts only). Needs the external
  `obsidian@obsidian-skills` plugin and the company memory. Change: `add-vault-assistant`.

### Changed

- Bundles are four role bundles plus one workflow bundle (`catalogue-governance`,
  `dual-cli-generation`, `dual-cli-distribution`).

## [2.9.0] - 2026-07-24

### Added

- **`writing-antipatterns` skill (`meaningfy-core`).** The register/genre-conditional catalogue of
  how writing fails: a genre map (Tutorial, How-to, Reference, Explanation, Decision, Decision
  record, Contract/specification, Coaching dialogue), a short list of defects that apply regardless
  of genre, and a single-sourced inversion matrix of genre-conditional antipatterns — a rhetorical
  question is craft in an explainer and a defect in an ADR, and the catalogue names exactly where
  each move flips. Per-genre reference files are pointer tables only, never restating an entry, so
  the catalogue doesn't commit its own "uncontrolled duplication" antipattern. Every writing-family
  skill gets a `Related:` cross-link; `explanatory-writing`'s single-home requirement expands to
  include it.
- **Tested Neo4j-targeting LinkML generators (`tools/linkml_neo4j/`).** A Cypher-constraint
  generator and a neomodel OGM generator, vendored as tested repo tooling — not a skill asset, per
  skill-repo governance. Fixes real bugs in the generators' original (external) form: relationship
  targets now resolve correctly against abstract LinkML classes (real Python inheritance mirrors the
  schema's `is_a` hierarchy), existence constraints are emitted for required multivalued
  scalar/enum properties, and an opt-in slot annotation lowers to a generated Neo4j index.
  `project-setup` projects both generators into a consuming repo via a new `--neo4j` scaffold flag,
  conditional on the project using LinkML with a Neo4j target. `linkml-engineering` documents and
  cites the generators without owning them.
- **`docs/skill-inventory.md`, generated.** A skill-by-skill map (purpose, category, dependencies,
  and a related-skills graph) plus per-bundle tables, generated by `tools/skill_inventory.py` with a
  freshness test guarding drift. `README.md` now points here for the per-skill picture instead of
  carrying it inline.

### Changed

- **Install docs rewritten** as a literal, audience-scoped step-by-step (`docs/environment-setup.md`,
  the two per-CLI runbooks, and the reference annex), replacing a narrative walkthrough.
- **README skill count corrected**: 23 skills across the 4 role bundles (was previously stated as 20,
  a stale count predating several additions).

### Fixed

- **`tools/opencode_gen`** no longer mirrors `__pycache__`/`.pyc`/`.pyo` into `.opencode/` when a
  skill directory happens to contain importable Python.
- **CI dependency gap**: `click`, `linkml`, `neomodel`, and `jinja2` — all imported by
  `tools/linkml_neo4j`'s generators and their tests — were missing from `requirements-dev.txt`,
  passing locally only because a dev venv already had them installed. Verified against a genuinely
  clean venv.
- **OpenSpec validator quirk**: its SHALL/MUST keyword check only scans a requirement's first
  physical line, not the full paragraph — a requirement leading with a multi-line list before
  reaching `SHALL` failed `validate-spine` in CI despite reading fine. Worth remembering for future
  spec authoring.
- Archived the `linkml-neo4j-generators` change (completed in a prior session but never archived);
  corrected a stale spec delta in the process — it still named the generators' pre-relocation path.

## [2.8.0] - 2026-07-10

### Added

- **`modelling-conventions` skill (`meaningfy-architecture`).** The shared, representation-agnostic
  modelling-craft layer — naming discipline, modelling anti-patterns, and editor-guiding guardrails —
  reused by the modelling skills the way `cosmic-python` is reused by the build skills. Carries the two
  load-bearing principles: decouple attributes into reusable first-class properties, and identify
  everything by a stable URI (implicit by default).
- **`linkml-engineering` skill (`meaningfy-architecture`).** The operational LinkML craft, positioned
  **downstream of an existing model or spec — never greenfield**: derive LinkML from a UML model / text
  spec / model2owl output / existing model; author with LinkML-specific mechanics (reusable `slots:`,
  the URI-as-datatype artifice, implicit `class_uri`/`slot_uri`, enums, schema-level constraints);
  generate the full target set with custom templates and `make`-target automation (including diagrams)
  and **per-module** output; and establish quality gates **chosen with the user, not imposed**.
  Complete, correct OWL/SHACL generation is a first-class outcome (with MUST-have element lists).

### Changed

- **`conceptual-modelling` refocused.** Sheds its LinkML-operational overhang (relocated to
  `linkml-engineering`) and its generic conventions (relocated to `modelling-conventions`), keeping the
  living conceptual model, UML conceptual modelling, the model-source decision, terminology, and the
  concept-level ontology policy. Boundary/description retuned; delegation pointers added.
- **`project-setup` gains a conditional LinkML branch.** When a project uses LinkML it scaffolds the
  gates, transformation automations, and per-module artefact layout owned by `linkml-engineering`;
  otherwise it skips them.
- **Boundary references repointed** in `architecture` and `cosmic-python` so LinkML authoring/generation
  routes to `linkml-engineering`, not `conceptual-modelling`.

## [2.7.3] - 2026-07-01

### Changed

- **README + CONTRIBUTING made CLI-symmetric and accurate.** The README Installation step is now a
  CLI-neutral intention that links the Claude Code and opencode runbooks as peers; the external-deps
  and "Uninstall & conflicts" sections state the real per-CLI status (7/8 deps work on both CLIs;
  `code-review` is a Claude-only optional runner). `CONTRIBUTING.md` gains the dual-CLI contributor
  path (`make generate-opencode`, CLI-agnostic bodies) and fixes stale/contradictory guidance (the
  `EXPECTED_BUNDLES` claim, the "What's inside" table instruction, the Progressive Disclosure
  example). The `dual-cli/compatibility.md` matrix now classifies every referenced dependency.

## [2.7.2] - 2026-06-30

### Changed

- **Durable spec updated.** The `dual-cli-distribution` capability gains the *Single-home dual-CLI
  authoring rule* requirement (synced from the now-archived `dual-cli-docs-refactor` change): the
  "works on both CLIs" rule has one canonical home (`AGENTS.md`), and install docs form a single
  hierarchy (README → `environment-setup.md` → per-CLI runbooks) with `docs/dual-cli/` as a reference
  annex. No code or behaviour change.

## [2.7.1] - 2026-06-30

### Changed

- **Dual-CLI documentation re-seated.** The README now documents opencode support;
  `docs/environment-setup.md` is the dual-CLI install canon (a "choose your CLI" fork), and
  `docs/dual-cli/` is reframed as the reference annex. The "works on both CLIs" authoring rule is
  consolidated into a single canonical **Dual-CLI authoring rules** section in `AGENTS.md` that the
  other docs link rather than restate. Corrects stale inverted-binding wording and the skill count
  (18 → 20). New `dual-cli-distribution` requirement: *Single-home dual-CLI authoring rule*.

## [2.7.0] - 2026-06-29

### Added

- **Dual-CLI distribution — the catalogue now runs identically on Claude Code and
  opencode from one set of sources.** Skills, agents, command content, and hook
  *intent* are authored once and projected to both CLIs, with verified parity. New
  `dual-cli-distribution` capability spec.
- **opencode tree generator** (`tools/opencode_gen`, `make generate-opencode`).
  Reads the single sources of truth (`skills/`, `agents/`, `marketplace.json`,
  `VERSION`) and emits a deterministic committed `.opencode/` tree — skills
  pass-through, agent frontmatter mapped (model alias → `provider/model-id`,
  tools/`disallowedTools` → opencode tool/permission), four role bundles, and
  `opencode.json` — plus committed parity and gap reports. Anything unmappable is a
  recorded `Gap`, never a silent drop. New `dual-cli-generation` capability spec.
- **Three new gates wired into `make validate`** (via `tools.repo_lint`): **drift**
  (committed tree ≠ regenerated), **parity** (an artifact lacks an equivalent or
  gap on one CLI), and **version-sync** (a tree's version ≠ `VERSION`), plus a
  coverage check that every source artifact is mapped or gap-recorded.
- **Pinned opencode version** in `.opencode-version` (`1.17.11`); the generated
  tree conforms to that version's format.
- **Single-`VERSION` rule** — the root `VERSION` file is now the only version
  source; `marketplace.json` `metadata.version`, `opencode.json`, and the
  `.opencode/` bundle manifest all derive from it and are gate-checked for
  agreement.
- **Hook intent inventory** (`hooks/inventory.yaml` + `README.md` + `bindings.md`):
  single-sourced hook intent classified by mechanism (`git`/`ci`/`agent`) and phase
  (`quality`/`phase-gate`); git/ci bindings are shared across CLIs, agent bindings
  render per CLI.
- **Per-CLI documentation** under `docs/dual-cli/` — Claude and opencode setup
  pages over a shared source→CLI mapping reference, an external-dependency/baseline
  compatibility matrix, per-tool MCP setup templates (no config committed), and the
  skill-body CLI-agnosticism audit.

### Changed

- **Root binding inverted**: `AGENTS.md` is now the canonical, CLI-agnostic
  operating manual (read natively by opencode); `CLAUDE.md` is a thin pointer that
  carries only Claude-specific guidance. The previous symlink between them is
  removed. Maintenance docs note that `.opencode/` is generated and must be
  regenerated with `make generate-opencode` after touching any source.

## [2.6.1] - 2026-06-25

### Fixed

- **PR review now fans out five subagents in parallel, one per lens.** The
  standalone mode gained an explicit *Dispatch contract* — a single combined
  subagent is called out as a defect — fixing the case where only one subagent ran.
- **The review checklist is now catalogue-complete.** The curated subset of ids is
  replaced by a methodical per-lens procedure scoped to a region of the
  `cosmic-python` standard: each lens traverses **every** `PR-*`/`BP-*`/`AP-*` in
  its region plus the matching SKILL sections, so coverage is complete by
  construction and survives catalogue growth. The `code-reviewer` agent is hardened
  to run exactly one lens and refuse a combined pass.

## [2.6.0] - 2026-06-25

### Added

- **Two-mode, five-lens PR review.** `meaningfy-code-review` now defines two
  review modes — **standalone** (the read-only analysis, run as five single-lens
  subagent passes and aggregated) and **interactive** (a thinking-partner protocol
  in the main thread, entered when the developer discusses the PR) — with an
  always-subagent isolation rule that keeps review reasoning out of the
  implementation context.
- **Five review lenses**, one subagent run each, as MECE views over the existing
  checklist: L1 Security & safety, L2 Spec-correctness & tests, L3 Architecture
  conformance, L4 Principles & clean code, L5 Fit, elegance & refactoring. Lenses
  anchor to existing `cosmic-python` catalogue ids — no new ids minted.
- **Fit & refactoring investigation** (lens L5, recommendations-only): assesses how
  new code and the existing code it touches could be refactored for a crisper fit,
  with `gitnexus` blast radius on each candidate.
- New `pr-review-modes` capability spec synced into `openspec/specs/`.

### Changed

- `code-reviewer` agent scoped to **one lens per subagent run** (lens input;
  default dispatches all five), staying read-only and isolated from implementation
  context.

## [2.5.1] - 2026-06-23

### Fixed

- **Spine lifecycle validator hardened against three mechanical flakes** found by
  driving the spine end-to-end:
  - **Archive link depth** — `openspec archive` copied a delta's relative links
    into `specs/` verbatim, leaving over-deep `../` links. Added
    `normalize_spec_links` (a `--fix` mode + `make fix-spec-links`) that recomputes
    depth from the file's location; `broken_links` remains the safety net.
  - **`EXPECTED_BUNDLES` duplication** — bundle membership is now read from
    `marketplace.json` (single source of truth) instead of a hand-kept copy in the
    validator; only the four role names are pinned. Adding a skill no longer edits
    the validator. Placement invariants kept: known role, single home, every skill
    dir registered.
  - **Un-groomed spec `Purpose`** — `make validate` now fails on a `TBD - created
    by archiving` placeholder.

### Changed

- `spec-stewardship` documents the post-archive `make fix-spec-links` step.

## [2.5.0] - 2026-06-23

### Added

- **`explanatory-writing` skill** (`meaningfy-core`) — the craft that makes
  Diátaxis Explanation-quadrant prose read clearly: controlling metaphor,
  concrete-beside-abstract, self-answered question pivots, an 8-axis voice schema,
  positive-default knobs cross-linked to the existing house voice
  (`company-voice.md`, inherited not forked), and variant-batch validation.
- **Writing reference discipline** — writing knowledge lives only in the
  writing-skill family; `technical-writing`, `executive-communication`, and
  `epic-planning` gain by-reference hooks. No bundle reorg.

### Changed

- Archived the `voice-extension-and-enhancement` and `catalogue-ux-and-docs`
  changes, merging their spec deltas into `openspec/specs/`.
