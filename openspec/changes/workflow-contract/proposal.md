<!-- STATUS 2026-12-15: SLICED, not shaped (roadmap: docs/development/roadmap.md). Shape it in a
     fresh session from "Open for shaping". Seeds: ../economy-rules/inputs/. -->

# EPIC: workflow-contract — one session, one phase, one stated goal

**Starts after:** `lint-contract` archived

Shares `tools/repo_lint/` with `skill-types` and `agent-contract`: all start, later ones rebase.

Golden-thread parents: the handbook's "Iteration contract", "Where workflows live" and "What each
type adds" (SK-5, SK-6, SK-7, SY-2, CO-2, C2), audit F-2, F-10, F-12 and re-audit item 2.10
(`../economy-rules/inputs/`); the archived `workflow-engine` and `stage-sessions`.

## Appetite

**LARGE** (provisional). A schema moves from navigator to core and gains fields; the 9 workflow files
migrate; navigator reads the new fields; the lint requires them.

## Why

The workflow file is the one contract three readers should share: the skill's prose explains it,
navigator enforces it inside a session, Orca sequences it across sessions. Today no phase names its
goal, what it loads, its opponent or what starts the next session, so a short session cannot know
what to read or when it is done, R2 is checked only in prose, and `orca-binding` has nothing to read.
The schema is a TypeScript type inside the navigator bundle, while CO-2 wants it defined once in core.

## Solution outline

Outcome: every phase of every workflow states goal, loads, done condition, proponent, opponent,
model and next trigger; a session reads only what its phase loads and closes cleanly at its done
condition.

1. The workflow schema as one JSON Schema in core; navigator validates against it.
2. Per phase: `goal`, `loads`, done condition (today's *succeeds*), proponent, `opponent`, model,
   `next` (trigger and goal); per workflow a decision policy (R1: what is decided by recommendation,
   what escalates).
3. The 9 workflow files migrate; the identical LARGE, VERY LARGE and HUGE review entries collapse.
4. Navigator: at a phase's done condition it checks the hand-over is written and committed and offers
   the next session from `next`.
5. Lint: the fields are required (one check per requirement, `lint-contract`).

## Key decisions

- **DEC-1** One phase per session is the default unit; a delivery stage is one session inside
  `apply` (handbook, iteration contract; `stage-sessions` DEC-1).

## Rabbit-holes

- Navigator rework: only the schema source, the new fields and the session close change.
- Filling opponents that do not exist yet: a phase may name a human or `none-yet` with a tracking
  entry; `commercial-opponents` and `design-opponents` fill them later.

## No-gos

- No Orca trigger here (`orca-binding`).
- No new methodology (consulting, vault) here.

## Open for shaping

- The schema's home in core (which skill's `assets/`), and how navigator, a separate bundle, reads
  it (copy at `make bundles`, or a declared dependency on core).
- What `loads` names: skills only, or reference files and cards too.
- The `next` trigger vocabulary (developer, merge, CI event, schedule, webhook).
- Whether `opponent` names an agent, a role token of `role-inventory.json`, or a person.
- Repository overrides (`docs/navigator/*.workflow.json`): must they carry the new fields?

---

## What Changes

- A workflow JSON Schema in core; `mods/navigator/lib/workflow.ts` reads it.
- The 9 `skills/*/assets/workflows/*.workflow.json`; navigator session close; lint checks.
- **BREAKING** for repository overrides that lack required fields, unless defaults apply.

## Capabilities

### New Capabilities

None expected.

### Modified Capabilities

- `workflow-definitions`: phase fields, schema home, decision policy.
- `session-navigation`: close at the done condition, offer the next session.

## Impact

Core, navigator and every bundle that owns a workflow (building, architecture, legal, devops, sales,
core).
