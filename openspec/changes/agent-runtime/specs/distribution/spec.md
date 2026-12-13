## ADDED Requirements

### Requirement: The recommended install needs no superpowers
The install path and the scaffolded project files SHALL NOT tell a person to install `superpowers`. The
register SHALL keep it as optional for contributors, with its version, and the setup guide SHALL say that
a person who has it installed may switch it off, since the catalogue ships skills of the same names
(DEC-10, D-5).

#### Scenario: A new installer
- **WHEN** a person follows `docs/environment/setup-claude.md` to its last step
- **THEN** no step installs `superpowers`, and the three disciplines are listed under `meaningfy-core`

### Requirement: The setup guide explains the skill listing
`docs/environment/setup.md` SHALL say that the skill listing has a budget of 1 % of the model's context,
how a person sees which descriptions are missing, and which setting raises it (DEC-7, D-1).

#### Scenario: Skills do not fire on a smaller model
- **WHEN** a person works on a model with a 200,000-token context and looks in the guide for why a skill does not fire
- **THEN** the guide names `skillListingBudgetFraction` and the command that lists the hidden descriptions
