# distribution Specification

## Purpose
How the catalogue ships to Claude Code from one set of sources: one `VERSION` and one
`bundles.yaml` render the marketplace, every bundle's `plugin.json` and the committed `bundles/`
tree through `make bundles`, under a drift gate; `AGENTS.md` stays canonical, frontmatter strict
YAML and skill bodies CLI-agnostic; external dependencies are registered once; and the retired
second distribution stays out, checked by lint, until an EPIC revives it.

## Requirements

### Requirement: Single version source
The repository SHALL contain a root `VERSION` file as the only source of version truth. The
bundle renderer SHALL write its value into the Claude `marketplace.json` `metadata.version`, every
`bundles/<bundle>/.claude-plugin/plugin.json` `version`, the npm `package.json` `version` and the
`QUALITY_VERSION` pin of `skills/project-setup/assets/templates/root/Makefile.tmpl`, and
`make validate` SHALL fail when any of them declares a version differing from `VERSION`.

#### Scenario: Versions derive from VERSION
- **WHEN** `VERSION` is set to a value and `make bundles` runs
- **THEN** `marketplace.json` `metadata.version`, every `plugin.json` `version`, `package.json`
  `version` and the `Makefile.tmpl` pin all equal that value

#### Scenario: Version mismatch fails
- **WHEN** `marketplace.json`, a `plugin.json`, `package.json` or the `Makefile.tmpl` pin declares
  a version differing from `VERSION`
- **THEN** `make validate` fails and names the file

### Requirement: AGENTS.md canonical, CLAUDE.md pointer, no symlink
`AGENTS.md` SHALL be the canonical, CLI-agnostic root binding. `CLAUDE.md` SHALL be a thin Binding
that instructs the agent to read `AGENTS.md` and carries only Claude-specific addenda. There SHALL
be no symlink between them, and `AGENTS.md` SHALL NOT contain Claude-only paths, tool names, or
invocation forms.

#### Scenario: Any agent CLI reads a CLI-agnostic canonical file
- **WHEN** any agent CLI reads `AGENTS.md`
- **THEN** its referenced paths, tool names, and command forms carry no Claude-only form

#### Scenario: Claude is pointed to the canonical file
- **WHEN** the agent reads `CLAUDE.md`
- **THEN** it is instructed to read `AGENTS.md`, and `CLAUDE.md` adds only Claude-specific guidance

#### Scenario: No symlink couples the two
- **WHEN** the repository is inspected
- **THEN** `AGENTS.md` and `CLAUDE.md` are distinct regular files, neither a symlink to the other

### Requirement: MCP setup is documented, never committed
The repository SHALL document MCP server setup as an install-one-by-one section with a Claude
`.mcp.json` reference template per tool, and SHALL NOT commit or generate any MCP configuration.
Templates SHALL use environment-variable placeholders for all credentials.

#### Scenario: Each referenced tool has a template
- **WHEN** the catalogue references an MCP-backed tool
- **THEN** the MCP setup docs show its Claude config shape as a reference template

#### Scenario: No MCP config committed or generated
- **WHEN** the repository is inspected
- **THEN** no committed or generated MCP configuration file exists, and the templates carry env-var
  placeholders, not literal secrets

### Requirement: External dependencies are registered once
Every external plugin, skill, and MCP server the catalogue references SHALL have one entry in the
external dependency register `dependencies.yaml`, carrying its `claude_install` path. The
dependency tables in `docs/modules/ROOT/pages/environment/` SHALL be rendered from the register by
`make skill-inventory`, never edited by hand. The external dependencies themselves SHALL NOT be
generated.

#### Scenario: Every external reference is registered
- **WHEN** the catalogue references an external plugin, skill, or MCP server
- **THEN** the register has its entry with a `claude_install` path, and the rendered table lists it

#### Scenario: An entry without its install path is rejected
- **WHEN** a `dependencies.yaml` entry has no `claude_install`
- **THEN** `make validate` fails and names the entry

### Requirement: Claude install runbook
`docs/modules/ROOT/pages/environment/setup.adoc` SHALL present the Claude Code install path as a literal numbered
sequence of steps, where each step names exactly one runnable action — a copy-paste command block
or a single external link — plus at most one line of rationale, and the sequence SHALL end with a
verification step naming a command and its expected output. Each bundle, role or workflow SHALL
have a documented install path.

#### Scenario: Each bundle is installable
- **WHEN** a team member follows the documented install path for a bundle
- **THEN** they obtain that bundle's skills and agents

#### Scenario: Each step is a single runnable action
- **WHEN** a reader is on a numbered step in the runbook
- **THEN** that step contains exactly one command block or external link to act on, not a paragraph
  requiring interpretation or a forward reference to another document for the action itself

#### Scenario: A reader can verify their install succeeded
- **WHEN** a reader completes the last numbered step of the runbook
- **THEN** that step is a verification step naming a command to run and the output that confirms
  success

### Requirement: Version pins are linked from the runbook
Version numbers and dependency pins SHALL be linked to their single
source (`docs/modules/ROOT/pages/environment/setup.adoc`) rather than restated in the runbook.

#### Scenario: Version pins are not duplicated in the runbook
- **WHEN** a runbook step installs a versioned external dependency
- **THEN** the step links to `docs/modules/ROOT/pages/environment/setup.adoc` for the pinned version rather than
  restating the version number inline

### Requirement: Hook intent inventory
The repository SHALL contain a committed `docs/modules/ROOT/pages/development/` inventory as the single source of hook
intent, with both a machine-readable form and a human-readable table visible in the repo structure.
Each entry SHALL record intent, trigger, mechanism, phase, binding, and provenance, and a single
intent MAY carry several bindings. Provenance SHALL be either a source skill or an imperative rule
in a binding (a MUST/NEVER rule in `CLAUDE.md`/`AGENTS.md`).

#### Scenario: Inventory is the single source of hook intent
- **WHEN** a hook intent exists
- **THEN** it appears once in the committed `docs/modules/ROOT/pages/development/` inventory with its mechanism,
  phase, and provenance, and the human-readable table is visible in the repo structure

### Requirement: Hook bindings are classified
Each binding SHALL be classified on two
axes — **mechanism**: `git` (single shared implementation), `ci` (shared PR/Actions check), `agent`
(the intent rendered into a Claude Code agent hook), or `mod` (a rule enforced by a Claude Code mod
in strict mode); and **phase**: `quality` (commit/push-time) or `phase-gate`
(workflow-transition-time). Every `mod` binding SHALL match one rule id in the mod's strict rules,
and every such rule id SHALL have a `mod` binding.

#### Scenario: git hooks share one implementation
- **WHEN** a hook is classified as git-mechanism
- **THEN** a single shared implementation serves it and is not duplicated

#### Scenario: A mod binding without its rule
- **WHEN** `hooks.yaml` has a `mod` binding whose id no strict rule of the mod carries, or the mod
  has a strict rule with no `mod` binding
- **THEN** `make validate` fails, naming the id

### Requirement: Setup projects the hook inventory
Setup SHALL be able to project the inventory into
a repository: the shared git-hook config and the Claude Code agent-hook bindings.

#### Scenario: Setup projects hooks
- **WHEN** setup projects the inventory into a repository
- **THEN** the shared git-hook configuration is written once and the Claude Code agent-hook
  bindings are written

### Requirement: Skill bodies are CLI-agnostic
Skill bodies SHALL be CLI-agnostic, or any residual CLI-specific operational reference (e.g. a
`/openspec-*` command such as `/openspec-apply-change`, or a `.claude/` path) SHALL be neutralised to
CLI-agnostic phrasing or recorded as a known cosmetic gap.

#### Scenario: A behavioural skill references a CLI-specific command form
- **WHEN** a skill body names a command or path in a CLI-specific form
- **THEN** it is either rephrased CLI-agnostically or recorded as a cosmetic gap

### Requirement: Single-home authoring rule
The repository SHALL document, in exactly one canonical location (the root `AGENTS.md`), the rule
that skillery targets Claude Code, together with the neutral authoring habits it keeps: `AGENTS.md`
canonical with `CLAUDE.md` a pointer, strict-YAML frontmatter, CLI-agnostic skill bodies, and one
`VERSION` with one manifest (`bundles.yaml`, with `make bundles` after a membership change). Other
documents SHALL link this rule rather than restate it.

#### Scenario: Authoring rule has one home
- **WHEN** a contributor looks up the target and the authoring habits for a change
- **THEN** the canonical rule is in `AGENTS.md`, and other docs (`CREATING_SKILLS.md`,
  `CONTRIBUTING.md`, `docs/modules/ROOT/pages/environment/setup.adoc`, `README.md`) link to it without restating it

### Requirement: Installation documentation forms one hierarchy
Installation documentation SHALL form a
single hierarchy: `README.md` (front door) → `docs/modules/ROOT/pages/environment/setup.adoc` (canon) →
`docs/modules/ROOT/pages/environment/setup.adoc` (runbook).

#### Scenario: Install entry is the canon
- **WHEN** a reader sets out to install the catalogue
- **THEN** the documented install path starts at `docs/modules/ROOT/pages/environment/setup.adoc` (front door
  `README.md`) and leads to `docs/modules/ROOT/pages/environment/setup.adoc`

### Requirement: One neutral bundle manifest
The repository SHALL define every bundle once, in the root `bundles.yaml`, as an ordered list of bundles
each carrying `name`, `description`, `skills`, `agents` and `audience`, optionally `requires` and `mods`,
and no other key, plus top-level `name`, `owner` and `description`; no other file SHALL define bundle
membership. Every bundle list SHALL be rendered from or read from `bundles.yaml`, and an unknown or
missing key SHALL fail validation.

#### Scenario: A bundle is declared once
- **WHEN** a contributor adds, moves or removes a skill or agent from a bundle
- **THEN** the only hand-edited file is `bundles.yaml`, and `make bundles` renders every derived
  bundle file

#### Scenario: A malformed manifest is rejected
- **WHEN** `bundles.yaml` carries an unknown key, lacks a bundle `description`, or repeats a bundle
  name
- **THEN** `make validate` fails and names the key or bundle

#### Scenario: The values of a bundle's keys
- **WHEN** a contributor fills in a bundle's keys
- **THEN** `skills` holds names of `skills/` directories, `agents` holds stems of `agents/*.md` files,
  and `audience` is `technical`, `business` or `all`

### Requirement: Skills and agents are installed from their single source
Skills SHALL be installed from `skills/` and agents from `agents/`; the repository SHALL NOT contain
a hand-maintained copy of any skill or agent file.

#### Scenario: No hand-maintained copy exists
- **WHEN** the `develop` branch is inspected
- **THEN** every skill or agent entry under `bundles/` is a relative symlink to its `skills/` or
  `agents/` source

#### Scenario: A content edit needs regeneration
- **WHEN** a contributor edits the body of an existing `skills/<name>/SKILL.md`
- **THEN** no regeneration is needed for the body (the bundle link follows the source), and
  `make validate` still passes; a change to `bundles.yaml` does need `make bundles` (next scenario)

### Requirement: Bundles reach their sources through generated links
Claude Code bundles SHALL reach their skills and
agents through generated relative symlinks under `bundles/<bundle>/` into `skills/` and `agents/`,
and each bundle SHALL carry a generated `bundles/<bundle>/.claude-plugin/plugin.json` (name,
version, description, author) — claude.ai's marketplace sync, used by Claude Desktop, needs it
(fix-desktop-marketplace-install DEC-6, variant C).

#### Scenario: The repository holds no symlinks
- **WHEN** any branch is inspected
- **THEN** no tracked path outside `bundles/` is a symlink; under `bundles/`, only the generated
  links into `skills/` and `agents/` are

#### Scenario: Every bundle carries its plugin manifest
- **WHEN** `make bundles` has run
- **THEN** each bundle in `bundles.yaml` has `bundles/<bundle>/.claude-plugin/plugin.json` whose
  `name` and `description` match the bundle and whose `version` equals `VERSION`

### Requirement: Bundle links and manifests are generated and checked
`make bundles` writes them, the repository commits them on every branch, and nobody edits them by hand; `make validate` SHALL fail when a link
is missing, is a copy, or points elsewhere, or when a `plugin.json` differs from its rendering.

#### Scenario: A bundle change needs regeneration
- **WHEN** a contributor changes a bundle's description or membership in `bundles.yaml` without
  running `make bundles`
- **THEN** `make validate` fails naming the stale `plugin.json` or link, and passes after
  `make bundles`

### Requirement: Installing a bundle loads exactly that bundle
Installing one bundle SHALL yield exactly the skills and agents `bundles.yaml` lists for it, and no
skill or agent of another bundle.

#### Scenario: Claude install is scoped
- **WHEN** a user on a fresh Claude Code configuration installs one bundle from the marketplace
- **THEN** `claude plugin details <bundle>` lists exactly the skills and agents `bundles.yaml` lists
  for that bundle

#### Scenario: Agents arrive only with their bundle
- **WHEN** a user installs every bundle on Claude Code
- **THEN** each agent is registered once, under the one bundle `bundles.yaml` assigns it to

### Requirement: Skill and agent frontmatter is strict YAML
Every `skills/*/SKILL.md` and `agents/*.md` frontmatter block SHALL parse as a YAML mapping under a
strict parser, because any strict loader, e.g. `npx skills`, reads `skills/` directly and skips a
skill whose frontmatter does not parse.

#### Scenario: An unquoted colon is rejected
- **WHEN** a skill's `description` contains an unquoted `: `
- **THEN** `make validate` fails and names the file

#### Scenario: Every skill is loadable by a strict loader
- **WHEN** a strict YAML loader (e.g. `npx skills add <repo> --list`) reads `skills/`
- **THEN** no skill is skipped for a frontmatter parse error

### Requirement: Only released items are installable
A skill or agent SHALL be released only when `bundles.yaml` lists it in a bundle; one listed in no
bundle is work in progress, MAY exist on `develop`, and SHALL NOT be published or installable by any
route. The release branch `releases` SHALL omit work-in-progress skills and agents, every
documented install route SHALL read `releases`, except claude.ai's, which reads the default branch, and
validation SHALL fail when a released skill delegates to, or a released agent loads, a work-in-progress
skill.

#### Scenario: A draft skill on develop
- **WHEN** `skills/<draft>/` exists on `develop` and no bundle lists it
- **THEN** `make validate` passes, the catalogue map lists it under "Unreleased (WIP)", and the next
  release's `releases` tree does not contain it

#### Scenario: A released agent loads a draft
- **WHEN** a bundled agent's `skills:` names a skill that no bundle lists
- **THEN** `make validate` fails, naming the agent and the skill

### Requirement: The default branch takes releases and hotfixes only
The default branch on GitHub SHALL be `main`. A pull request into `main` SHALL come from a `release/` or
`hotfix/` branch of this repository.

#### Scenario: A feature branch aims at main
- **WHEN** a pull request into `main` comes from another branch, or from a fork
- **THEN** a check on the pull request fails with one line that says to use `develop`

### Requirement: Mods ship in their bundle
Mods SHALL ship to Claude Code (CLI and desktop app) inside the bundle that declares them.
`make bundles` SHALL render each such bundle with a byte-checked copy of the mod, the data links
the mod reads, and a `plugin.json` naming the mod's hooks file, types file and settings.

#### Scenario: The Claude bundle
- **WHEN** `make bundles` renders `bundles/meaningfy-navigator/`
- **THEN** it holds a byte-checked copy of `mods/navigator` (DD-31), the data links the mod reads,
  and a `plugin.json` naming the mod's hooks file, types file and settings

### Requirement: Generation traces to a single source
Every rendered artefact — the Claude `marketplace.json` and the `bundles/` copy tree — SHALL derive
solely from `skills/`, `agents/`, `bundles.yaml`, and `VERSION`, and no renderer SHALL read or
depend on hand-authored content in a rendered artefact.

#### Scenario: Every emitted artifact has a source
- **WHEN** a renderer emits an artefact
- **THEN** it corresponds to exactly one first-party source or to `bundles.yaml`, and no emitted
  artefact lacks a source

#### Scenario: Hand-edits are overwritten
- **WHEN** a maintainer hand-edits `marketplace.json`, or adds a file under `bundles/`
- **THEN** the next `make bundles` run overwrites or removes it, and until then `make validate`
  fails

### Requirement: Agent vocabulary is checked
The bundle generator SHALL hold the agent model aliases (`fable`, `opus`, `sonnet`, `haiku`) and the agent
`type:` values (`delegated`, `lead`, `scheduled`) as its own constants. An agent whose `model:` is
not one of the aliases SHALL fail `make bundles` and `make validate`, and an agent whose `type:` is
missing or not one of the values SHALL fail `make validate`.

#### Scenario: Unknown alias fails loudly
- **WHEN** an agent declares a model alias absent from the generator's aliases
- **THEN** `make bundles` and `make validate` fail and name the agent and the alias, so the agent
  never reaches a bundle

#### Scenario: Unknown type fails validation
- **WHEN** an agent declares no `type:` or a value other than `delegated`, `lead` or `scheduled`
- **THEN** `make validate` fails and names the agent and the value

### Requirement: Bundle grouping preserved
The Claude distribution SHALL reproduce every bundle in `bundles.yaml` with exactly its listed skills
and agents.

#### Scenario: Bundle membership matches
- **WHEN** a skill or agent is listed under a bundle in `bundles.yaml`
- **THEN** it is in that bundle's `bundles/<bundle>/` tree, and in no other bundle's

### Requirement: Deterministic output and drift gate
Rendering from unchanged sources SHALL produce byte-identical output, and `make validate` SHALL fail
when `marketplace.json` differs from a fresh render, or, where a `bundles/` tree exists, when it
differs from a fresh render. CI SHALL generate `bundles/` and fail when the generation changes a
committed file or leaves a wrong link.

#### Scenario: Re-run is a no-op
- **WHEN** `make bundles` runs twice with no source changes between runs
- **THEN** the second run produces no diff

#### Scenario: Drifted rendering fails validation
- **WHEN** `bundles.yaml` or an agent's frontmatter changes but `make bundles` is not run, or a
  `bundles/` entry is missing, orphaned, a symlink, or differs from its source
- **THEN** `make validate` fails and names each drifted artefact

#### Scenario: A fresh checkout has no bundles tree
- **WHEN** `make validate` runs where no `bundles/` tree exists
- **THEN** the link check is skipped and the committed renderings are still checked

### Requirement: Generator and gates are make targets
The bundle renderer SHALL run through `make bundles`, and the render-match and version-sync checks
SHALL run as part of `make validate`.

#### Scenario: Regeneration via make
- **WHEN** a maintainer runs `make bundles`
- **THEN** `marketplace.json` and the `bundles/` tree are updated to match `bundles.yaml`, `agents/`
  and `VERSION`

### Requirement: Committed renderings
Rendered artefacts SHALL NOT be committed unless the tool that consumes them reads them from the
repository itself.

#### Scenario: A rendering no tool reads from the repository
- **WHEN** the tool that consumes a rendered artefact does not read it from the repository
- **THEN** the artefact is not committed

### Requirement: Three renderings are committed
Exactly three renderings SHALL be committed: `.claude-plugin/marketplace.json`
(read by Claude Code's marketplace clone), the `bundles/` copy tree (read by claude.ai's marketplace
sync from the default branch) and the `openspec/schemas/meaningfy` schema copy. They SHALL be
generated by `make bundles`, committed on every branch and never edited by hand, and the
`bundles/` tree SHALL be published on the `releases` branch.

#### Scenario: Claude renderings are committed
- **WHEN** `develop` or `main` is inspected
- **THEN** `.claude-plugin/marketplace.json` is tracked and equals a fresh render of `bundles.yaml`,
  `agents/` and `VERSION`, `bundles/` is tracked and equals a fresh `make bundles`, and the
  `releases` branch holds the `bundles/` tree as real files

#### Scenario: The schema copy is committed
- **WHEN** `make bundles` has run
- **THEN** `openspec/schemas/meaningfy` is tracked and equals its rendering, and `make validate`
  fails when it differs

### Requirement: opencode is retired
skillery SHALL NOT ship, generate, test or document an opencode distribution.

#### Scenario: No opencode distribution is shipped
- **WHEN** skillery is shipped, generated, tested or documented
- **THEN** no opencode distribution is part of it

### Requirement: A lint fails on opencode mentions
A lint in `make validate` SHALL fail on every case-insensitive match of `opencode`, `dual-cli`, `dual cli`
or `both CLIs`, in a tracked file's path or text, outside a closed allow-list of path prefixes
(`openspec/`, `CHANGELOG.md`, `docs/modules/ROOT/pages/environment/opencode-retired.adoc`, `docs/rules/`, the lint's
own file and its tests), SHALL skip a tracked path that no longer exists on disk, and SHALL report
each hit as `<path>:<line>`.

#### Scenario: A stray mention fails the lint
- **WHEN** a tracked file outside the allow-list mentions opencode
- **THEN** `make validate` fails and names the file and the line

#### Scenario: An allow-listed mention passes
- **WHEN** only files under the allow-list mention opencode
- **THEN** the lint passes

### Requirement: The opencode lint ignores links to the retirement note
Before matching, the lint SHALL remove the substring
`opencode-retired.adoc` from each path and each line, so a line that only links the retirement note
passes and a line that also names opencode elsewhere fails.

#### Scenario: A link to the retirement note passes
- **WHEN** a line outside the allow-list only links `opencode-retired.adoc`
- **THEN** the lint passes; a line that also says opencode elsewhere still fails

### Requirement: The retirement note says what was removed
`docs/modules/ROOT/pages/environment/opencode-retired.adoc` SHALL
say what was removed and why, and SHALL name the last release that held the opencode distribution
as the point a revival starts from.

#### Scenario: The revival release is named
- **WHEN** a reader opens `docs/modules/ROOT/pages/environment/opencode-retired.adoc`
- **THEN** it names the release to revive from, and the removed parts

### Requirement: The recommended install needs no superpowers
The install path and the scaffolded project files SHALL NOT tell a person to install `superpowers`. The
register SHALL keep it as optional for contributors, with its version, and the setup guide SHALL say that
a person who has it installed may switch it off, since the catalogue ships skills of the same names
(DEC-10, D-5).

#### Scenario: A new installer
- **WHEN** a person follows `docs/modules/ROOT/pages/environment/setup.adoc` to its last step
- **THEN** no step installs `superpowers`, and the three disciplines are listed under `meaningfy-core`

### Requirement: The setup guide explains the skill listing
`docs/modules/ROOT/pages/environment/setup.adoc` SHALL say that the skill listing has a budget of 1 % of the model's context,
how a person sees which descriptions are missing, and which setting raises it (DEC-7, D-1).

#### Scenario: Skills do not fire on a smaller model
- **WHEN** a person works on a model with a 200,000-token context and looks in the guide for why a skill does not fire
- **THEN** the guide names `skillListingBudgetFraction` and the command that lists the hidden descriptions
