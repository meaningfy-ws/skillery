## ADDED Requirements

### Requirement: The file gates fit the scaffold
In a scaffolded project the architecting gate `drivers` SHALL pass on a write of the drivers table, the
gate `c4` on a write of the architecture page, and the modelling gate `examples` on a write of an
instance file in the model's folder. A write of another record table SHALL pass none of the three.

#### Scenario: The drivers table
- **WHEN** an architecture session in phase `drivers` writes
  `architecture/modules/architecture/examples/drivers.csv`
- **THEN** the phase becomes `use-cases`

#### Scenario: A record table is no model example
- **WHEN** a modelling session in phase `generate` writes
  `architecture/modules/architecture/examples/drivers.csv`
- **THEN** the phase stays `generate`
