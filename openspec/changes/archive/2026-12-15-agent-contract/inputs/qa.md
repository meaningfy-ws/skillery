# Q&A record: agent-contract

Secondary, preserved, never groomed. The owner was away ("ask me nothing, I trust your decisions");
under R-0027 every question was answered by the planner's recommendation, to be validated by the
owner (R-0012: the todos in `../tasks.md`). Cross-cutting decisions X-1 to X-10
(`../../economy-rules/inputs/cross-cutting-decisions.md`) are binding and are cited, not re-asked.

## Inputs read (2026-12-15)

- `proposal.md` (SLICED, with "Open for shaping") and its spec delta.
- `../economy-rules/inputs/`: `cross-cutting-decisions.md`; `seeds/token-economy-handbook-2026-12-14.md`
  ("Iteration contract", "Agents: leads and workers", SY-2, C3, C4, CO-2, LI-5);
  `seeds/audit-findings-2026-12-14.md` (F-4, F-5, F-6, the building agent table);
  `reaudit-2026-12-15.md` (1.4, 2.8, the 8 roles of F-6); `../economy-rules/design.md` D-1, D-2 (ids).
- `../lint-contract/design.md` ("The check contract", D-1, D-2, D-7); `../workflow-contract/proposal.md`;
  `../context-economy/proposal.md`, `evidence/token-anatomy-2026-12-14.md` (experiment 4);
  `docs/environment/token-setup.md` (plugin-agent measurement); `docs/development/roadmap.md`.
- `docs/development/agent-template.md`; `openspec/specs/role-inventory/spec.md` (stage-3
  requirements); `skills/guardrails/SKILL.md` §5; `skills/guardrails/assets/role-inventory.json`,
  `session-thresholds.json`; `skills/epic-delivery/references/team-and-briefs.md` (UX designer).
- The 18 `agents/*.md` (body lines: `implementer` 40, `code-reviewer` 39, `lawyer` 39, cap 40) and
  `tests/features/agents/*.feature`; the 9 workflow files (phase ids).
- Code: `tools/repo_lint/lint.py` (`agent_conformance`, `_agent_frontmatter_errors`,
  `_agent_body_errors`, `role_inventory`, `_role_errors`, `role_inventory_report`), `tools/bundle_gen/gen.py`
  (`MODEL_ALIASES`, `AGENT_TYPES`, `agent_frontmatter`), `tools/skill_inventory.py` (role page),
  `mods/navigator/hook-io.ts` (reads the inventory).
- GitNexus impact (index 64 commits behind, indicative): `_agent_frontmatter_errors` LOW,
  `_agent_body_errors` LOW, `_role_errors` LOW, `role_inventory_report` MEDIUM.

## Findings that changed the shaping

- `omitClaudeMd` was measured on a plugin agent by the owner (14 Dec 2026, one run, 9,506 → 3,651
  first-call tokens; `docs/environment/token-setup.md`), so no spike is needed; the anatomy file's
  "not proven" predates it.
- `implementer` already names its seven MCP tools exactly and carries `ToolSearch`, which by
  `agent-template.md` keeps their definitions as names; `lawyer` (six Overleaf tools) and
  `sales-agent` (two server globs) have no `ToolSearch`. The re-audit's F-5 gap is these two.
- A living requirement forbids dropping an MCP tool without audit evidence
  (`role-inventory`, "Agents drop MCP tools their audit shows unused").
- Of the 8 roles of F-6, two are opponents (`reviewer-merged`, `gate-run-2`) and both already have a
  fitting named agent (`code-reviewer`, `gate-runner`).
- All 8 leads' primary skills ship a workflow file, so a lead's goal can name phase ids.

## Round 1 (2026-12-15): the proposal's open list

## Q: Where is the schema, and does it validate the body too?
- Asked because: "Open for shaping" 1; X-2 fixes the path.
- Answer: Decided by recommendation, to validate: `skills/guardrails/assets/schemas/agent.schema.json`,
  frontmatter only; the Goal and Stop lines are checked by the lint — because a JSON Schema reads data,
  not Markdown sections; rejected: a custom keyword for body sections.
- → DEC-2

## Q: Where do goal, done and stop live?
- Asked because: the handbook's iteration contract; frontmatter configures the runtime, the body is
  what the agent reads (assumption A-1).
- Answer: Decided by recommendation, to validate: `**Goal:**` first and `**Stop:**` last in the
  dispatch contract; the leads' Glue "Stop when" step moves into `**Stop:**` — because the agent must
  read its own stop, and the move keeps bodies within the 40-line cap; rejected: frontmatter fields.
- → DEC-3

## Q: How is "spans the whole activity" made deterministic?
- Asked because: the sliced spec scenario "a lead whose goal spans the whole activity".
- Answer: Decided by recommendation, to validate: a lead's goal names phase ids of its primary skill's
  workflow; a range from the workflow's first to its last phase is a finding; each lead's ranges are
  set in `design.md` D-4 for the owner to validate — because phase ids exist in all 8 workflows today;
  rejected: a reviewer's judgement.
- → DEC-4, todo for the ranges

## Q: Which of the 8 roles without an agent deserve one?
- Asked because: "Open for shaping" 2; DEC-1.
- Answer: Decided by recommendation, to validate: none new; the two opponent roles are played by
  existing named agents; the others record a reason — because a new agent costs a definition and its
  tests while a fitting one exists; rejected: agents for `fixer` and `spec-delta`.
- → DEC-9

## Q: One Gherkin scenario per changed agent, or one shared?
- Asked because: "Open for shaping" 3; `AGENTS.md` "every behavioural agent change ships with a
  Gherkin scenario".
- Answer: Decided by recommendation, to validate: a row in its own feature for each re-scoped lead;
  one shared feature for `omitClaudeMd`; Goal and Stop restating an existing unit are not behavioural
  — because only re-scoping and dropping project instructions change what an agent does.
- → DEC-11

## Round 2 (2026-12-15): form and boundaries

## Q: Which validator?
- Answer: Decided by recommendation, to validate: a standard-library subset validator, because CI
  installs only PyYAML and pytest (`lint-contract` D-1); rejected: `jsonschema`. → DEC-5
## Q: How does this EPIC split with `workflow-contract`?
- Answer: Decided by recommendation, to validate: one schema file each, shared folder and validator,
  first to land creates them; only phase ids and order are read from workflow files. → DEC-6
## Q: Frontmatter check: new or legacy?
- Answer: Decided by recommendation, to validate: moves onto the contract as `agent_frontmatter`, the
  legacy part removed, so one defect gives one finding (`lint-contract` OQ-4). → DEC-7
## Q: What happens to `implementer`'s and `lawyer`'s MCP tools?
- Answer: Decided by recommendation, to validate: none dropped without audit evidence; `ToolSearch`
  required beside any MCP tool. → DEC-8, assumption A-2
## Q: Which agents get `omitClaudeMd`?
- Answer: Decided by recommendation, to validate: the four read-only opponents, whose brief and named
  files are their whole input (`guardrails` §5); not `implementer`, `code-reviewer`, `infra-reviewer`,
  `proposal-writer` (they work to project rules); never a lead or scheduled agent (a main session).
  → DEC-10
## Q: Appetite?
- Answer: Decided by recommendation, to validate: LARGE, because four checks, a core schema and two
  migrations exceed "neighbours touched lightly". → DEC-14

## Round 3 (2026-12-15): what it must prove, invariants, risks

## Q: What must the EPIC prove?
- Answer: Decided by recommendation, to validate: the scenarios of `specs/agent-contract/spec.md` and
  `specs/role-inventory/spec.md` (an agent without a model, an unknown field, a lead spanning its
  workflow, a missing Goal or Stop, MCP tools without `ToolSearch`, `omitClaudeMd` on a lead, a role
  without agent or reason), each a fixture `expect`; the re-scoped leads' rows; the shared feature.
## Q: Which facts must stay true?
- Answer: Decided by recommendation, to validate: INV-1 to INV-5 of `design.md#invariants`.
## Q: What could go wrong around it?
- Answer: Decided by recommendation, to validate: RISK-1 to RISK-7 of `design.md#risks--trade-offs`,
  each mitigated or accepted as written.

## Closing round (step 8), taken at the recommendation

1. Gate gaps: run 1 (`gate-runner`) listed them; folded in, run 2 closed them
   (`../evidence/clarity-gate.md`).
2. Scenario sign-off: skipped (R-0033); the scenarios are the spec deltas' blocks.
3. RISK-1 to RISK-7: accepted with their mitigations.
4. Merge policy: `merge-on: local-gates` (X-8).
5. External libraries: none new (DEC-5); superseded below.

## Plan-attack fold-in (2026-12-15)

`plan-attacker`'s findings, relayed by the lead, folded into the PLAN; Round 2 answers above that
they change are superseded here.

## Q: Which validator? (revisited)
- Answer: the lead's decision, by recommendation: `jsonschema` as a dev and CI dependency, one
  mechanism for both siblings (`workflow-contract` DEC-11, owner approval in its OQ-5); the stdlib
  subset validator is dropped. → DEC-5, DEC-6, todo OQ-7
## Q: Does `ToolSearch` fit `lawyer`?
- Answer: no: it can fetch tools outside his read-only allowlist; `lawyer` is exempt as a safety
  allowlist; the check stays advisory until `scenario-runner` measures the deferral. → DEC-8, DEC-12,
  RISK-8, todo OQ-3
## Q: Who plays `gate-run-2`?
- Answer: the planner, inline; the row keeps general-purpose and `spawn: model` with the reason
  "run inline by the planner". → DEC-9
## Q: Does one scratch run carry `omitClaudeMd`?
- Answer: no: task 4.1 verifies on `plan-attacker`, with the owner's dated approval (X-7); 4.3 and
  4.4 depend on it; RISK-5 medium. → DEC-10, todo OQ-6
## Other findings (plan attack)
- 40-line cap: the merges are named per agent (`design.md#d-9`); lines re-measured after
  `economy-rules`. Feature rows for `epic-planner` and `lawyer` (tasks 2.8, 2.9). Multi-range goals
  are checked range by range, a single phase id passes (`team-lead`'s `apply`) (`design.md#d-5`).
  The double report between 1.3 and 1.4 is accepted. Advisory `due` = the stage's start date,
  written in its hand-over before the first commit.

## Owner answers (2026-12-15)

The owner answered the cross-cutting questions (X-11 to X-19,
`../../economy-rules/inputs/cross-cutting-decisions.md`, "Owner answers"); two apply here.

## Q: Schema format and the `jsonschema` dependency?
- Answer: decided by the owner (X-11, "YAML-written JSON Schema"): `agent.schema.yaml`, validated
  with `jsonschema`, which CI installs; the dependency is approved. → DEC-2 (format), DEC-5, OQ-7
  closed
## Q: May task 4.1 spend on model calls?
- Answer: decided by the owner (X-12, "propose and i will accept/reject (for now no spendings)"):
  no spend for now; 4.1 stays blocked until the owner accepts a lead's spend proposal. → DEC-10,
  OQ-6
