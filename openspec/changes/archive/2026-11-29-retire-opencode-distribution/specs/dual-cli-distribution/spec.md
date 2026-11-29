## REMOVED Requirements

### Requirement: Single version source

**Reason**: The opencode catalogue and installer are deleted (DEC-1); the rest merges with the
generator's version rules into one neutral spec (DEC-4).

**Migration**: `distribution` requirement *Single version source*.

### Requirement: AGENTS.md canonical, CLAUDE.md pointer, no symlink

**Reason**: The capability is renamed to `distribution` (DEC-4); the opencode scenario becomes "any
agent CLI reads `AGENTS.md`" (DEC-2).

**Migration**: `distribution` requirement *AGENTS.md canonical, CLAUDE.md pointer, no symlink*.

### Requirement: MCP documented per-tool setup with templates

**Reason**: The opencode template shape is dropped (DEC-1, DEC-5); only the Claude template stays.

**Migration**: `distribution` requirement *MCP setup is documented, never committed*.

### Requirement: External-dependency and baseline-pack compatibility matrix

**Reason**: `dependencies.yaml` drops `opencode_status` and `opencode_install`, and the baseline
packs were per-CLI (DEC-1); the register itself stays.

**Migration**: `distribution` requirement *External dependencies are registered once*.

### Requirement: Per-CLI documentation split

**Reason**: The opencode runbook and the mapping page are deleted (DEC-5); one Claude runbook stays.

**Migration**: `distribution` requirement *Claude install runbook*.

### Requirement: Tool-native registration stays separate

**Reason**: With one CLI there is no cross-CLI registration form to keep apart.

**Migration**: none: opencode retired (DEC-1).

### Requirement: Hook intent inventory and per-CLI adoption

**Reason**: The per-CLI bindings lose their opencode side; the inventory, its mechanisms, phases
and mod-binding check stay (DEC-4).

**Migration**: `distribution` requirement *Hook intent inventory*.

### Requirement: Skill bodies are CLI-agnostic

**Reason**: The capability is renamed to `distribution` (DEC-4); the audit scenario goes with the
deleted audit page (DEC-5). The rule stays (DEC-2).

**Migration**: `distribution` requirement *Skill bodies are CLI-agnostic*.

### Requirement: Single-home dual-CLI authoring rule

**Reason**: The rule no longer asks for two CLIs; `AGENTS.md` now holds the Claude Code target and
the neutral habits (DEC-2, DEC-6), and the `dual-cli/` annex is flattened (DEC-5).

**Migration**: `distribution` requirement *Single-home authoring rule*.

### Requirement: One neutral bundle manifest

**Reason**: The capability is renamed to `distribution` (DEC-4).

**Migration**: `distribution` requirement *One neutral bundle manifest*.

### Requirement: Skills and agents are installed from their single source

**Reason**: The opencode installer and catalogue are deleted (DEC-1); the Claude bundle rules move
unchanged (DEC-4).

**Migration**: `distribution` requirement *Skills and agents are installed from their single
source*.

### Requirement: Installing a bundle loads exactly that bundle

**Reason**: The two opencode installer scenarios go with the installer (DEC-1); the Claude
scenarios move (DEC-4).

**Migration**: `distribution` requirement *Installing a bundle loads exactly that bundle*.

### Requirement: Skill and agent frontmatter is strict YAML

**Reason**: The capability is renamed to `distribution` (DEC-4); the reason now names any strict
loader, e.g. `npx skills` (DEC-2).

**Migration**: `distribution` requirement *Skill and agent frontmatter is strict YAML*.

### Requirement: Only released items are installable

**Reason**: The capability is renamed to `distribution` (DEC-4); "either CLI" becomes "any route".

**Migration**: `distribution` requirement *Only released items are installable*.

### Requirement: A Claude-only artifact type is a recorded gap

**Reason**: With opencode retired a mod is no gap; the opencode catalogue scenario and the
compatibility page go (DEC-1, DEC-5).

**Migration**: `distribution` requirement *Mods ship in their bundle*.
