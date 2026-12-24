# user-documentation Specification

## Purpose
How the documentation is organised by reader: one install page, one page per bundle, one developer
section, and lists that follow the catalogue generated from it.
## Requirements
### Requirement: One install page
`docs/modules/ROOT/pages/environment/setup.adoc` SHALL be the one install page: install, verify, external dependencies,
prerequisites, update, and uninstall and conflicts. The prerequisites of one bundle SHALL be on that
bundle's page, linked from `setup.adoc`, except those of `meaningfy-core`, which stay in `setup.adoc`.

#### Scenario: A reader removes the catalogue
- **WHEN** a reader looks for how to uninstall
- **THEN** `setup.adoc` holds the steps and `README.md` links to them

### Requirement: One generated page per bundle
Each bundle of `bundles.yaml` SHALL have `docs/modules/ROOT/pages/bundles/<bundle>/index.adoc`. `make skill-inventory`
SHALL render its summary, install, verify and reference blocks from the catalogue and
`dependencies.yaml`, keeping the hand-written text, and SHALL render the bundle chooser. A bundle with
no page, or a stale generated block, SHALL fail validation.

#### Scenario: A bundle without a page
- **WHEN** `bundles.yaml` lists a bundle that has no page and validation runs
- **THEN** it fails and names the missing or stale file

### Requirement: User guides sit with their bundle
These user guides SHALL sit in their bundle's folder under `docs/modules/ROOT/pages/bundles/`: `rules.adoc` and
`communication.adoc` (`meaningfy-core`), `architecture-records.adoc` and `conformance-and-drift.adoc`
(`meaningfy-building`), `sales-agent.adoc`, `devops-agents.adoc`, `navigator.adoc` and `vault-assistant.adoc`.
The upgrade guide is not among them: it is `docs/**/upgrading-to-5.adoc`. Each bundle page
SHALL carry hand-written `First use` and `Way of working` sections.

#### Scenario: A reader has installed a bundle
- **WHEN** the reader opens the bundle's page
- **THEN** it says what to do first and how the work goes

### Requirement: Catalogue lists are generated
The catalogue lists SHALL be generated, and drift SHALL fail validation: the bundle table of
`README.md`, the role list of `docs/modules/ROOT/pages/index.adoc` and the workflow and agent lists of
`docs/modules/ROOT/pages/practice/index.adoc`.

#### Scenario: A hand edit of a generated list
- **WHEN** a generated block is edited by hand and validation runs
- **THEN** it fails and names the file

### Requirement: The sales setup page needs no skill file
The sales setup page SHALL carry configuration keys and two example files generated from the
`sales-operations` skill, in `docs/modules/ROOT/pages/bundles/meaningfy-sales/sales-agent.adoc`.

#### Scenario: The source changes
- **WHEN** a key or example line of the skill changes and the page is not regenerated
- **THEN** validation fails

### Requirement: Terms have one glossary
`docs/modules/ROOT/pages/glossary.adoc` SHALL hold the terms, each entry linking its source, and `README.md` and every
bundle page SHALL link it.

#### Scenario: A reader meets a term
- **WHEN** a reader is on a bundle page
- **THEN** the page links the glossary

### Requirement: Developer pages form one section
Pages for those who develop this repository SHALL sit under `docs/modules/ROOT/pages/development/`, and
`CONTRIBUTING.md` SHALL give the first steps: clone, tool versions, install and validate.

#### Scenario: A new contributor
- **WHEN** a contributor opens `CONTRIBUTING.md`
- **THEN** it names `make install` as the first command

### Requirement: Per-deployment values are not documented
`docs/modules/ROOT/pages/environment/mcp-setup.adoc` SHALL give no endpoint, token, database name or account for the Google
and Odoo servers, and SHALL say that the operator of that computer sets them per deployment.

#### Scenario: A reader configures Odoo
- **WHEN** a reader reaches the Odoo configuration
- **THEN** the page says who sets the values and shows how a profile is created

