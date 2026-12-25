## MODIFIED Requirements

### Requirement: Skill bodies are CLI-agnostic
Skill bodies SHALL be CLI-agnostic, or any residual CLI-specific operational reference (e.g. a
`/openspec-*` command such as `/openspec-apply-change`, or a `.claude/` path) SHALL be neutralised to
CLI-agnostic phrasing or recorded as a known cosmetic gap.

#### Scenario: A behavioural skill references a CLI-specific command form
- **WHEN** a skill body names a command or path in a CLI-specific form
- **THEN** it is either rephrased CLI-agnostically or recorded as a cosmetic gap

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
