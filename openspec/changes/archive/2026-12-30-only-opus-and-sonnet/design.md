> Derives from: `only-opus-and-sonnet` (`proposal.md`)

## Records touched

`openspec/specs/role-inventory/spec.md`, `openspec/specs/subagent-dispatch/spec.md` and `openspec/specs/workflow-definitions/spec.md` (modified). `openspec/specs/distribution/spec.md`: the four accepted aliases (read, unchanged).

## Decisions

### D-1 `models` and `runs` in the role inventory
`models` maps each allowed alias to its pinned id; `runs` maps work that is no role to an alias (DEC-2). `role_inventory` refuses a role or a run on another model. Because: what the schemas accept and what the catalogue chooses are two facts. So: the allowed list is data, not code.

### D-2 A default changes new runs only
A run of `concept-classification` records its models, and a resume reads them from the record. So: a run started on the old defaults ends on them, and its answers, kept per model name, stay valid.

### D-3 Text names the role
A hand-over note, a brief or a page says "the model of role `lead`". Because: a reader or an agent can look it up in one file. So: `guardrails` §5 keeps the choice by the task's shape, as the nearest role.

### D-4 Copies are written, never typed
`MODEL_PINS` in `tools/bundle_gen/gen.py` lists the files that carry a copy, with the pattern of its line; `make bundles` writes them and each agent's `model:`, as it does `QUALITY_VERSION`. Because: Claude Code reads the model only from the agent's file, and an installed script cannot rely on another bundle. So: the gate names a stale copy and the inventory.

### D-5 `model_named_once` replaces `workflow_phase_model`
It reads `skills/`, `agents/`, `docs/modules/` and `.github/workflows/`, leaves out the copies of D-4, and lists each exempt file with its reason. So: the number of checks stays the same (SK-12).

## Risks / Trade-offs

- RISK-1 An eval record made before 2026-12-30 ran on another model: a new run must not be compared with it; `tests/evals/README.md` says so.
- RISK-2 The check matches words: a text that uses a model's name in another sense is reported. Accepted: none does today.

## Open Questions

None.
