## ADDED Requirements

### Requirement: Every skill declares exactly one type

Every `SKILL.md` SHALL declare exactly one `type` of `methodology`, `practice`, `policy` or
`template` in its frontmatter, and a skill of type `methodology` SHALL own a workflow file.

#### Scenario: A skill without a type

- **WHEN** the lint runs on a skill whose frontmatter has no `type`
- **THEN** the lint fails, naming the skill, the requirement SK-1 and the four allowed values

#### Scenario: A methodology without a workflow

- **WHEN** a skill declares `type: methodology` and owns no `assets/workflows/*.workflow.json`
- **THEN** the lint fails and names the missing workflow file
