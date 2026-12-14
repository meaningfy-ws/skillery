## MODIFIED Requirements

### Requirement: A subagent starts fresh from a brief
A subagent SHALL start from a written brief, not from a copy of the coordinator's conversation; a copy
(a fork, where the CLI offers one) SHALL be used only for a short task whose need is nuance from the
conversation that would cost more to write down (DEC-1), and its prompt SHALL state that need on a line
`fork-reason:`. The brief SHALL state the goal and why, the
inputs as paths rather than pasted content, what is already decided or ruled out — including
decisions made only in conversation — the scope and no-gos, and the report expected; where a written
artifact already holds the context, the brief SHALL point to it. A catalogue agent SHALL preload
one skill its role needs under `skills:` in its definition: builder `cosmic-python`, reviewer
`meaningfy-code-review`, checker `stage-check`. This sentence applies in this change to the
delivery workers (`implementer`, `code-reviewer`, `checker`); the other catalogue workers follow
once their floors are measured. Whether the agent lists the `Skill` tool, and
whether its MCP tools are named exactly or by wildcard, SHALL follow the variant task 1.4 selects,
the one measured under 40 k tokens at start (D-3); when the exact-name variant is selected, builder
and fixer name the six Serena essentials `serena.get_symbols_overview`, `find_symbol`,
`find_referencing_symbols`, `replace_symbol_body`, `insert_after_symbol`, `get_diagnostics_for_file` and
`ast-grep.find_code`;
reviewers the Serena read tools and `get_diagnostics_for_file` only. GitNexus tools SHALL be on the lead only. `ToolSearch` stays
for the rare tool outside the list. A read-only catalogue agent `checker` (Read, Grep, Glob, Bash;
role `checker`; `stage-check` preloaded) SHALL check finished work. Builder and fixer briefs SHALL
use the builder card
`epic-delivery/assets/templates/builder-brief.md` (at most 2 KB: task, design anchor, scenario
file, gate command, worktree path, rules, report shape), cite `cosmic-python` principles by id, and
carry Serena's six essential tool names; a subagent SHALL NOT call `initial_instructions`. No
budget or turn limit SHALL be imposed, and no stop rule beyond the card's one stop line (no new
passing test after `fixer_max_red_runs` gate runs in a row); the task definition bounds the run
(DEC-3, DEC-5, DEC-13, D-3, D-15; `agent-runtime` D-10; `role-rules` DEC-7).

#### Scenario: A decision taken only in chat reaches the subagent
- **WHEN** the owner decided in conversation that a file is out of scope, and the task file does not
  say so
- **THEN** the brief states that decision

#### Scenario: Context already written down is pointed to
- **WHEN** the task, its design and its scenarios are in files
- **THEN** the brief names their paths and does not paste their content

#### Scenario: The implementer's definition
- **WHEN** `agents/implementer.md` is read
- **THEN** `skills:` lists `cosmic-python`; when 1.4 selected the no-Skill variant, `tools:` holds no `Skill`; when 1.4 selected exact names, `tools:` holds no `mcp__serena__*` and the six Serena essentials and `ast-grep.find_code` are named one by one

#### Scenario: A fixer brief
- **WHEN** the lead briefs a fixer for finding F-3
- **THEN** the brief follows the builder card, cites `PR-SRP` by id rather than the catalogue, names Serena's six essentials, and the fixer calls no `initial_instructions`

#### Scenario: The checker is read-only
- **WHEN** a `checker` agent is dispatched on a finished task
- **THEN** it has Read, Grep, Glob and Bash only and edits no file

#### Scenario: A fork states its reason
- **WHEN** the lead forks itself for a short task
- **THEN** the fork's prompt holds a `fork-reason:` line that names the nuance the fork needs

### Requirement: Long commands are awaited without polling
A command that fits the tool's timeout SHALL run in the foreground; a longer one SHALL run in the
background and be awaited by one completion notice or one blocking wait. A sleep loop SHALL NOT be
used. A hook shipped in the bundle every Meaningfy session installs SHALL deny sleep loops and the
waits built from `tail` that the `test-control` spec names, and nothing else,
SHALL allow a single sleep and any other blocking wait,
SHALL fail open on its own error, and its message SHALL offer the foreground first
(lean-delivery DEC-12; delivery-economy DEC-5).

#### Scenario: A polling loop is denied
- **WHEN** an agent runs a shell loop that sleeps until a CI run completes
- **THEN** the hook denies it with a message that offers the foreground first

#### Scenario: A blocking wait is allowed
- **WHEN** an agent runs one blocking command that waits for CI checks
- **THEN** the hook allows it
