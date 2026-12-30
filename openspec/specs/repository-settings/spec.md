# repository-settings Specification

## Purpose

A scaffolded repository keeps its skillery settings in one file, `skillery-conf.toml`, and only those
that differ from their default. This capability holds the file, the defaults, the one reader, the
reading of the two older files, and the command that moves them.

## Requirements

### Requirement: A repository's skillery settings live in one file
Every skillery setting of a scaffolded repository SHALL be one key or table of `skillery-conf.toml`
at the repository root, read through `scripts/quality/skillery_conf.py`; only the integrity guard,
which runs alone, keeps its own copy of the read rule. A new setting MUST be added there, with a
default that holds when the key is absent, and MUST NOT get a file of its own. The reader SHALL
stop, exit 2, on a top-level key of that file it does not know.

#### Scenario: A key the reader does not know
- **WHEN** the file holds the line `stlye = "low-code"`
- **THEN** the reader exits 2 with one line naming the file and the key

### Requirement: A setting is written only when it differs from its default
An absent `style` SHALL read as `engineered`, an absent `tier` as the default tier of the style, an
absent `archetype` as `product`. The scaffold SHALL write a key only when its value differs from
that default, and SHALL write no file when nothing differs and no decision id is given; a decision id
given with `engineered` SHALL be kept in a `setup` entry. A written default SHALL be read without a
finding.

#### Scenario: A default scaffold
- **WHEN** a product is scaffolded with no `--style` and no `--assurance`
- **THEN** no `skillery-conf.toml` exists and `make check-all` exits 0

#### Scenario: A lighter style
- **WHEN** a product is scaffolded with `--style low-code`
- **THEN** the file holds `style = "low-code"` and one `setup` entry, and no `tier` line

#### Scenario: A tier and an archetype that differ
- **WHEN** a library is scaffolded with `--assurance critical`
- **THEN** the file holds `tier = "critical"` and `archetype = "library"`, and no `style` line

### Requirement: Gate entries and overrides are never removed by a program
A `[[gate]]` entry that holds a decision or an approval, and every `[[override]]` table, SHALL stay
in the file whatever the keys say. The scaffold SHALL never rewrite an existing settings file.

#### Scenario: A promotion returns the style to the default
- **WHEN** a `prototype-first` repository is promoted
- **THEN** the `style` line is removed, the `setup` and `promote` entries stay, and the style reads `engineered`

#### Scenario: A re-run with force
- **WHEN** the scaffold runs again with `--force` on a repository that has the file
- **THEN** the file is unchanged

### Requirement: The old files are read while the new one is absent
While `skillery-conf.toml` is absent, the reader SHALL read `development-style.toml` and
`quality-profile.toml` with the same keys. When the new file and an old file
both exist, the reader SHALL exit 2 with one line naming both. A file
that exists and cannot be read SHALL stop the reader and SHALL NOT read as defaults.

#### Scenario: A repository scaffolded before this change
- **WHEN** a repository holds only the two old files and the skills are updated
- **THEN** every reader gives the style, the tier and the levels it gave before

#### Scenario: Old and new together
- **WHEN** a repository holds `skillery-conf.toml` and `quality-profile.toml`
- **THEN** the style check exits 2 with one line naming both files

#### Scenario: A file that cannot be read
- **WHEN** `skillery-conf.toml` is a directory or holds malformed TOML
- **THEN** the reader exits 2 with one line naming the file

### Requirement: The move says why it writes no file
When every setting is its default, `skillery_conf.py move` SHALL write no `skillery-conf.toml` and
SHALL print one line that says so.

#### Scenario: A repository with only defaults
- **WHEN** both old files hold only defaults and the move runs
- **THEN** it deletes both, prints a line for each, and prints that no new file is needed

### Requirement: One command moves the old files and proves the result
`skillery_conf.py move` SHALL write `skillery-conf.toml` from the old files, keeping every gate
entry that holds a decision or an approval and every override, and SHALL delete the old files only
after the new file reads to the same style, archetype, tier, entries and overrides. It SHALL change
nothing and exit 2 when that proof fails or when a check script of the repository is an older copy.
Run again after an interruption, it SHALL delete the old files once the new file passes the proof.

#### Scenario: Four repositories
- **WHEN** the move runs in a low-code repository with two gate entries, in two engineered ones with one override each, and in an engineered one at the default tier with no override
- **THEN** the first three hold one settings file each and the fourth holds none, 3 files where 8 were

#### Scenario: A move that cannot prove itself
- **WHEN** the composed file reads to another tier than the old files
- **THEN** the command exits 2, the old files are unchanged and no new file exists

#### Scenario: A move interrupted after the write
- **WHEN** the new file and the old files both exist and read the same, and the move runs again
- **THEN** the old files are deleted and the new file is unchanged

#### Scenario: Older check scripts
- **WHEN** the repository's `scripts/quality/check_profile.py` does not use the reader
- **THEN** the command exits 2 naming that script and changes nothing
