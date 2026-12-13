## MODIFIED Requirements

### Requirement: Skill frontmatter follows the Agent Skills specification

Every `skills/<name>/SKILL.md` frontmatter SHALL use only the top-level keys of the agentskills.io
specification (`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`) or a
key on the recorded Claude-only list (`argument-hint`, `disable-model-invocation`), and every
`metadata` value SHALL be a string. A description longer than 1,024 characters SHALL fail
validation, for a `procedure` skill too; listed skills are held to the lower caps of
`skill-listing-budget`. `SKILL.md` bodies over 500 lines or about
5,000 tokens SHALL be reported as advisory notes.

#### Scenario: A skill declares a version at the top level

- **WHEN** a skill's frontmatter has `version: 1.2.0` as a top-level key
- **THEN** validation fails and names the key, and `metadata.version` is accepted instead

#### Scenario: A description is too long

- **WHEN** a skill description has 1,025 characters
- **THEN** validation fails for that skill

#### Scenario: A long body is reported

- **WHEN** a `SKILL.md` body has 520 lines
- **THEN** validation passes and the advisory notes list the skill

### Requirement: External method skills land in the spine

External method skills SHALL NOT create a parallel spec/plan tree; examples are `superpowers`
brainstorming / writing-plans / executing-plans, where someone has them installed. In a spine-wired repo their artifacts SHALL land in
`openspec/changes/<id>/`: a brainstorming design feeds the EPIC (`proposal.md`), `writing-plans` is
superseded by the PLAN (`design.md` + `tasks.md`), and execution is tracked via `/opsx:apply`. The
catalogue SHALL NOT need them: elicitation is `epic-planning`'s.

#### Scenario: A brainstorming design is shaped as the EPIC

- **WHEN** a contributor uses `superpowers:brainstorming` in a spine repo
- **THEN** the resulting design is authored as the change's `proposal.md`, not as a separate
  `docs/superpowers/specs/` file

#### Scenario: Nothing external is installed

- **WHEN** a person starts `epic-planning` without `superpowers`
- **THEN** the elicitation runs, and the person is not asked to install it

## ADDED Requirements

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
