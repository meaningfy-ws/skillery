## MODIFIED Requirements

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

### Requirement: Bundles declare the bundles they require

A bundle in `bundles.yaml` SHALL list, under `requires:`, every other bundle that one of its skills
depends on; `meaningfy-core` is implicit and SHALL NOT be listed. `meaningfy-core` SHALL require no
bundle, and the requirement graph SHALL be acyclic.

#### Scenario: An undeclared cross-bundle dependency

- **WHEN** a skill in `meaningfy-consulting` names a `meaningfy-building` skill on its `**Delegates:**`
  line and `meaningfy-consulting` does not require `meaningfy-building`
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

## ADDED Requirements

### Requirement: Bundles declare the bundles they require, dependency edges

Every "depends on" edge between skills (a skill named on another skill's `**Delegates:**` line) that crosses bundles SHALL point
into `meaningfy-core` or into a required bundle. A hand-off that would break
a rule on required bundles SHALL be reworded as "related" or the skill moved; a requirement SHALL NOT be
added to hide a cycle.

#### Scenario: A hand-off that would close a cycle

- **WHEN** a hand-off between two skills would close a cycle between their bundles
- **THEN** it is reworded as "related" or the skill is moved, and no requirement is added to hide the
  cycle
