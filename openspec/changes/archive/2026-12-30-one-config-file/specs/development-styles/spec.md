## MODIFIED Requirements

### Requirement: The style is recorded in one file and held by a check
The scaffold SHALL record a style other than `engineered` in `skillery-conf.toml`
(`repository-settings`), with one entry per gate passed, SHALL never overwrite that file, and SHALL
install a check that `make check-all` runs at every tier. The check SHALL fail when `AGENTS.md`
names another style than the settings give, or exists and names none while the style is not
`engineered`.

#### Scenario: A lighter style scaffolded
- **WHEN** a repository is scaffolded with `--style low-code`
- **THEN** the settings hold `low-code` with one `setup` entry and `make check-all` runs the style check

#### Scenario: A re-run does not rewrite the record
- **WHEN** the scaffold runs again with `--force`
- **THEN** the settings file is unchanged

#### Scenario: A misnamed settings file
- **WHEN** a low-code repository's file is named `skillery_conf.toml` and `AGENTS.md` names `low-code`
- **THEN** the style check exits 1 with one line saying that `AGENTS.md` names `low-code` and the record holds `engineered`

#### Scenario: A promoted repository keeps its entries
- **WHEN** the settings hold a `setup` and a `promote` entry and no `style` line
- **THEN** the style check exits 0 and the style reads `engineered`
