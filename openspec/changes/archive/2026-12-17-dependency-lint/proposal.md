# EPIC: dependency-lint — an import linter for skills

**Dropped:** 2026-12-17 by owner decision (skillery development halted). Archived unbuilt, no spec delta merged; its `loads` reach check shipped in `workflow-contract`. `reference-sorting` and `phase-coverage` are dropped with it.

**Parked:** 2026-12-16. Merged into [`workflow-contract`](../archive/2026-12-16-workflow-contract/proposal.md) by the owner (`workflow-contract` DEC-18 to DEC-23; here DEC-15), which took the `loads` reach check and the rendered `requires` (re-audit 3.4). Resumes when `workflow-contract` is archived and the owner resumes it: re-derive the PLAN and re-gate (the gated PLAN, 9.0, is at `1ab93eaf`; `evidence/decisions-log.md`).

**Parents:** the handbook's "The deterministic linter" (dependency layer) and "Anatomy view of Skillery"; SY-1, SY-4, C1, SK-4, CO-1, BU-2, LI-6, LI-7 (`economy-rules` D-2); audit F-7; re-audit item 3.4.

**Starts after:** `workflow-contract` archived, and the owner's resume (DEC-15); `skill-types` is
archived (2026-12-16). A sibling that also edits `tools/repo_lint/registry.yaml` then: the later
lander rebases.

## Why

An installed bundle declares no dependency: `requires` reaches no `plugin.json` (re-audit 3.4), so
installing `meaningfy-building` leaves out `meaningfy-architecture` while its skills tell a session
to load architecture skills. Today's lint sees only the `**Delegates:**` line; 39 skills name
skills of bundles they do not require elsewhere in their text (`inputs/qa.md`, measurements), and
nothing draws the catalogue's shape from the repository.

## Appetite

**LARGE.** A new lint layer of six checks over one reference graph, one legacy check moved onto the
check contract, `requires` rendered into every installed `plugin.json`, and a generated anatomy
view. The migration of the catalogue's references is cut out (DEC-5). Since DEC-15 the rendering
lives in `workflow-contract`.

## Open

- [ ] T-1 On resume, re-derive and re-gate the PLAN (at `1ab93eaf`): task 1.4 drops the `loads`
  kind (`workflow_refs_resolve` owns it), task 3.1 stays moved to `workflow-contract` tasks 2.8 and
  2.9, 3.4 drops the CHANGELOG install line, 3.5 reads `openspec/roadmap.yaml` (the roadmap page is
  generated), the design's line numbers are re-read (`lint.py` `CORE_BUNDLE` is l.272,
  `bundle_requirements` l.580 on 2026-12-16), the spec deltas are re-read against
  `workflow-contract`'s archived specs.
- [ ] T-2 The owner decides when to resume; `reference-sorting` and `phase-coverage` wait on this
  EPIC (the lead keeps them in the roadmap's deferred group).
- [ ] T-3 The owner validates DEC-2 to DEC-14 and signs off the scenarios, including the two
  @manual ones.
- [ ] T-4 Open questions: the owner's `due` dates for the three advisory rows, at the stage-2 merge
  (DEC-14); an id for the layer rule (DEC-13); three copies of `CORE_BUNDLE` (`gen.py`, `lint.py`,
  `skill_inventory.py`), one later direct fix points the two older ones at `bundle_gen.CORE_BUNDLE`.
  The install-change approval and its desktop check moved with the rendering (`workflow-contract`
  OQ-5).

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
4. `requires`, with core first, rendered into each installed manifest (DEC-6; moved to
   `workflow-contract`, DEC-15).
5. The anatomy view generated from the graph on every `make skill-inventory` (DEC-1, DEC-9).

## Key decisions

DEC-1 is the handbook's; DEC-2 to DEC-14 are to validate (reasoning in `inputs/qa.md`).

- **DEC-1** The anatomy view is generated from the lint graph, Mermaid, no LinkML (handbook).
- **DEC-2** Hard edges are the `**Delegates:**` line, a phase's `loads` and an agent's `skills:`; a
  `**Related:**` line is soft; any other backticked skill name in `SKILL.md` or `references/` (also
  `<bundle>:<skill>`) is a mention, which SK-4 allows only into its own bundle, core or a required
  bundle. Not: all prose hard (no soft form left), a verb heuristic (fragile), prose ignored (F-7
  stays).
- **DEC-3** The legacy `bundle_requirements` moves onto the check contract as `bundle_graph`
  (SY-4), `core_independent` (CO-1) and `hard_refs_declared` (BU-2), all blocking
  (`lint-contract` D-7; its OQ-4). Not: extending the legacy function.
- **DEC-4** `skill_mentions_declared` (SK-4), `layer_direction` and `phase_coverage` (LI-6) land
  advisory, owner `epic-planner`, `due` the owner's date (DEC-14). Not: blocking now; `due` the
  commit date plus 14 days (`workflow-contract` OQ-2 precedent).
- **DEC-5** The migration leaves this EPIC: the 39 skills' mentions, the two mention cycles, core's
  outward mentions and the 14 upward edges go to `reference-sorting`; the 40 orphan phases and 18
  orphan skills to `phase-coverage`. Both join the roadmap as candidates. Because: R-0022
  (`inputs/qa.md`, measurements). Not: sorting here (VERY LARGE).
- **DEC-6** Rendered form: each non-core `plugin.json` gets `dependencies`:
  `meaningfy-core@meaningfy-skillery`, then its `requires` in file order, same form; core gets none;
  `bundles.yaml` keeps core implicit. Not: core in `requires` (two homes), the marketplace entry
  (one home is enough), version ranges (one `VERSION`, tags `vX.Y.Z`).
- **DEC-7** The layer rule reads hard edges only: a practice, policy or template never delegates to
  a methodology; methodology to methodology is allowed. It cites `SY-4` until the owner assigns an
  id. Not: mentions too; forbidding methodology hand-offs.
- **DEC-8** LI-6 is one check: an orphan phase loads no practice, policy, template or external
  skill; an orphan skill is a practice, policy or template that no default phase loads and no agent
  preloads; a hidden procedure is exempt. Not: two checks.
- **DEC-9** The view is `docs/development/anatomy.md`, written by a generator that calls the checks'
  own graph function, run by `make skill-inventory`; a drift test fails CI. Not: reading the lint
  JSON (findings only), a new make target, Graphviz (a tool to install).
- **DEC-10** External skills (`dependencies.yaml`, `workflow-contract` DEC-3) sit outside the bundle
  graph and are reported exempt; `EXTERNAL_SKILLS` in `lint.py` is untouched.
- **DEC-11** The modified living requirement is `catalogue-governance`'s "Bundles declare the
  bundles they require", not `catalogue-model` as the sliced stub said.
- **DEC-12** Spec deltas are written inline at LARGE: the lead forbade subagents in the session
  that derived the PLAN (precedent `workflow-contract` D-10).
- **DEC-13** `layer_direction` cites `SY-4` beside `bundle_graph`: the catalogue has no layer id
  (DEC-7); the owner may assign one (T-4).
- **DEC-14** Advisory `due` is set by the owner at the stage-2 merge; promotion to blocking belongs
  to the later EPICs `reference-sorting` and `phase-coverage`, named in each row's `owner`.
- **DEC-15** (owner, 2026-12-16) Deferred: merged into `workflow-contract`
  (`workflow-contract` DEC-18 to `workflow-contract` DEC-22, its Q&A round 5). It took the `loads` half of DEC-2's hard edges, as a reach
  rule inside `workflow_refs_resolve` (SK-4), and DEC-6's rendered `dependencies`, the fix for
  re-audit 3.4 (its tasks 2.8 and 2.9). The reference graph, the three blocking and three advisory
  checks, the anatomy view and DEC-5 stay here; `reference-sorting` and `phase-coverage` wait on
  this EPIC. On resume `hard_refs_declared` reads `delegates` and `preload` only, so no edge is
  reported twice; the graph keeps `loads` edges for `phase_coverage` and the view. Because: merged
  whole it would be one VERY LARGE EPIC (R-0022, R-0021). Not: absorbing it whole.

## Rabbit-holes

- Sorting references while the checks land: the work list is the output; the sorting is
  `reference-sorting` (DEC-5).
- Deciding what "an example" means for CO-1 in core's prose: `reference-sorting` decides.
- Filling phase `loads` with practices: method work per methodology, `phase-coverage`.

## No-gos

- No skill body, agent or workflow file changes (DEC-5).
- No re-bundling, no new `requires` entry, no new bundle.
- No version constraints in rendered dependencies; no marketplace-entry dependencies.
- No change to `EXTERNAL_SKILLS`, `workflow_refs_resolve` (which owns the `loads` reach since
  DEC-15) or `skill_type_declared` (siblings').
- No rendering of `dependencies` (moved to `workflow-contract`, DEC-15).
- No new Python dependency.

---

## What Changes

- `tools/repo_lint/checks/dependencies.py` (graph and six checks), six `registry.yaml` rows and
  fixtures; legacy `bundle_requirements` removed from `lint.py` with its six tests.
- ~~`tools/bundle_gen/gen.py` renders `dependencies`~~: moved to `workflow-contract` (DEC-15).
- `tools/repo_lint/anatomy.py`, `docs/development/anatomy.md` (generated), `Makefile`.
- `docs/development/README.md` (register), `governance.md`, `creating-skills.md`, `roadmap.md`,
  `CHANGELOG.md`.

## Capabilities

### New Capabilities

- `skill-dependencies`: hard, soft and mentioned references; the bundle graph; layers; coverage;
  the anatomy view (rendered dependencies moved to `workflow-contract`, DEC-15).

### Modified Capabilities

- `catalogue-governance`: "Bundles declare the bundles they require" widens hard edges to `loads`
  and preloads (DEC-11); the rendered manifest is `workflow-contract`'s own requirement (DEC-15).

## Impact

Skillery tooling and CI (the install change moved to `workflow-contract`, DEC-15).
