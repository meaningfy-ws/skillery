<!-- STATUS 2026-12-15: SHAPED and PLAN derived (owner away, decisions by recommendation); plan
     attack folded; gate run 1 8.5 fail, run 2 9.0 pass (evidence/clarity-gate.md).
     Seeds: ../archive/2026-12-15-economy-rules/inputs/; Q&A: inputs/qa.md.
     2026-12-16: DEFERRED by owner decision (DEC-15): group C merged into workflow-contract, which
     took the `loads` reach check and the rendered `requires` (re-audit 3.4). The PLAN's 9.0 no
     longer holds: re-plan and re-gate on resume. No task starts until the owner resumes it. -->

# EPIC: dependency-lint — an import linter for skills

**Starts after:** `workflow-contract` archived, and the owner's resume (DEC-15); `skill-types` is
archived (2026-12-16). `orca-binding` also edits `tools/repo_lint/registry.yaml`: the later lander
rebases.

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
4. `requires`, with core first, rendered into each installed manifest (DEC-6; moved to
   `workflow-contract`, DEC-15).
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
- **DEC-15** DEFERRED 2026-12-16 by owner decision: merged into `workflow-contract` (its DEC-18 to
  DEC-22; record `../workflow-contract/inputs/qa.md#round-5-2026-12-16-group-c-merge`).
  - *What moved:* the `loads` half of DEC-2's hard edges, as a reach rule inside
    `workflow_refs_resolve` (SK-4), and DEC-6's rendered `dependencies` (design D-5, INV-3, RISK-1
    to RISK-3, task 3.1, the requirement "Required bundles are rendered into the installed
    manifest" and its four scenarios, the rendering sentence and scenario "Core is rendered
    explicitly" of the `catalogue-governance` delta).
    The defect of re-audit 3.4 is fixed there (its tasks 2.8 and 2.9).
  - *What stays:* the reference graph, the port of `bundle_requirements` to `bundle_graph`,
    `core_independent` and `hard_refs_declared`, the three advisory checks, the anatomy view, DEC-5
    and its two roadmap candidates `reference-sorting` and `phase-coverage`, which wait on this EPIC.
  - *What changes on resume:* `hard_refs_declared` reads `delegates` and `preload` only (`loads` is
    `workflow_refs_resolve`'s, so no edge is reported twice); the graph still carries `loads` edges
    for `phase_coverage` and the view; DEC-4's "due plus 14 days" is superseded by DEC-14 (the
    owner's date); line numbers in `design.md` are re-read; the PLAN is re-derived and re-gated.
  - *What resumes it:* `workflow-contract` archived and the owner's decision to resume.
  - The reason for the deferral: the merge would make one VERY LARGE EPIC (R-0022, R-0021); the
    parts that read the workflow contract or fix the user-visible defect went to the main EPIC.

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
