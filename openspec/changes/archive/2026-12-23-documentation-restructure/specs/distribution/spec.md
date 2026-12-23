## MODIFIED Requirements

### Requirement: The recommended install needs no superpowers
The install path and the scaffolded project files SHALL NOT tell a person to install `superpowers`. The
register SHALL keep it as optional for contributors, with its version, and the setup guide SHALL say that
a person who has it installed may switch it off, since the catalogue ships skills of the same names
(DEC-10, D-5).

#### Scenario: A new installer
- **WHEN** a person follows `docs/environment/setup.md` to its last step
- **THEN** no step installs `superpowers`, and the three disciplines are listed under `meaningfy-core`
