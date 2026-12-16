## ADDED Requirements

### Requirement: Required bundles are rendered into the installed manifest

Every non-core bundle's generated `.claude-plugin/plugin.json` SHALL carry `dependencies`:
`meaningfy-core@<marketplace>` first, then each bundle of its `requires` in file order, in the same
form, with no version range; `meaningfy-core`'s manifest SHALL carry none. A manifest that differs
from its rendering SHALL fail the bundle gate (BU-2, DEC-19).

#### Scenario: A bundle with requirements

- **WHEN** `make bundles` renders `meaningfy-building`, which requires `meaningfy-architecture`
- **THEN** its manifest's `dependencies` is `["meaningfy-core@meaningfy-skillery",
  "meaningfy-architecture@meaningfy-skillery"]`

#### Scenario: Core is rendered explicitly

- **WHEN** `make bundles` renders `meaningfy-sales`, which requires `meaningfy-consulting`
- **THEN** its plugin manifest declares `meaningfy-core` and `meaningfy-consulting` as dependencies,
  while `bundles.yaml` still lists only `meaningfy-consulting`

#### Scenario: A hand-edited manifest

- **WHEN** a contributor removes an entry from a generated manifest by hand
- **THEN** validation fails with "is stale — run make bundles"

#### Scenario: claude plugin validate accepts `dependencies` (@manual)

- **WHEN** the maintainer runs `claude plugin validate bundles/<bundle>` for each of the 9 bundles
  after `make bundles`
- **THEN** each run passes with no warning on `dependencies` and the key is kept; a warning or a
  stripped key stops the delivery stage for the owner's decision

#### Scenario: A throw-away install pulls the dependencies (@manual)

- **WHEN** the maintainer installs `meaningfy-sales@meaningfy-skillery` from the repository as a
  local marketplace into an empty Claude configuration folder
- **THEN** `claude plugin list` shows `meaningfy-sales`, `meaningfy-core` and
  `meaningfy-consulting`; otherwise the delivery stage stops for the owner's decision

#### Scenario: A synced copy keeps the bundle enabled (@manual)

- **WHEN** the owner installs a non-core bundle with its rendered `dependencies` and opens the
  synced copy in the desktop app before the release
- **THEN** the bundle, `meaningfy-core` and each required bundle are enabled there; otherwise the
  release waits for the owner's decision
