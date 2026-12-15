## ADDED Requirements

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

## REMOVED Requirements

### Requirement: A skill fix names its posture

**Reason**: `metadata.posture` retires; the skill type replaces it (handbook decision 2026-12-14,
X-5, skill-types DEC-3).
**Migration**: name the skill's type instead ("A skill fix names its type"); the R rule (no client
domain fact in `SKILL.md`) is kept under practice.
