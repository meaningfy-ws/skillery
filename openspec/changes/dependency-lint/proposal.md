<!-- STATUS 2026-12-15: SLICED, not shaped (roadmap: docs/development/roadmap.md). Shape it in a
     fresh session from "Open for shaping". Seeds: ../economy-rules/inputs/. -->

# EPIC: dependency-lint — an import linter for skills

**Starts after:** `skill-types` archived and `workflow-contract` archived

Golden-thread parents: the handbook's "The deterministic linter" (dependency layer), "Anatomy view"
and SY-4, BU-2, CO-1, LI-6; audit F-7 (`../economy-rules/inputs/seeds/`).

## Appetite

**LARGE** (provisional). A new lint layer, `requires` rendered into the installed plugins, and the
references of about 39 skills sorted into hard and soft, with two bundle cycles broken.

## Why

39 skills name skills of bundles they do not require, and two pairs of bundles name each other
(building and architecture, sales and consulting); `requires` is not rendered into any installed
`plugin.json`, so an install can miss a skill a session will try to load. Core is implicit.

## Solution outline

Outcome: every hard reference is a declared, rendered dependency; the bundle graph is acyclic with
core at its root; layers point only down; and the anatomy picture is generated from the same run.

1. Extract references: skill names in prose and links, workflow `loads`, agent preloads, *Boundary*.
2. Hard against soft: a *Related* mention is soft and never loaded; a hard one must be in `requires`.
3. Render `requires` into each `plugin.json`; declare core explicitly.
4. Rules: no cycle, core depends on nothing, a practice, policy or template never points up into a
   methodology; orphan phases and orphan skills flagged (LI-6).
5. The anatomy view (bundles, workflows and phases, one phase's loads) generated from the lint's
   JSON on every run.
6. Break the two cycles and sort the 39 skills' references.

## Key decisions

- **DEC-1** The anatomy view is generated from the lint graph, Mermaid or Graphviz, no LinkML
  (handbook, 2026-12-14).

## Rabbit-holes

- Moving content between bundles to break a cycle: prefer softening a mention to *Related*.

## No-gos

- No re-bundling of skills beyond what a cycle forces.
- No change to skill bodies other than reference wording.

## Open for shaping

- What the Claude Code plugin manifest does with a dependency field today (a spike before relying on
  rendered `requires`).
- How each cycle breaks: soften, move a skill, or declare one direction.
- Where the generated view lives and whether CI fails on drift.

---

## What Changes

- `tools/repo_lint/` dependency layer; `tools/bundle_gen/` renders `requires`; `bundles.yaml`;
  reference wording in about 39 skills; a generated anatomy file.

## Capabilities

### New Capabilities

- `skill-dependencies`: hard and soft references, rendered requires, layer and cycle rules.

### Modified Capabilities

- `catalogue-model` (bundle requires).

## Impact

All bundles; installs gain declared dependencies.
