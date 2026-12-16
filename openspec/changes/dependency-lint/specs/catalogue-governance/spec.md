## MODIFIED Requirements

### Requirement: Bundles declare the bundles they require

A bundle in `bundles.yaml` SHALL list under `requires:` every other bundle its skills, workflows or
agents hard-reference (skill-dependencies); `meaningfy-core` is implicit, SHALL NOT be listed and
SHALL require no bundle. The requirement graph SHALL be acyclic; a hand-off that breaks this SHALL
be reworded as related or the skill moved, never hidden by a new requirement. Each non-core
bundle's generated manifest SHALL declare `meaningfy-core` and its required bundles as dependencies.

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

#### Scenario: Core is rendered explicitly

- **WHEN** `make bundles` renders `meaningfy-sales`, which requires `meaningfy-consulting`
- **THEN** its plugin manifest declares `meaningfy-core` and `meaningfy-consulting` as dependencies,
  while `bundles.yaml` still lists only `meaningfy-consulting`
