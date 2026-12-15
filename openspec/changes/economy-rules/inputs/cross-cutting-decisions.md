# Cross-cutting decisions for the eight MVP EPICs (2026-12-15)

Secondary input, never groomed. The owner was away and said: "ask me nothing, just execute"; "I trust
your reasoning and your decisions". Under R1 and R-0027, every question below was decided by the
lead's recommendation, so that eight EPICs could be shaped and planned in parallel without
contradicting each other. Every EPIC cites these as `X-n` and does not re-decide them. Each line is
for the owner to validate; a change to one is a logged re-shape of the EPICs that cite it.

| Id | Decision | Reason | Rejected |
|---|---|---|---|
| X-1 | The requirement catalogue (meta principle rules, R1, R2, the four skill types, SK, BU, CO, SY, C, LI ids) is one data file in core: `skills/guardrails/assets/requirements.yaml`. Text of R1, R2 and the meta principle lives in `guardrails` `SKILL.md`; the data file holds ids, one-line statements, level and enforcement. | CO-2 wants them in core; `guardrails` already holds the catalogue's data files (`session-thresholds.json`, `role-inventory.json`) and SY-5 puts the rules there; a data file in `assets/` costs nothing at load. | Repository root beside `facets.yaml` (not in core, not installed); a new core skill (a boundary move for one file). |
| X-2 | The workflow schema and the agent schema are JSON Schema files in core: `skills/guardrails/assets/schemas/workflow.schema.json` and `agent.schema.json`. Navigator and the lint validate against them; navigator's TypeScript type follows the schema and a test pins the two together. | SY-2 and CO-2 (defined once, in core); one schema, three readers (prose, navigator, Orca). | The TypeScript type as the source (lives in the navigator bundle); two schemas. |
| X-3 | Requirement ids keep the handbook's names: `SK-1`..`SK-11`, `BU-n`, `CO-1`..`CO-6`, `SY-1`..`SY-6`, `C1`..`C6`, `LI-1`..`LI-10`, `R1`, `R2`; the meta principle's four rules are `MP-1`..`MP-4`. Where the handbook names a requirement without an id (the "common to every skill" list), `economy-rules` assigns the next free id of its family and records it. | The audit and the handbook already cite these ids. | A new numbering. |
| X-4 | Every new check follows `lint-contract`'s check contract: a registry entry with id, requirement id, level, and for advisory an owner and a date; a passing and a failing fixture; JSON output. EPICs after `lint-contract` cite its design for the form. A new check lands **advisory** first and becomes blocking in the same EPIC only when the migration of that EPIC makes the whole catalogue pass it. | LI-3, LI-4, LI-5; the catalogue must stay green between EPICs. | Blocking from the first commit (red `develop` until migration ends). |
| X-5 | The four skill types are added to `facets.yaml` as the facet `type` in `skill-types`, which also retires `invocation` and `posture`; `economy-rules` only defines the types in `requirements.yaml`. | One owner per step; `skill-types` migrates the 59 skills. | Retiring the old facets in `economy-rules`. |
| X-6 | Model per role follows the handbook: Opus for shaping and hard calls, Sonnet for build, review, attack and gate, Haiku for mechanical work; skills and agents name models and never a token or money budget. | Handbook decision of 2026-12-14. | Budgets. |
| X-7 | No model spend is planned without approval: a task that runs scenarios or evals is gated on the owner's dated approval of an estimate, recorded in the change; no eval runs in CI on push, PR or release (keeps `evaluate-catalogue`'s no-go). | Owner consent for spend; the handbook's "affected scenarios on each PR" stays a later decision. | Evals in CI now. |
| X-8 | Delivery defaults: the repository's merge policy (`merge-on: local-gates`), one session per stage, Gherkin under `tests/features/` for behavioural agent changes, `make validate` and `make validate-spine` green on every stage. | The repository's method as it stands. | — |
| X-9 | Orca: the spike runs on the developer's machine; the Remote Orca Server machine, Codex as a builder engine and any outward notification channel stay the owner's later decisions and are out of the PLAN (`orca-binding` records them as open). | They cost money, run outside the repository or send messages out: the owner's, under R1. | Choosing a machine or engine now. |
| X-10 | Navigator reads the new workflow fields but its phase detection, plan drift and gates are not reworked in this initiative. | Navigator is ~1.1 MB of tested TypeScript; scope stays on the contract. | A navigator rework. |

## Owner answers, 2026-12-15 (after the night run)

The owner reviewed the result and answered in session. These are the owner's decisions, not the
lead's; where one changes an `X-n` above, the row says so and the citing EPICs are re-shaped.

| Id | Decision | Owner's words | Changes |
|---|---|---|---|
| X-11 | The schemas are JSON Schema written in YAML: `skills/guardrails/assets/schemas/workflow.schema.yaml` and `agent.schema.yaml`, validated with the `jsonschema` package, which CI installs. | "YAML-written JSON Schema" | X-2 (file format); `workflow-contract`, `agent-contract`; the `jsonschema` dependency is approved. |
| X-12 | No model spend for now. The lead proposes a spend; the owner accepts or rejects it. Every task gated on an approval row stays blocked. | "propose and i will accept/reject (for now no spendings)" | X-7 (no spend at all until a proposal is accepted). |
| X-13 | The lead proposes the requirement set (SK, BU and the rest) for the owner to accept or reject; entries are marked "proposed by the lead" instead of "inferred". | "you propose a recruitment rule set" (read as the requirement set; to confirm) | `economy-rules` D-1. |
| X-14 | Orca runs locally; a server deployment is a later EPIC. | "for now we use Orca locally, as a local setup, we will deploy it to a server later" | Confirms X-9. |
| X-15 | `dependency-lint` is built as planned and evolves afterwards. | "dependency lint will evolve, we need to build it first" | none |
| X-16 | An initiative of several EPICs is shaped and planned together in one shared branch, then each EPIC is built from start to finish in its own branch and worktree, in parallel. Through the EPIC `initiative-flow`. | "it is better to do shaping and planning in one common branch, and then execution in dedicated parallel branches" | X-8 (branch per EPIC). |
| X-17 | What the next session or agent needs lives in a file on the branch (the change's `handover.md`, `tasks.md`, `inputs/`, `evidence/`, and the roadmap file); commits and PRs trace and point, never replace it. Proposed by the lead; through `initiative-flow`. | "we need to know what mechanism we use to leave notes between sessions and agents" | none |
| X-18 | The roadmap is a formal structure (`openspec/roadmap.yaml`) from which the status page, the roadmap, a Gantt-style view and the dependency view are generated; where each EPIC stands is derived from its change folder. Through the EPIC `roadmap-spine`. | "that roadmap shall be a formal structure ... from which we generate those status pages and roadmap, with gantt style view" | The earlier "proposals plus thin view"; `docs/development/roadmap.md` becomes generated. |
| X-19 | X-12, X-16 and X-18 are method, so they are written into the owning skills, not stored as rulebook rules. | "all three rules must be in fact baked into the skillery skills" | none |
