## REMOVED Requirements

### Requirement: Generation traces to a single source

**Reason**: The opencode catalogue and install-time agent files are deleted (DEC-1); the rule moves
for the Claude renderings (DEC-4).

**Migration**: `distribution` requirement *Generation traces to a single source*.

### Requirement: Full-parity coverage with explicit gaps

**Reason**: Parity with opencode is no longer a goal, and the installer that reported gaps is
deleted.

**Migration**: none: opencode retired (DEC-1).

### Requirement: Agent frontmatter mapping

**Reason**: `tools/opencode-agent-map.json` is deleted; the model aliases move into the generator
as a constant and are still checked (D-1).

**Migration**: `distribution` requirement *Agent vocabulary is checked*.

### Requirement: Bundle grouping preserved

**Reason**: The opencode install side is deleted (DEC-1); the Claude bundle grouping moves (DEC-4).

**Migration**: `distribution` requirement *Bundle grouping preserved*.

### Requirement: Version written from VERSION

**Reason**: The opencode catalogue is deleted (DEC-1); writing the version is merged into the
single version rule (DEC-4).

**Migration**: `distribution` requirement *Single version source*.

### Requirement: Pinned opencode version

**Reason**: `.opencode-version` and the agent renderer it pinned are deleted.

**Migration**: none: opencode retired (DEC-1).

### Requirement: Deterministic output and drift gate

**Reason**: The opencode catalogue leaves the drift gate (DEC-1); the gate moves (DEC-4).

**Migration**: `distribution` requirement *Deterministic output and drift gate*.

### Requirement: Parity and version-sync gates

**Reason**: The parity gate, its CI job and `make opencode-report` are deleted (DEC-1); the version
sync is merged into the single version rule (DEC-4).

**Migration**: `distribution` requirement *Single version source*.

### Requirement: Generator and gates are make targets

**Reason**: `make opencode-report` is deleted (DEC-1); the other targets move (DEC-4).

**Migration**: `distribution` requirement *Generator and gates are make targets*.

### Requirement: Generated artefacts are not committed unless a CLI's installer requires it

**Reason**: The opencode catalogue is no longer committed (DEC-1); the committed set is now the
Claude renderings and the schema copy.

**Migration**: `distribution` requirement *Committed renderings*.

### Requirement: Agent type is rendered per CLI

**Reason**: The opencode `mode` rendering is deleted with the installer; the `type:` vocabulary
moves into the generator as a constant and is still checked (D-1).

**Migration**: `distribution` requirement *Agent vocabulary is checked*.
