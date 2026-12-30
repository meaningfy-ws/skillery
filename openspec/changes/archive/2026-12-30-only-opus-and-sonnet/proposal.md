# EPIC: One place states the models, and they are Opus and Sonnet

**Parents:** `subagent-dispatch`, `role-inventory` (specs); rule P-0022
**Starts after:** none
**Extends:** `skills/guardrails/assets/role-inventory.json`

## Why

The owner decided on 2026-12-30: "I want to change policy in skillery and on this machine, lets not use fable
anymore, lets use only opus and sonnet." The change showed that models were written in some thirty files, so the
owner added the same day: "we must have a central model usage policy do nto inject meodel specs in any skill, docs,
template, etc". The role inventory was meant to be that place, and copies had grown around it.

## Appetite

SMALL

## Kind

general: a change of defaults, one lint rule and the text that names models.

## Solution outline

`role-inventory.json` states which models are used, where and for what. Text names the role. What a program can read
only in its own file (an agent's `model:`, a script's default) is a copy that `make bundles` writes. A lint rule finds
a model named anywhere else.

## Success measure

A change of a role's model is one edit and two commands. Not allowed: a schema that refuses a name it accepted before.

## Demo

The owner sets the role `builder` to `opus` in the inventory, runs `make bundles` and `make skill-inventory`, and sees
`agents/implementer.md` and the roles page follow; then writes "on Opus" in a skill and sees `make lint` name the line.

## Key decisions

- **DEC-1** The schemas, `MODEL_ALIASES` and `model_rank` keep all four names. Because: other repositories and old sessions use them. So: no breaking change.
- **DEC-2** The existing role inventory is the central place. Because: every role already has its model there. So: no new file; it gains `models` (the allowed ones, with their pinned ids) and `runs` (work that is no role).
- **DEC-3** The second look of `concept-classification` moves to the larger model. Because: it asks a stronger model than the first answer's. So: a run costs more.
- **DEC-4** No other role changes its model. Because: the owner's decision replaces two models and moves no other role.
- **DEC-5** A workflow phase names no model. Because: all fifty repeated the model of their `proponent` role, and no program read them. So: the schema keeps the key as optional, for other repositories.

## No-gos

- No change to history: released changelog entries, archived changes, usage reports, recorded runs.
- No release and no version bump.
- No paid run of `concept-classification` or of an eval.

---

## What Changes

- The role inventory: `planner` on Opus, `explorer` on Sonnet, the new keys `models` and `runs`.
- Skills, workflows, templates, pages and scenarios name the role instead of a model.
- `make bundles` writes the copies a program needs, and its gate refuses a stale one.
- The lint check `model_named_once` replaces `workflow_phase_model` (SK-12).
- Rule P-0022 replaces P-0021.

## Capabilities

### New Capabilities

### Modified Capabilities

- `role-inventory`: the one place that states a model, its two new keys and its copies.
- `subagent-dispatch`: the models of the roles and of a lead, by role.
- `workflow-definitions`: a phase names no model.

## Impact

- `skills/guardrails/`, `tools/bundle_gen/gen.py`, `tools/repo_lint/`, `tools/skill_inventory.py`, nine workflow files, `skills/concept-classification/`, `docs/`, `tests/`, `bundles/`.
