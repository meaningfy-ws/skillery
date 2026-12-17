## ADDED Requirements

### Requirement: Hard references are declared dependencies

A hard reference SHALL be a skill named on a `**Delegates:**` line, in a default workflow phase's
`loads`, or in an agent's `skills:`; across bundles it SHALL point into `meaningfy-core` or a bundle
its own bundle requires. A name only on a `**Related:**` line SHALL be a soft reference and create
no dependency. An external skill from `dependencies.yaml` SHALL stay outside the bundle graph,
reported as exempt.

#### Scenario: An undeclared hard reference in a workflow

- **WHEN** a workflow phase loads a skill of a bundle its own bundle does not require
- **THEN** the lint fails, naming the workflow file, the phase, the skill and the missing `requires`
  entry

#### Scenario: An agent preloads a skill of a bundle not required

- **WHEN** an agent of `meaningfy-sales` lists a `meaningfy-building` skill under `skills:`
- **THEN** the lint fails, naming the agent file, the skill and the missing `requires` entry

#### Scenario: A soft mention

- **WHEN** a skill names another bundle's skill only on its `**Related:**` line
- **THEN** the lint reports nothing for that mention

#### Scenario: An external skill

- **WHEN** an agent preloads `stream-coding`, registered in `dependencies.yaml`
- **THEN** the lint reports it as exempt and never as a finding

### Requirement: The bundle graph is acyclic with core at its root

The `requires` graph of `bundles.yaml` SHALL be acyclic and SHALL name only existing bundles;
`meaningfy-core` SHALL NOT be listed in any `requires`, SHALL require no bundle and SHALL have no
hard reference into another bundle.

#### Scenario: A cycle

- **WHEN** `meaningfy-building` requires `meaningfy-architecture` and `meaningfy-architecture`
  requires `meaningfy-building`
- **THEN** the lint fails and names the cycle

#### Scenario: Core reaches outward

- **WHEN** a `meaningfy-core` skill names a `meaningfy-building` skill on its `**Delegates:**` line
- **THEN** the lint fails, saying that core depends on nothing

### Requirement: Mentions reach only declared bundles

A mention SHALL be a backticked skill name, or `<bundle>:<skill>`, in a skill's `SKILL.md` or
`references/` that is neither a hard nor a soft reference. A mention SHALL name a skill of its own
bundle, of `meaningfy-core` or of a required bundle; any other mention SHALL be reported as an
advisory note until the catalogue passes, naming the file, the line, the skill and two fixes: move
it to the `**Related:**` line or require the bundle.

#### Scenario: A mention in the body

- **WHEN** `architecture`'s body names `cosmic-python` of `meaningfy-building`, which
  `meaningfy-architecture` does not require
- **THEN** the lint reports an advisory note with the file and line, and the run stays green

### Requirement: References point down the layers

A practice, policy or template skill SHALL NOT name a methodology skill on its `**Delegates:**`
line; a methodology MAY name any skill. Until the catalogue passes, a breach SHALL be an advisory
note naming both skills and their types.

#### Scenario: A practice delegates up

- **WHEN** the practice `cosmic-python` names the methodology `architecture` on its Delegates line
- **THEN** the lint reports an advisory note naming both skills and their types

#### Scenario: Methodology to methodology

- **WHEN** the methodology `epic-planning` delegates to the methodology `epic-delivery`
- **THEN** the lint reports nothing

### Requirement: Coverage holds both ways

A default workflow phase whose `loads` holds no practice, policy, template or external skill SHALL
be reported as an orphan phase. A practice, policy or template skill that no default phase loads and
no agent preloads SHALL be reported as an orphan skill; a skill hidden from the listing
(`disable-model-invocation: true`) SHALL be exempt. Both SHALL be advisory notes until the catalogue
passes.

#### Scenario: An orphan phase

- **WHEN** release's `bump` phase loads only `meaningfy-release`, a methodology
- **THEN** the lint reports an advisory orphan-phase note naming the file and the phase

#### Scenario: A hidden procedure

- **WHEN** `vault-daily`, hidden from the listing, is loaded by no phase and no agent
- **THEN** the lint reports it as exempt, not as an orphan skill

### Requirement: The anatomy view is generated from the dependency graph

`docs/development/anatomy.md` SHALL be generated from the same reference graph the checks read, as
Mermaid: one diagram of bundles and their dependencies, and per bundle its workflows, phases with the
skills each loads, and agents with the skills each preloads. The committed file SHALL equal the
generator's output for the tree, and validation SHALL fail when it does not.

#### Scenario: A requirement edited without regeneration

- **WHEN** a bundle's `requires` changes and `make skill-inventory` is not run
- **THEN** `make test` fails, naming `docs/development/anatomy.md` and the command that regenerates it
