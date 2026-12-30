# catalogue-governance Specification

## Purpose

Govern how the catalogue is organised: skills grouped into role bundles with single ownership, a
flat skill layout, and external method skills (superpowers) landing in the spine rather than a
parallel spec tree. The durable rules the validator and contributors hold the catalogue to.

## Requirements

### Requirement: Skills are organised into role bundles with single ownership

The catalogue SHALL group skills, agents and mods into **bundles** declared in `bundles.yaml`: the
role bundles (today `meaningfy-core`, `meaningfy-architecture`, `meaningfy-building`, `meaningfy-devops`) and the Claude Code-only bundle
`meaningfy-navigator`.

#### Scenario: A new bundle needs no validator change

- **WHEN** a change adds a bundle entry (e.g. `meaningfy-devops`) to `bundles.yaml`
- **THEN** the validator accepts the bundle name and checks its skills and agents like any other bundle's, with no edit to validator code

### Requirement: Each skill, agent and mod has one bundle and the layout is flat

Every skill SHALL belong to **exactly one** bundle, every agent SHALL belong to **exactly one**
bundle, and every mod SHALL belong to **exactly one** bundle, several plain mods and at most one
modules mod per bundle (DEC-3). The disk layout SHALL be flat
(`skills/<skill>/`, `agents/<agent>.md`, `mods/<mod>/`); bundle grouping lives only in
`bundles.yaml`, and the set of valid bundle names is whatever `bundles.yaml` declares — the
validator SHALL NOT pin a second list of names.

#### Scenario: A skill registered in two bundles is rejected

- **WHEN** the validator runs over `bundles.yaml`
- **THEN** any skill listed under more than one bundle is reported as a placement error

#### Scenario: An agent outside exactly one bundle is rejected

- **WHEN** the validator runs over `bundles.yaml` and `agents/`
- **THEN** an agent listed in no bundle, in two bundles, or listed without an `agents/<agent>.md` file is reported as a placement error

#### Scenario: A mod outside exactly one bundle is rejected

- **WHEN** the validator runs over `bundles.yaml` and `mods/`
- **THEN** a mod listed in two bundles or a mod listed without a `mods/<mod>/` folder holding the files its kind requires (a plain mod: `hooks.json`; a modules mod: `hooks.json`, `types.d.ts`, `config.json` and `register.tsx`) is reported as a placement error

#### Scenario: A flat skill directory is discovered

- **WHEN** the validator enumerates `skills/`
- **THEN** each `skills/<skill>/SKILL.md` is discovered and keyed by its directory name

#### Scenario: A bundle lists several mods
- **WHEN** a bundle lists two plain mods
- **THEN** `make bundles` renders both hooks files in its `plugin.json`
- **AND** a bundle listing two modules mods fails `make bundles`

### Requirement: External method skills land in the spine

External method skills SHALL NOT create a parallel spec/plan tree; examples are `superpowers`
brainstorming / writing-plans / executing-plans, where someone has them installed. In a spine-wired repo
their artifacts SHALL land in `openspec/changes/<id>/`. The catalogue SHALL NOT need them: elicitation is
`epic-planning`'s.

#### Scenario: A brainstorming design is shaped as the EPIC

- **WHEN** a contributor uses `superpowers:brainstorming` in a spine repo
- **THEN** the resulting design is authored as the change's `proposal.md`, not as a separate
  `docs/superpowers/specs/` file

#### Scenario: Nothing external is installed

- **WHEN** a person starts `epic-planning` without `superpowers`
- **THEN** the elicitation runs, and the person is not asked to install it

#### Scenario: A plan is written and executed

- **WHEN** a contributor uses `writing-plans` or `executing-plans` in a spine-wired repo
- **THEN** `writing-plans` is superseded by the PLAN (`design.md` + `tasks.md`), and execution is
  tracked via `/openspec-apply-change`

### Requirement: The repo work loop and the done-checklist are normative
The root `AGENTS.md` SHALL mandate the change path (one PR per change by default; a note of at most two pages in that PR when it breaks something for installed users or adds a skill or agent; an EPIC under `openspec/changes/` only when it does not fit one PR), what must hold before a merge, the branch flow (feature branch off `develop`, PR into `develop`) and the Definition of Done, and SHALL route to their substance rather than restate it.

#### Scenario: A small change needs no change folder
- **WHEN** a pull request changes a skill, breaks nothing for installed users and adds no skill or agent
- **THEN** no check asks for a folder under `openspec/changes/`

#### Scenario: A note travels with its change
- **WHEN** a pull request retires a skill
- **THEN** its only planning file is `openspec/changes/archive/<date>-<id>/proposal.md`, in the same pull request, and the checks accept it

#### Scenario: One checklist
- **WHEN** a contributor looks for what "done" means for a skill or agent change
- **THEN** `AGENTS.md` and `CONTRIBUTING.md` both route to `docs/modules/ROOT/pages/development/index.adoc` §9, and no other file carries a done or submission checklist for changes to this repository's skills and agents (`docs/modules/ROOT/pages/practice/ai-coding/` defines the product-project Definition of Done and is out of scope)

### Requirement: The Definition of Done is one checklist
The Definition of Done SHALL exist as exactly one checklist, in `docs/modules/ROOT/pages/development/index.adoc` §9; `CONTRIBUTING.md` SHALL link to it and SHALL NOT carry a second checklist.

#### Scenario: The checklist matches the tooling
- **WHEN** the Definition of Done names a command
- **THEN** that command is a `make` target that exists

### Requirement: External skills are referenced, vendored only with provenance
External skills SHALL be declared as dependencies and linked, not copied into `skills/`; this rule SHALL be stated in `docs/modules/ROOT/pages/development/governance.adoc` and checked by the Definition of Done. A skill adopted into `skills/` from an external source SHALL carry a provenance note (source, commit, licence, date) and SHALL be reviewed in full before any upstream change is pulled.

#### Scenario: A vendored skill carries provenance
- **WHEN** a reviewer finds a skill under `skills/` whose content originates outside Meaningfy
- **THEN** it carries a provenance note naming source, commit, licence and date, or the review rejects it

### Requirement: Agents conform to the agent authoring standard
Every `agents/<name>.md` SHALL conform to the agent standard in `docs/modules/ROOT/pages/development/agent-template.adoc` — its closed
frontmatter contract (including a declared `type` of `delegated`, `lead` or `scheduled`), its body cap,
its `## Dispatch contract` section with the labels **Input**, **Output**, **Side effects** and
**Refuses**, its `## Report` section stating how the agent reports back, and CLI-agnostic body text — and the validator SHALL reject any agent that does not.

#### Scenario: An agent without a declared type is rejected
- **WHEN** the validator reads an agent whose frontmatter has no `type` field
- **THEN** it reports `missing required frontmatter field 'type'` for that agent

#### Scenario: A bundle field in agent frontmatter is rejected
- **WHEN** an agent's frontmatter carries `bundle: meaningfy-building`
- **THEN** the validator reports that `bundle` is not in the agent contract

#### Scenario: An unknown type or a pinned model name is rejected
- **WHEN** an agent declares `type: worker` or `model: claude-opus-4-8`
- **THEN** the validator reports the type as not a known agent type, or the model as not a family alias

#### Scenario: A description that does not say when to use the agent is rejected
- **WHEN** an agent's description lacks "Use when" or contains an `<example>` block
- **THEN** the validator reports the description defect for that agent

#### Scenario: A lead or scheduled agent that invites delegation is rejected
- **WHEN** an agent of type `lead` or `scheduled` has a description without "Not for delegation"
- **THEN** the validator reports the missing phrase for that agent

#### Scenario: A body over the cap is rejected
- **WHEN** an agent body is one line longer than the validator's agent body cap
- **THEN** the validator reports the body as over the cap, and a body exactly at the cap passes

#### Scenario: A missing dispatch-contract part is rejected
- **WHEN** an agent has no `## Dispatch contract` section, or the section lacks `**Refuses:**`
- **THEN** the validator names the missing section or label

#### Scenario: An agent without a report section is rejected
- **WHEN** an agent body has no `## Report` section
- **THEN** the validator reports the missing section for that agent

#### Scenario: A CLI-specific path in an agent body is rejected
- **WHEN** an agent body contains `.claude/memory/`
- **THEN** the validator reports the CLI-specific reference for that agent

### Requirement: An agent ships with its primary skill and its scenarios
The bundle that lists an agent (per "Skills are organised into role bundles with single ownership") SHALL
also list the agent's primary skill, the first non-namespaced, non-external entry of its `skills:`
list. Each agent SHALL have `tests/features/agents/<name>.feature` containing a Scenario Outline with
Examples and a Background that names every entry of the agent's `skills:` list.

#### Scenario: An agent in a bundle without its primary skill is rejected
- **WHEN** `code-reviewer` (primary skill `meaningfy-code-review`) is listed in a bundle that does not
  list `meaningfy-code-review`
- **THEN** the validator reports the bundle and the primary skill it lacks

#### Scenario: An agent without its Gherkin scenarios is rejected
- **WHEN** an agent has no feature file, or its feature file has no Scenario Outline with Examples, or
  its Background omits one of the agent's skills
- **THEN** the validator names the agent and the missing element

### Requirement: Agents carry a persona name and lead agents can delegate
Each agent SHALL carry a persona name: its role line reads `You are **<Persona> the <role>**.` and its
description starts with the same `<Persona> the <role>`, where `<Persona>` is one capitalised ASCII word;
its file and `name` stay the role (named-workers-and-legal DEC-4, D-1). Every `lead` agent's `tools` list
SHALL contain `Agent` (DEC-7, D-2).

#### Scenario: An agent without a persona name is rejected
- **WHEN** an agent's role line reads `You are the **Lawyer**.`, or its persona is `Ionuț`, or its
  description does not start with the persona phrase of its role line
- **THEN** the validator names the agent and the persona defect

#### Scenario: A lead that cannot delegate is rejected
- **WHEN** an agent of type `lead` has a `tools` list without `Agent`
- **THEN** the validator reports that a lead agent's tools must include `Agent`

#### Scenario: The catalogue's own agents conform
- **WHEN** the validator runs over the repository
- **THEN** every agent in `agents/` produces no agent-standard errors

### Requirement: Colliding triggers are proven by near-miss probes

For every pair of skills whose triggers are known to collide, `tests/trigger_probes.yaml` SHALL hold a
near-miss probe: a phrase that sounds like one skill, whose `expect` names the skill that should fire,
and whose `near_miss_of` names the skill that should not. Every `near_miss_of` SHALL name a real skill.

#### Scenario: A near-miss probe names its neighbour

- **WHEN** the probe "explain how the bundle generator works" is read
- **THEN** it expects `technical-writing` and names `explanatory-writing` in `near_miss_of`

### Requirement: Repo documentation states each fact once

Repo documentation outside `skills/` SHALL state each fact in one place and link to it elsewhere.
A documentation edit SHALL NOT increase the total length of the documents it touches unless it adds a
fact that had no home.

#### Scenario: A fact restated in two documents

- **WHEN** the same setup step is written out in two documents
- **THEN** one keeps it and the other links to it

### Requirement: Skill frontmatter follows the Agent Skills specification

Every `skills/<name>/SKILL.md` frontmatter SHALL use only the top-level keys of the agentskills.io
specification (`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`) or a
key on the recorded Claude-only list (`argument-hint`, `disable-model-invocation`), and every
`metadata` value SHALL be a string. A description longer than 1,024 characters SHALL fail
validation, for a `procedure` skill too; listed skills are held to the lower caps of
`skill-listing-budget`.

#### Scenario: A skill declares a version at the top level

- **WHEN** a skill's frontmatter has `version: 1.2.0` as a top-level key
- **THEN** validation fails and names the key, and `metadata.version` is accepted instead

#### Scenario: A description is too long

- **WHEN** a skill description has 1,025 characters
- **THEN** validation fails for that skill

### Requirement: Long skill bodies are reported
`SKILL.md` bodies over 500 lines or about 5,000 tokens SHALL be reported as advisory notes.

#### Scenario: A long body is reported

- **WHEN** a `SKILL.md` body has 520 lines
- **THEN** validation passes and the advisory notes list the skill

### Requirement: Authoring guidance has one home

Step-by-step authoring guidance for this repository SHALL live in `docs/modules/ROOT/pages/development/creating-skills.adoc` as
Meaningfy deltas plus citations of the adopted methods. `CONTRIBUTING.md` SHALL be a short entry page
that links to that guide and to the Definition of Done. `docs/modules/ROOT/pages/development/agent-skills-spec.adoc` SHALL cite the
agentskills.io specification and carry only skillery's field notes.

#### Scenario: A contributor opens CONTRIBUTING.md

- **WHEN** a contributor reads `CONTRIBUTING.md`
- **THEN** it links to `docs/modules/ROOT/pages/development/creating-skills.adoc` and to `docs/modules/ROOT/pages/development/index.adoc` §9, and holds no
  authoring steps of its own

#### Scenario: Boundary and related skills are described correctly

- **WHEN** `AGENTS.md` or the Definition of Done describes a skill's boundary and related skills
- **THEN** it names the body section `## Boundary & Related Skills`, not frontmatter keys

### Requirement: Bundles declare the bundles they require

A bundle in `bundles.yaml` SHALL list, under `requires:`, every other bundle that one of its skills
depends on; `meaningfy-core` is implicit and SHALL NOT be listed. `meaningfy-core` SHALL require no
bundle, and the requirement graph SHALL be acyclic. Every "depends on" edge between skills (a skill
named on another skill's `**Delegates:**` line) that crosses bundles SHALL point into `meaningfy-core`
or into a required bundle.

#### Scenario: An undeclared cross-bundle dependency

- **WHEN** a skill in `meaningfy-architecture` names a `meaningfy-building` skill on its `**Delegates:**`
  line and `meaningfy-architecture` does not require `meaningfy-building`
- **THEN** validation fails, naming the edge and the missing requirement

#### Scenario: A cycle between bundles

- **WHEN** `meaningfy-building` requires `meaningfy-architecture` and `meaningfy-architecture`
  requires `meaningfy-building`
- **THEN** validation fails and names the cycle

#### Scenario: Core depends outward

- **WHEN** a `meaningfy-core` skill names a skill of another bundle on its `**Delegates:**` line
- **THEN** validation fails, because `meaningfy-core` requires nothing

#### Scenario: Devops is installed alone

- **WHEN** a reader looks up `executive-communication` and `meaningfy-devops` in `bundles.yaml`
- **THEN** `executive-communication` is in `meaningfy-core`, and `meaningfy-devops` requires no bundle

### Requirement: A hand-off that breaks a bundle rule is reworded or moved
A hand-off that would break one of these rules SHALL be reworded as
"related" or the skill moved; a requirement SHALL NOT be added to hide a cycle.

#### Scenario: A hand-off would break a bundle rule
- **WHEN** a hand-off would break one of the bundle requirement rules
- **THEN** it is reworded as "related" or the skill is moved, and no requirement is added to hide a cycle

### Requirement: The development method has one home
The skillery development method SHALL have one home, `docs/modules/ROOT/pages/development/`, covering how to build skills
and agents, governance, the catalogue model and how to work in this repository; its entry point is
`docs/modules/ROOT/pages/development/index.adoc`. `AGENTS.md`, the README's Develop door and `CONTRIBUTING.md` SHALL point
to that entry point and restate nothing. The method SHALL NOT be a skill, SHALL be in no bundle and
SHALL never be installed.

#### Scenario: A contributor looks for how to write a skill
- **WHEN** a contributor follows the Develop door of the README or the pointer in `AGENTS.md`
- **THEN** they reach `docs/modules/ROOT/pages/development/index.adoc`, which lists the authoring guide, the templates,
  governance and the catalogue model in the same folder

### Requirement: An installed skill links nothing outside its own folder
No link in a skill's files SHALL resolve outside that skill's folder: an installed skill has only its
own folder. A skill SHALL state a fact itself or name the skill that owns it. Validation SHALL fail
otherwise.

#### Scenario: A skill links into the repository's docs
- **WHEN** a skill's file links to `../../docs/modules/ROOT/pages/<page>.adoc`
- **THEN** `make validate` fails, naming the file and the link

### Requirement: Only the agreed top-level folders exist
The repository's top level SHALL hold only the folders `skills/`, `agents/`, `mods/`, `quality/`,
`architecture/`, `openspec/`, `docs/`, `tools/`, `tests/`, `.github/` and `.claude-plugin/`, besides
root files, hidden tool folders and the generated, committed `bundles/`. Validation SHALL fail
otherwise (harden-checks-and-tests DEC-4).

#### Scenario: A new top-level folder appears
- **WHEN** a change adds a top-level folder outside that list
- **THEN** `make validate` fails, naming the folder and the allowed list

#### Scenario: The mods folder
- **WHEN** the repository holds `mods/navigator/`
- **THEN** the top-level folder check passes

#### Scenario: The quality folder
- **WHEN** the repository holds `quality/semgrep/`
- **THEN** the top-level folder check passes

### Requirement: A scheduled agent runs from its primary skill where agents cannot load
A scheduled task SHALL invoke the agent's primary skill with a run type where a runtime loads
skills but not agent files (Claude Desktop scheduled tasks, gap G-4); the agent file SHALL remain the
CLI entry point, and both paths SHALL produce the same run note.

#### Scenario: A Desktop scheduled task runs the daily check-up
- **WHEN** the Desktop task prompt says "run infrastructure-operations, run type check-up"
- **THEN** the run follows the same contract as `ops-watch` started from the CLI with "check-up"

### Requirement: A mod observes, displays and calls commands
The catalogue SHALL have a fifth artifact type, **Mod**, home `mods/<name>/`: a Claude Code hooks
module that observes session events, displays state and runs commands a person could type. A mod
SHALL carry no method: no rule text, threshold or phase list that a skill owns; it SHALL read such
facts from skill assets (DEC-2, DEC-6). `docs/modules/ROOT/pages/development/governance.adoc` and the `AGENTS.md` type
table SHALL list the type and its rule.

#### Scenario: A threshold written into a mod
- **WHEN** a review finds a context-use percentage written as a literal in `mods/navigator/`
- **THEN** it is a finding, and the number moves to the `guardrails` data file the mod reads

### Requirement: The bindings mandate the founding principle
`AGENTS.md` and `project-setup`'s agentic `AGENTS.md` template SHALL mandate that every activity
states how it succeeds and how it fails before the work, and SHALL route to `test-strategy` for the
method, without restating it (test-strategy DEC-2).

#### Scenario: A new project's binding
- **WHEN** `project-setup` scaffolds a project
- **THEN** its `AGENTS.md` carries the mandate and a route to `test-strategy`, and no copy of the questions or the stances

### Requirement: The instruction template carries the habits and a size budget
The agentic `AGENTS.md` template of `project-setup` SHALL carry a habits block of four lines under
Working conventions (never poll; edit files with the edit tool and not a shell or script, a pipe
filtering command output allowed and generated files written only by their generator (D-31); read a
range when it is known; read several known files in one call) and one line pointing to the tool
table in `guardrails`. It SHALL NOT carry its own tool rules or the word "mandatory" for code
tools.

#### Scenario: A project is scaffolded
- **WHEN** a project is scaffolded from the template
- **THEN** its `AGENTS.md` holds the four habit lines, the table pointer and the budget comment

### Requirement: The instruction template states a size budget
The template SHALL state a size budget for `AGENTS.md` once, in a comment on its first line
(`<!-- size budget: 12000 characters -->`), and a lint check SHALL fail when this repository's
`AGENTS.md` or the template, measured without that comment, is larger. `CLAUDE.md` SHALL keep
only what is Claude-only and point to the table (DEC-8, DEC-12, D-13, D-14).

#### Scenario: A binding over budget
- **WHEN** `AGENTS.md` is larger than the budget
- **THEN** the lint check fails and the fix is to cut prose, not to raise the figure in the same change

#### Scenario: The template and the table
- **WHEN** a contributor looks for the tools to use for an activity in the template
- **THEN** it holds a pointer to the table in `guardrails` and no tool list of its own

### Requirement: Code checks run once per task
The instruction template and this repository's `AGENTS.md` SHALL say, the latter in its GitNexus
block between its markers, that the code index and the impact check run once at the start of a
piece of work (a stage, or a task worked alone), the impact on each task's symbols before its
brief, and the change check once before that piece's last commit, both by the lead.

#### Scenario: A task is briefed
- **WHEN** the lead briefs a builder for a task
- **THEN** the impact check has run once on the task's symbols at the stage's start, at most ten lines of its result are in the brief, and the builder runs none

#### Scenario: The lead can run the checks
- **WHEN** the `team-lead` agent is read
- **THEN** its `tools:` list carries `mcp__gitnexus__*` and `ToolSearch`, so the lead can run the checks at the two points, and its description is unchanged

#### Scenario: A stage ends
- **WHEN** the lead prepares the stage's last commit before its pull request
- **THEN** the index, the change check and the impact check have run once since the stage's tasks were built, and no reviewer ran an impact check of its own

### Requirement: The bindings cover a session without a lead and bar the old wording
The instruction template and this repository's `AGENTS.md` SHALL also say, the latter in its GitNexus
block between its markers, that a session without a lead runs the impact check once before its first
edit and the change check once before its commit, and brings a HIGH or CRITICAL result to the
developer. The instruction template and this repository's `AGENTS.md` SHALL NOT say "before every
edit", "before every commit" or "per lens".

#### Scenario: A session without a lead
- **WHEN** a single session makes a direct-PR fix with no lead
- **THEN** it runs the impact check once before its first edit and the change check once before its commit, and brings a HIGH or CRITICAL result to the developer

### Requirement: Builders take the impact result and the re-index keeps the block
The implementer and the reviewer SHALL run neither the impact check nor the change check and
SHALL take the impact result from the brief; a HIGH or CRITICAL impact result SHALL reach the
developer through the lead before the brief. The repository SHALL re-index with
`npx gitnexus analyze --skip-agents-md` so that the edited block stays, and the template's re-index
line SHALL name that full command (DEC-11, D-7).

#### Scenario: A HIGH impact result
- **WHEN** the impact check on a task's symbols returns HIGH or CRITICAL
- **THEN** the lead brings it to the developer before the brief

#### Scenario: A re-index
- **WHEN** the repository is re-indexed with `--skip-agents-md`
- **THEN** the GitNexus block still says the two points of a piece of work

### Requirement: An agent without a local skill has no primary skill
An agent whose `skills:` list holds no local skill (none un-namespaced and not external) SHALL have
no primary skill; the validator SHALL place it by `bundles.yaml` alone and SHALL still reject it in
zero or several bundles or without its file (D-25).

#### Scenario: The implementer preloads only an external skill
- **WHEN** `implementer` lists only `superpowers:test-driven-development` under `skills:`
- **THEN** the bundle check reports no missing primary skill and still checks that the agent is in exactly one bundle

### Requirement: A quality check is an executable rule and carries no rule text
The catalogue SHALL have a sixth artifact type, **Quality check**, home `quality/`: an executable
rule file or a tool configuration that projects fetch and run. A quality check SHALL carry no rule
text of its own: what it enforces and why SHALL stay with the skill that owns the rule, and the
check SHALL name that owner. `docs/modules/ROOT/pages/development/governance.adoc`, the `AGENTS.md` type table and
`CLAUDE.md` SHALL name six types (harden-checks-and-tests DEC-4, design D-36).

#### Scenario: A Semgrep rule that explains its own standard
- **WHEN** a review finds a rule file under `quality/` whose message restates a catalogue entry's text instead of citing its id
- **THEN** it is a finding, and the message is cut to the entry id and a one-line pointer

### Requirement: Three disciplines ship as our own wrappers
`meaningfy-core` SHALL hold `test-driven-development`, `systematic-debugging` and
`verification-before-completion`, each with a body of at most 80 lines in our own words and a provenance
note that names the upstream source, version, licence and date. A rule that a catalogue skill already owns
SHALL be named, not restated (DEC-10, D-5).

#### Scenario: The agents find the discipline without superpowers
- **WHEN** an `implementer` starts a task on a machine without `superpowers`
- **THEN** `test-driven-development` loads from `meaningfy-core`

#### Scenario: What a check covers
- **WHEN** a reader looks in `verification-before-completion` for which check answers which question
- **THEN** it names `test-strategy` and gives no rule of its own

### Requirement: A skill fix names its type

The development method SHALL require that a change to a skill names its `metadata.type` before the
edit and stays inside what that type holds (`requirements.yaml` `holds`): a methodology fix changes
its workflow or phase prose; a practice fix its procedure or examples, a client-domain fact going to
a reference file; a policy fix a rule, its id and enforcement home; a template fix the copied file
(skill-types DEC-10).

#### Scenario: A practice receives a domain fact

- **WHEN** a fix to a `practice` skill would add a fact about one client domain to its `SKILL.md`
- **THEN** the fact goes in a reference file or a profile instead

#### Scenario: A contributor fixes a policy

- **WHEN** a contributor prepares a fix to `writing-antipatterns`
- **THEN** its frontmatter states `type: policy`, so the fix adds or changes a rule with an id and an
  enforcement home

### Requirement: No package's facts stay in skillery
No file under `skills/` SHALL state a commercial package's durations, prices or terms; the name of a
stage alone is allowed.

#### Scenario: A skill restates a duration
- **WHEN** a skill file states "Proof of Value: 4–6 weeks, calendar-boxed" or "1–2 day workshop"
- **THEN** `make validate` fails on the no-package-facts test

### Requirement: Required bundles are rendered into the installed manifest

Every non-core bundle's generated `.claude-plugin/plugin.json` SHALL carry `dependencies`:
`meaningfy-core@<marketplace>` first, then each bundle of its `requires` in file order, in the same
form, with no version range; `meaningfy-core`'s manifest SHALL carry none. A manifest that differs
from its rendering SHALL fail the bundle gate (BU-2, DEC-19).

#### Scenario: A bundle with requirements

- **WHEN** `make bundles` renders `meaningfy-building`, which requires `meaningfy-architecture`
- **THEN** its manifest's `dependencies` is `["meaningfy-core@meaningfy-skillery",
  "meaningfy-architecture@meaningfy-skillery"]`

#### Scenario: Core is rendered explicitly

- **WHEN** `make bundles` renders `meaningfy-building`, which requires `meaningfy-architecture`
- **THEN** its plugin manifest declares `meaningfy-core` and `meaningfy-architecture` as dependencies,
  while `bundles.yaml` still lists only `meaningfy-architecture`

#### Scenario: A hand-edited manifest

- **WHEN** a contributor removes an entry from a generated manifest by hand
- **THEN** validation fails with "is stale — run make bundles"

#### Scenario: claude plugin validate accepts `dependencies` (@manual)

- **WHEN** the maintainer runs `claude plugin validate bundles/<bundle>` for each of the 5 bundles
  after `make bundles`
- **THEN** each run passes with no warning on `dependencies` and the key is kept; a warning or a
  stripped key stops the delivery stage for the owner's decision

#### Scenario: A throw-away install pulls the dependencies (@manual)

- **WHEN** the maintainer installs `meaningfy-building@meaningfy-skillery` from the repository as a
  local marketplace into an empty Claude configuration folder
- **THEN** `claude plugin list` shows `meaningfy-building`, `meaningfy-core` and
  `meaningfy-architecture`; otherwise the delivery stage stops for the owner's decision

#### Scenario: A synced copy keeps the bundle enabled (@manual)

- **WHEN** the owner installs a non-core bundle with its rendered `dependencies` and opens the
  synced copy in the desktop app before the release
- **THEN** the bundle, `meaningfy-core` and each required bundle are enabled there; otherwise the
  release waits for the owner's decision
