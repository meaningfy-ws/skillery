## ADDED Requirements

### Requirement: Hard references are declared dependencies and the bundle graph is acyclic

A skill's hard reference to a skill of another bundle SHALL be declared in its bundle's `requires`
and rendered into the installed plugin manifest; the bundle graph SHALL have no cycle and core SHALL
depend on no other bundle.

#### Scenario: An undeclared hard reference

- **WHEN** a workflow phase loads a skill of a bundle its own bundle does not require
- **THEN** the lint fails, naming the phase, the skill and the missing `requires` entry

#### Scenario: A soft mention

- **WHEN** a skill names another bundle's skill only under *Related*
- **THEN** the lint accepts it and the skill is never loaded through that mention
