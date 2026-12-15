# Acceptance report: agent-contract

Skillery is the company's catalogue of skills (reusable knowledge) and agents (named AI assistants, one file each in `agents/`). An EPIC is a planned piece of work; this one is `openspec/changes/agent-contract`. A DEC is a decision recorded in `proposal.md`; a `D-n` is a decision taken during delivery, kept in `evidence/delivery-decisions.md`; an OQ is an open question in `tasks.md`.

## 1 In short

Nothing used to check that an agent keeps to one job per session. Two agents still spanned a whole piece of work, one loaded every tool definition into each session, and eight roles had no agent and no recorded reason. The rules for an agent's header (its "frontmatter") lived as constants in lint code. Now one schema file, `skills/guardrails/assets/schemas/agent.schema.yaml`, holds those rules. Every one of the 18 agents states a **Goal** (one session's aim, "done when …") and a **Stop** (when it ends the session). A lead agent's goal names the phases of its workflow that one session covers, never the whole workflow. The lint checks all of this. Someone adding or editing an agent now gets a clear finding if the header is wrong, the goal is missing or too wide, an MCP tool (an external-service tool) is listed without `ToolSearch` (which defers loading tool definitions), or a role lacks an agent or a reason. One planned item, trimming the context four read-only agents load (`omitClaudeMd`), is built but not switched on.

## 2 What was done

- **Stage 1, schema and header check** ([PR 575](https://github.com/meaningfy-ws/skillery/pull/575)): the schema, plus the blocking check `agent_frontmatter` that validates every agent against it. The old Python constants were removed.
- **Stage 2, Goal and Stop** ([PR 576](https://github.com/meaningfy-ws/skillery/pull/576)): the check `agent_iteration_contract`, and a Goal and Stop in all 18 agents; the eight leads got goals naming their phases. Release-manager, technical-writer and team-lead were the known offenders. The check is blocking.
- **Stage 3, tools and roles** ([PR 577](https://github.com/meaningfy-ws/skillery/pull/577)): the check `agent_mcp_deferred` (advisory), `ToolSearch` added to `sales-agent`, a recorded reason for each of the eight agent-less roles, and the blocking check `role_agent_or_reason`. It replaces an older advisory report.
- **Stage 4, `omitClaudeMd` and docs** ([PR 578](https://github.com/meaningfy-ws/skillery/pull/578)): the schema key `omitClaudeMd` (skip loading the project's CLAUDE.md), allowed on delegated agents only; docs and CHANGELOG updated. No agent sets it (D-19).

## 3 How it was done

Each stage was built test-first, with `make validate` (the repository's full check) green on its final commit and the stage checked against its briefs. Stage 1 ran one builder in order. Stage 2 ran two builders in one worktree on separate files. The last stage also had a correctness-and-design review: no critical finding, six minor ones.

## 4 Decisions to vet

DEC-1 and DEC-5 were yours; the rest were taken by recommendation while you were away.

- **DEC-2**: the schema covers the header only, as JSON Schema in YAML; Goal and Stop are lint rules, since a schema cannot read Markdown. Recommend accept.
- **DEC-3**: Goal and Stop live in the agent's body, which is what it reads, not in the header. Recommend accept.
- **DEC-4**: a lead's goal names phase ids and may not run from the first phase to the last. Consequence: the ranges in `design.md` D-4 stand (OQ-1). Recommend accept, looking at `system-architect`, `conceptual-modeller` and `lawyer`.
- **DEC-6**: each sibling EPIC owns its own schema file; no shared one. Recommend accept.
- **DEC-7**: header validation moved from the old `agent_conformance` check to `agent_frontmatter`, so each defect is reported once. Recommend accept.
- **DEC-8**: no MCP tool dropped without evidence; `sales-agent` gains `ToolSearch`; `lawyer` is exempt because his read-only Overleaf list would be lifted by it; the check stays advisory. Recommend accept; it turns blocking only after the measurement in OQ-3.
- **DEC-9**: no new agent; spare roles are played by existing ones or are built-ins, each with a recorded reason. Recommend accept.
- **DEC-10**: `omitClaudeMd` on four read-only opponents only after a verified run. Consequence: delivered as "recorded, not adopted" (see D-19). Recommend accept.
- **DEC-11**: Gherkin tests only for behaviour changes, not for every agent. Recommend accept.
- **DEC-12**: check levels: two blocking at once, `agent_iteration_contract` advisory then blocking, `agent_mcp_deferred` advisory. Recommend accept.
- **DEC-13**: models stay family aliases; no token or money field; no agent changes model. Recommend accept.
- **DEC-14**: appetite (size class) LARGE. Recommend accept.
- **D-19**: task 4.1 (the verification run) stayed blocked because no model spend is accepted (OQ-6), so tasks 4.3 and 4.4 were skipped and no agent sets `omitClaudeMd`. Consequence: the saving is unrealised until you accept the spend. Recommend accept, then approve the small spend (two runs of one trivial prompt).

DEC-15 (spec deltas written by the planner, not a subagent) is a further unvalidated deviation; recommend accept.
Delivery decisions D-10 to D-18 were taken by the team lead within the plan: builder arrangements, a loose reading of D-5 that also requires Goal and Stop of scheduled agents (D-16), and treating RISK-3 as retired (D-17). Recommend accept.

## 5 Demo and assessment

No demo. This EPIC changes the rules and lint for agent files, not a use case a user runs. The one scenario that would have been shown, the `@manual` run of 4.1, is blocked by D-19 and was never written, and `design.md` defines no "Succeeds when" line. Evidence in its place: the stage checks and `make validate` on each stage, and `make lint` passes on the merged `develop` today.

## 6 Measurements

No measure defined. The only measurement the PLAN names (input tokens with and without `omitClaudeMd`, and with and without `ToolSearch`) is open as OQ-6 and OQ-3.

## 7 Left open

- **OQ-1**: you validate the lead goal ranges; risk is one Goal line and one feature row per lead to change.
- **OQ-3**: `scenario-runner` must measure whether `ToolSearch` really defers tool definitions. Until then `agent_mcp_deferred` is advisory, and the saving is an assumption.
- **OQ-4**: you validate DEC-2 to DEC-14 and DEC-15 (section 4).
- **OQ-6**: no model spend for now; accepting it unblocks 4.1, then 4.3 and 4.4, and flips the "recorded, not adopted" docs row.
- Known gaps from the review: the agent template says six labels are checked in order, but only Goal and Stop are required; `omitClaudeMd: false` on a non-delegated agent is also flagged, with no test for a scheduled agent.
- `make lint` still prints advisory notes about a retired `metadata.posture` key in some agents; not part of this EPIC.

## 8 Your answer

Reply `accept agent-contract` or `reject agent-contract: <what is wrong>`.
