<!-- STATUS 2026-12-15: SHAPED and PLAN derived (owner away, decisions by recommendation). Plan
     attack and gate run 1 wait for the lead (LARGE, P-0006). Seeds: ../economy-rules/inputs/;
     Q&A: inputs/qa.md. -->

# EPIC: dependency-lint — an import linter for skills

**Starts after:** `skill-types` archived and `workflow-contract` archived. `agent-contract` and
`orca-binding` also edit `tools/repo_lint/registry.yaml`: all start, the second to land rebases.

Golden-thread parents: the handbook's "The deterministic linter" (dependency layer), "Anatomy view
of Skillery", SY-1, SY-4, C1, SK-4, CO-1, BU-2, LI-6, LI-7; audit F-7; re-audit item 3.4
(`../economy-rules/inputs/`). Ids: `../economy-rules/design.md#d-2-the-id-set`.

## Appetite

**LARGE.** A new lint layer of six checks over one reference graph, one legacy check moved onto the
check contract, `requires` rendered into every installed `plugin.json`, and a generated anatomy
view. The migration of the catalogue's references is cut out (DEC-5).

## Why

An installed bundle declares no dependency: `requires` reaches no `plugin.json` (re-audit 3.4), so
installing `meaningfy-building` leaves out `meaningfy-architecture` while its skills tell a session
to load architecture skills. Today's lint sees only the `**Delegates:**` line; 39 skills name
skills of bundles they do not require elsewhere in their text (`inputs/qa.md`, measurements), and
nothing draws the catalogue's shape from the repository.

## Solution outline

Outcome: every hard reference is a declared and rendered dependency; core is the root of an acyclic
bundle graph; the soft and upward references are visible as a work list; the anatomy picture is
generated from the same graph and cannot drift.

1. One reference graph of bundles, skills, agents, workflows and phases, with hard edges
   (Delegates, phase `loads`, agent preloads), soft edges (Related) and mentions (DEC-2).
2. Blocking at once, because the catalogue passes: the graph is acyclic and names real bundles,
   core depends on nothing, every hard edge is declared (DEC-3).
3. Advisory, as a work list: mentions that reach an undeclared bundle, references that point up
   into a methodology, orphan phases and orphan skills (DEC-4, DEC-7, DEC-8).
4. `requires`, with core first, rendered into each installed manifest (DEC-6).
5. The anatomy view generated from the graph on every `make skill-inventory` (DEC-1, DEC-9).

## Key decisions

DEC-1 is the handbook's (2026-12-14); DEC-2 to DEC-11 are by recommendation (owner away,
2026-12-15), to validate; reasoning in `inputs/qa.md`.

- **DEC-1** The anatomy view is generated from the lint graph, Mermaid, no LinkML (handbook).
- **DEC-2** (by recommendation) Hard edges are the `**Delegates:**` line, a phase's `loads` and an
  agent's `skills:`; a `**Related:**` line is soft; any other backticked skill name in `SKILL.md`
  or `references/` (also `<bundle>:<skill>`) is a mention, which SK-4 allows only into its own
  bundle, core or a required bundle. Rejected: all prose hard (no soft form left), a verb heuristic
  (fragile), prose ignored (F-7 stays).
- **DEC-3** (by recommendation) The legacy `bundle_requirements` moves onto the check contract as
  `bundle_graph` (SY-4), `core_independent` (CO-1) and `hard_refs_declared` (BU-2), all blocking
  (`../lint-contract/design.md#decisions` D-7; its OQ-4). Rejected: extending the legacy function.
- **DEC-4** (by recommendation) `skill_mentions_declared` (SK-4), `layer_direction` and
  `phase_coverage` (LI-6) land advisory, owner `epic-planner`, `due` the commit date plus 14 days
  (`../workflow-contract/design.md#open-questions` OQ-2 precedent). Rejected: blocking now.
- **DEC-5** (by recommendation; a logged re-shape of outline item 6) The migration leaves this EPIC:
  the 39 skills' mentions, the two mention cycles, core's outward mentions and the 14 upward edges
  go to `reference-sorting`; the 40 orphan phases and 18 orphan skills to `phase-coverage`. Both
  join the roadmap as candidates. Reason: R-0022 (`inputs/qa.md`, measurements). Rejected: sorting
  here (VERY LARGE).
- **DEC-6** (by recommendation) Rendered form: each non-core `plugin.json` gets `dependencies`:
  `meaningfy-core@meaningfy-skillery`, then its `requires` in file order, same form; core gets none;
  `bundles.yaml` keeps core implicit. Rejected: core in `requires` (two homes), the marketplace
  entry (one home is enough), version ranges (one `VERSION`, tags `vX.Y.Z`).
- **DEC-7** (by recommendation) The layer rule reads hard edges only: a practice, policy or
  template never delegates to a methodology; methodology to methodology is allowed. It cites `SY-4`
  until the owner assigns an id. Rejected: mentions too; forbidding methodology hand-offs.
- **DEC-8** (by recommendation) LI-6 is one check: an orphan phase loads no practice, policy,
  template or external skill; an orphan skill is a practice, policy or template that no default
  phase loads and no agent preloads; a hidden procedure is exempt. Rejected: two checks.
- **DEC-9** (by recommendation) The view is `docs/development/anatomy.md`, written by a generator
  that calls the checks' own graph function, run by `make skill-inventory`; a drift test fails CI.
  Rejected: reading the lint JSON (findings only), a new make target, Graphviz (a tool to install).
- **DEC-10** (by recommendation) External skills (`dependencies.yaml`, workflow-contract DEC-3) sit
  outside the bundle graph and are reported exempt; `EXTERNAL_SKILLS` in `lint.py` is untouched.
- **DEC-11** (by recommendation) The modified living requirement is `catalogue-governance`'s
  "Bundles declare the bundles they require", not `catalogue-model` as the sliced stub said.

## Rabbit-holes

- Sorting references while the checks land: the work list is the output; the sorting is
  `reference-sorting` (DEC-5).
- Deciding what "an example" means for CO-1 in core's prose: `reference-sorting` decides.
- Filling phase `loads` with practices: method work per methodology, `phase-coverage`.

## No-gos

- No skill body, agent or workflow file changes (DEC-5).
- No re-bundling, no new `requires` entry, no new bundle.
- No version constraints in rendered dependencies; no marketplace-entry dependencies.
- No change to `EXTERNAL_SKILLS`, `workflow_refs_resolve` or `skill_type_declared` (siblings').
- No new Python dependency.

---

## What Changes

- `tools/repo_lint/checks/dependencies.py` (graph and six checks), six `registry.yaml` rows and
  fixtures; legacy `bundle_requirements` removed from `lint.py` with its six tests.
- `tools/bundle_gen/gen.py` renders `dependencies`; the nine `bundles/*/.claude-plugin/plugin.json`
  regenerated. Installing a bundle now installs core and its required bundles.
- `tools/repo_lint/anatomy.py`, `docs/development/anatomy.md` (generated), `Makefile`.
- `docs/development/README.md` (register), `governance.md`, `creating-skills.md`, `roadmap.md`,
  `CHANGELOG.md`.

## Capabilities

### New Capabilities

- `skill-dependencies`: hard, soft and mentioned references; the bundle graph; layers; coverage;
  rendered dependencies; the anatomy view.

### Modified Capabilities

- `catalogue-governance`: "Bundles declare the bundles they require" widens hard edges to `loads`
  and preloads and adds the rendered manifest (DEC-11).

## Impact

All bundles: each installed plugin declares its dependencies. Skillery tooling and CI.
