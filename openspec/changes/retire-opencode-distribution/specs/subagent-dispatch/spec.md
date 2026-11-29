## MODIFIED Requirements

### Requirement: The coordinator meets the discipline at session start
The discipline SHALL live in the `guardrails` skill, name no particular agent, and hold on
Claude Code (DEC-8, DEC-11). The repository's `AGENTS.md` and the `AGENTS.md` template of
`project-setup` SHALL each mandate it in one line.

#### Scenario: A project set up from the template carries the mandate
- **WHEN** `project-setup` renders a new project's `AGENTS.md`
- **THEN** it contains the line that points subagent dispatch to `guardrails`

### Requirement: Long commands are awaited without polling
A command that fits the tool's timeout SHALL run in the foreground; a longer one SHALL run in the
background and be awaited by one completion notice or one blocking wait. A sleep loop SHALL NOT be
used. A hook shipped in the bundle every Meaningfy session installs SHALL deny sleep loops only,
SHALL allow a single sleep and a blocking wait,
SHALL fail open on its own error, and its message SHALL offer the foreground first
(lean-delivery DEC-12).

#### Scenario: A polling loop is denied
- **WHEN** an agent runs a shell loop that sleeps until a CI run completes
- **THEN** the hook denies it with a message that offers the foreground first

#### Scenario: A blocking wait is allowed
- **WHEN** an agent runs one blocking command that waits for CI checks
- **THEN** the hook allows it
