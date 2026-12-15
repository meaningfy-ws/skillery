# Agent roles

Each role of the agent runtime: its model, effort, spawn rule, rules activity, tools and the command families it may run without a warning. This table is rendered from `skills/guardrails/assets/role-inventory.json` by `make skill-inventory`; do not edit it by hand.

| Role | Agents (played by) | Model | Effort | Spawn | Activity | Tools allowed | Bypass |
|---|---|---|---|---|---|---|---|
| `lead` | conceptual-modeller, devops-engineer, lawyer, release-manager, system-architect, team-lead, technical-writer | sonnet |  | named |  | Read, Grep, Glob, Edit, Write, Bash, Skill, Agent, ToolSearch, `mcp__gitnexus__*`, `mcp__serena__*`, `mcp__overleaf__*` | test-run, git-write, env-sync, containers |
| `planner` | epic-planner | opus |  | named |  | Read, Grep, Glob, Edit, Write, Bash, Skill, Agent, ToolSearch | test-run, git-write, env-sync |
| `builder` | implementer | sonnet | medium | named | coding | Read, Edit, Write, Glob, Grep, Bash, ToolSearch, `mcp__serena__*`, `mcp__ast-grep__*` | git-write, env-sync, test-run, containers |
| `fixer` | (implementer) | sonnet | medium | named | coding |  | git-write, env-sync, test-run, containers |
| `reviewer-single` | code-reviewer, infra-reviewer | sonnet |  | named | code-review | Read, Grep, Glob, Bash, Skill, ToolSearch | test-run |
| `reviewer-merged` | (code-reviewer), (general-purpose) | opus |  | named | code-review |  | test-run |
| `verifier` | verifier | sonnet | low | named | code-review | Read, Grep, Glob, Bash | test-run |
| `cold-reader` | adversarial-reader | sonnet |  | named |  | Read, Grep, Glob |  |
| `watch` | ops-watch | sonnet | low | named |  | Read, Grep, Glob, Bash, Skill |  |
| `proposal` | proposal-writer | sonnet |  | named |  | Read, Grep, Glob, Write, Skill, Agent |  |
| `sales` | sales-agent | sonnet |  | named |  | Read, Grep, Glob, Write, Edit, Skill, Agent, ToolSearch, `mcp__odoo__*`, `mcp__google-workspace__*` |  |
| `explorer` | Explore | haiku |  | model |  |  |  |
| `attacker` | plan-attacker | sonnet |  | named |  | Read, Grep, Glob |  |
| `gate-reader` | gate-runner | sonnet |  | named |  | Read, Grep, Glob, Skill | test-run |
| `gate-run-2` | (general-purpose) | sonnet |  | model |  |  | test-run |
| `spec-delta` | (general-purpose) | sonnet |  | model |  |  | test-run |
| `general` | general-purpose, claude, Plan | null |  | model |  |  | test-run, git-write, env-sync, containers |
| `utility` | web-fetch, claude-code-guide, statusline-setup | null |  | named |  |  |  |
| `fork` | fork | null |  | reason |  |  | test-run, git-write, env-sync, containers |
