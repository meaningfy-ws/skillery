> DEFERRED 2026-12-16 ([DEC-15](proposal.md#key-decisions)): D-5, INV-3, RISK-1 to RISK-3 and
> OQ-3 moved to `../workflow-contract/design.md` (D-15, INV-6, RISK-7 to RISK-9, OQ-5); they stay
> here as the gated text of 2026-12-15 and are not delivered here. Re-derive on resume.
>
> Derives from: EPIC `dependency-lint` ([DEC-1..11](proposal.md#key-decisions)); X-n are rows of
> `../economy-rules/inputs/cross-cutting-decisions.md`; ids SY-4, CO-1, BU-2, SK-4, LI-6 are
> `../economy-rules/design.md#d-2-the-id-set`.

## Context

At HEAD (2026-12-15) the only dependency check is legacy `bundle_requirements`
(`tools/repo_lint/lint.py` l.632-681, blocking): unknown required bundle, core listed, core
requiring, cycles, and `**Delegates:**` edges parsed by `tools/skill_inventory.py` `_depends_on`. It
passes. No `plugin.json` declares a dependency; Claude Code has a `dependencies` field that installs
missing plugins (`inputs/qa.md`, docs fetched 2026-12-15). Measured: 39 skills with undeclared
mentions (0 on Delegates lines), 14 upward Delegates edges, 40 of 50 phases and 18 skills orphaned
(proxy; `inputs/qa.md#measurements-at-head-2026-12-15-scratch-script-indicative`).
Assumed landed (A-1): `lint-contract` (`../lint-contract/design.md#the-check-contract`),
`skill-types` (`metadata.type`, `../skill-types/design.md#d-4-skill_type_declared-dec-8-sk-1`) and
`workflow-contract` (`loads` in the 9 default files,
`../workflow-contract/design.md#decisions`, bullet D-6 "Migration rules", which has no anchor). GitNexus (index 64 commits behind, indicative): lines per task in `tasks.md`.

**Succeeds when:** the three blocking checks pass on the catalogue, the three advisory checks list
the work, 8 manifests declare their dependencies, and the view is fresh; `make validate` and
`make validate-spine` green on every stage (X-8). **Fails when:** a hard edge escapes the checks, a
manifest disagrees with `bundles.yaml`, or the view drifts unnoticed.

## Goals / Non-Goals

Goals: the five outcomes of the EPIC's outline in three stages. Non-goals: the EPIC's no-gos; the
reference migration (DEC-5); `loads` resolution (`workflow_refs_resolve`'s).

## Decisions

### D-1 The reference graph (DEC-2, DEC-10)
`tools/repo_lint/checks/dependencies.py`, `reference_graph(repo) -> Graph`, read-only on the tree.
`Graph`: `bundle_of` (skill and agent → bundle, from `bundle_gen.load`), `requires`, `type_of`
(skill → `metadata.type` or `None`), `hidden` (skills with `disable-model-invocation: true`),
`externals` (each `dependencies.yaml` entry's `skills:` names and the `name` of `kind: skill`
entries), `edges`: sorted tuples `(src, dst, kind, file, line)`, kind one of `delegates`, `loads`,
`preload`, `related`, `mention`; `phases`: `(workflow file, phase id, loads)`.
Extraction: `delegates` and `related` as the legacy check reads them: the first span of
`skill_inventory._DELEGATES` (not `lint._DELEGATES`, another regex) and of `skill_inventory._RELATED`,
in `SKILL.md` only, line from `match.start()`; `mention`: every other `skill_inventory._BACKTICKED`
name, and every match of a new `_QUALIFIED` = `` `([a-z0-9-]+):([a-z0-9][a-z0-9-]*)` `` whose first
group is a catalogue bundle, in `SKILL.md` and `references/**/*.md`, naming a catalogue skill other
than the source; `loads`: each entry of a phase of a default file
(`skills/<skill>/assets/workflows/*.workflow.json`; overrides are not read), `<skill>/<path>` reduced
to `<skill>`, source the owning skill; `preload`: each `skills:` entry of `agents/*.md`. Unknown names produce no edge (`workflow_refs_resolve`, `agent_conformance`
own them); an external name produces no edge and goes to each check's `exempt`. Invalid
`bundles.yaml` gives an empty graph and every check one exempt (`bundles.yaml`, `invalid:
bundle_gates reports it`).

### D-2 The six checks (DEC-3, DEC-4, DEC-7, DEC-8)
Each `(repo) -> CheckResult` in `dependencies.py`, a `registry.yaml` row, a fixture
`tests/lint_fixtures/<id>.yaml` (`../lint-contract/design.md#the-check-contract`). "Cross" means
`dst`'s bundle is neither `src`'s nor core and not in `requires[src's bundle]`.

| Id | Req | Level | Finding (message; fix) |
|---|---|---|---|
| `bundle_graph` | SY-4 | blocking | unknown required bundle; core listed; cycle `a -> b -> a` (file `bundles.yaml`; fix: remove the entry or reword the hand-off as Related) |
| `core_independent` | CO-1 | blocking | core `requires` not empty; a core hard edge into another bundle (fix: reword as Related) |
| `hard_refs_declared` | BU-2 | blocking | a cross hard edge from a non-core source (core sources: `core_independent` only), naming kind, file, line or phase (fix: add `requires` or reword as Related) |
| `skill_mentions_declared` | SK-4 (shared with `workflow_refs_resolve`, noted in both rows) | advisory | a cross mention, any source bundle (fix: move to the Related line, or require the bundle) |
| `layer_direction` | SY-4 | advisory | `delegates` edge, `src` typed practice, policy or template and `type_of[dst]` methodology |
| `phase_coverage` | LI-6 | advisory | orphan phase; orphan skill (D-4) |

Advisory rows (DEC-14): `owner` names the EPIC that promotes the check (`reference-sorting` for
`skill_mentions_declared` and `layer_direction`, `phase-coverage` for `phase_coverage`); `due` is
the owner's date, written at the stage-2 merge, never invented. Untyped
skills are exempt in `layer_direction` and `phase_coverage`, reason `untyped: skill_type_declared
reports it`. A mention from a core skill into another bundle is `skill_mentions_declared`'s, message ending
"core requires nothing".

### D-3 Legacy retired (DEC-3)
Task 1.5 deletes `bundle_requirements` and its `ALL_CHECKS` entry; the subset ratchet allows a
removal (`../lint-contract/design.md#decisions` D-7); task 1.6 updates the two docs naming it. Its six tests in
`tests/test_repo_lint_negative.py` (l.950-980) become `expect` entries of the three blocking
fixtures, one per case. `wip_isolation` keeps calling `_depends_on`.

### D-4 Coverage rule (DEC-8)
Orphan phase: a default phase none of whose `loads` reduces to a skill typed practice, policy or
template, or to an external. Orphan skill: a skill typed practice, policy or template, not hidden,
named by no default phase's `loads` and no agent's `skills:`. Hidden: exempt, reason `hidden:
started by the owner`.

### D-5 Rendered dependencies (DEC-6)
`bundle_gen.plugin_manifests`: for each bundle other than `CORE_BUNDLE`, the list is
`[f"{CORE_BUNDLE}@{doc['name']}"]` (only when `bundles.yaml` has a bundle of that name) plus
`[f"{r}@{doc['name']}" for r in requires if r in bundles]` (an unknown name is skipped;
`bundle_graph` reports it); written as `manifest["dependencies"]` after `author`
when not empty, so the gate's byte comparison covers it and a fixture tree without core or
`requires` keeps today's manifest (`tests/test_bundle_gen.py` `test_plugin_manifests` unchanged).
`gen.py` gains `CORE_BUNDLE = "meaningfy-core"` (importing `skill_inventory` would be a cycle: it
imports `bundle_gen`); the copies in `lint.py` l.324 and `skill_inventory.py` l.57 stay (OQ-4).
Task 3.1 runs the @manual scenario "claude plugin validate accepts `dependencies`"
(`specs/skill-dependencies/spec.md`; 9 bundles, local CLI 2.1.347, CI has no `claude`).

### D-6 Anatomy (DEC-1, DEC-9)
`tools/repo_lint/anatomy.py`: `render(repo) -> str` from `reference_graph`, `main()` writes
`docs/development/anatomy.md`. Content: a generated-file banner naming the command; `## Bundles`,
one Mermaid `flowchart LR`, one node per bundle, an edge per `requires` and a dashed edge to core from
each other bundle; `## <bundle>` per bundle with workflows or agents: a `flowchart TB` with workflow
→ phase (file order) → each loaded skill, and agent → each preload. Node ids escaped
(`[a-z0-9_]`), labels quoted, everything sorted except phase order, no date. The `skill-inventory`
target runs it after `tools.skill_inventory`. `tests/test_anatomy.py`: render cases on a fixture
tree, and a drift case comparing the committed file to `render(repo)`, failing with `stale — run make
skill-inventory`. Register row in `docs/development/README.md` §8.

### D-7 Plan deviations
- **DEC-12** Spec deltas written inline at LARGE: the lead forbade subagents in this session
  (precedent `../workflow-contract/design.md#decisions` D-10).
- **DEC-13** `layer_direction` cites `SY-4` beside `bundle_graph` (LI-5 strain): the catalogue
  has no layer id (DEC-7); the owner may assign one (OQ-2).
- **DEC-14** (lead decision) Advisory `due` is set by the owner at the stage-2 merge; promotion to
  blocking belongs to the later EPICs `reference-sorting` and `phase-coverage` (the lead adds them
  to `docs/development/roadmap.md`), named in each row's `owner`.

## Algorithm / approach

`contract.run` → registry rows → each check calls `graph_for(repo)`, a memo keyed on the resolved
path and a hash of the sorted `(path, mtime_ns, size)` of every input file, so a rewritten tree at
the same path gets a new graph (case in `tests/test_reference_graph.py`) → filter → findings.
`make bundles` → `plugin_manifests` → manifests. `make skill-inventory` → `anatomy.main`.

**Example 1, a hard edge (D-2).** A fixture's `sales.workflow.json` phase `offer` loads
`cosmic-python` (building); sales requires consulting only. `hard_refs_declared`: `BU-2
skills/sales-operations/assets/workflows/sales.workflow.json: phase 'offer' loads 'cosmic-python'
(meaningfy-building), not required by meaningfy-sales — fix: add meaningfy-building to requires, or
drop the load`.

**Example 2, a mention (D-1, D-2).** `skills/architecture/SKILL.md` names `` `cosmic-python` `` in
its body: an advisory `SK-4` note, line given; on its Related line the same name gives nothing.
`` `meaningfy-building:cosmic-python` `` in a reference file gives the same note.

**Example 3, the rendering (D-5).** `meaningfy-devops` (requires consulting):
`"dependencies": ["meaningfy-core@meaningfy-skillery", "meaningfy-consulting@meaningfy-skillery"]`.
`meaningfy-navigator`: core only. `meaningfy-core`: no key.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Reword skills to clear notes | Leave them to `reference-sorting` | DEC-5, no-go |
| Add `requires` to silence a note | Soften the mention later | Hides a cycle (living rule) |
| Re-parse Delegates with a new regex | Use `skill_inventory`'s | One reading (D-1) |
| Read `.gates/lint.json` for the view | Call `reference_graph` | DEC-9 |
| Add a version range | Bare `name@marketplace` | DEC-6 |
| Resolve unknown names here | Leave them to their owners | No duplicate check (no-go) |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | Every cross-bundle hard edge points into core or a required bundle, and core has no outward hard edge | building delegates to architecture; sales loads `cosmic-python` | create: Delegates line, `loads` entry or preload added; update: an entry renamed to another bundle's skill; replace: skill moved between bundles in `bundles.yaml`; delete: a `requires` entry removed; bulk: a workflow migration adds many `loads`; internal: extractor change drops a kind | create, update, replace, delete all end as an undeclared cross edge in the tree: the one fail tree of `hard_refs_declared.yaml` and of `core_independent.yaml` plants one defect per hard kind, one `expect` each; bulk: `tests/test_reference_graph.py::test_blocking_checks_pass_on_catalogue` (task 1.5), rerun by every later migration; internal: `tests/test_reference_graph.py`, one case per edge kind |
| INV-2 | The `requires` graph is acyclic, names real bundles, never lists core | building → architecture; also architecture → building | create: entry closing a cycle; update: entry renamed to an unknown bundle; replace: bundle renamed while required; delete: a required bundle removed; bulk: re-bundling edits many entries; internal: none, no code writes `bundles.yaml` (`bundle_gen` only reads it) | `bundle_graph.yaml` fail tree: cycle (create), unknown (update, replace, delete), core listed; bulk: `test_blocking_checks_pass_on_catalogue` |
| INV-3 | Each non-core manifest's `dependencies` equals core plus `requires`, in order; core has none | devops: core, consulting; core manifest with a key | create: new bundle; update: `requires` edited; replace: bundle renamed; delete: `requires` emptied (core remains); bulk: `make bundles` rewrites all; internal: hand edit of `bundles/` | `tests/test_bundle_gen.py`: one case per path from create to bulk; internal: `gate_errors` stale case |
| INV-4 | The committed view equals `render(repo)`, and `render` is deterministic | regenerated; `requires` edited, view not | create: skill, phase or bundle added; update: `loads` edited; replace: skill moved; delete: skill removed; bulk: any migration; internal: renderer change | create to bulk: the drift case of `tests/test_anatomy.py` (any source change alters the render); internal: its render cases on a fixture tree, rendered twice and equal |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| `bundles.yaml` invalid | `bundle_gen.load` raises | empty graph, one exempt per check; `bundle_gates` reports |
| A skill untyped (skill-types not landed) | `type_of` is `None` | exempt in `layer_direction`, `phase_coverage` |
| Workflow file not JSON or no `loads` | `json.loads`, key absent | phase skipped; `workflow_schema`, `workflow_phase_contract` report |
| Backticked word equal to a skill name | `skill_mentions_declared` | advisory note; `reference-sorting` rewords (RISK-5) |
| `claude plugin validate` warns on `dependencies` | @manual scenario "claude plugin validate accepts `dependencies`" (task 3.1) | lead stops, owner decides (RISK-3) |
| View stale | drift case | `make test` fails naming the command |
| A check raises | runner | `check crashed`, blocking (`lint-contract` D-1) |
| `make lint` over 5 s | stage report | owner (`../lint-contract/design.md#decisions` D-8); `graph_for` builds the graph once per tree |

## Risks / Trade-offs

- **RISK-1** Installs change (certain, medium): installing a bundle installs core and its required
  bundles → it is SY-1 and C1; CHANGELOG line; the owner approves before the release (OQ-3).
- **RISK-2** Desktop and claude.ai synced copies (possible, high): a dependency not enabled there
  could disable a bundle → `name@marketplace` is the documented synced form; owner checks the
  desktop before the release (OQ-3).
- **RISK-3** The `dependencies` field is unverified from repository files until 3.1's paste (docs
  only, `inputs/qa.md`). Unknown top-level keys are stripped, so a version without the field would
  install a bundle silently without core (unknown, medium) → `claude plugin validate` in 3.1; a
  warning or a stripped key stops the stage; the catalogue targets Claude Code (P-0008).
- **RISK-4** Many advisory notes (certain, low; counted in 2.1 to 2.3, no figure assumed) →
  non-blocking, a work list for DEC-5's EPICs. LI-6 mostly measures the pending migration:
  methodologies own most workflows, so few phases load a practice yet.
- **RISK-5** False positives on words like `architecture` (likely, low) → advisory only.
- **RISK-6** Predecessors land differently (medium, small) → 1.1 reads their archived designs
  first; field names are the only coupling.
- **RISK-7** Sibling rebases on `registry.yaml`, `lint.py` (high, small) → the later lander rebases.

Tests moved: the six `bundle_requirements` tests become fixture `expect` entries (D-3); the CI
`validate` job still runs them through `tests/test_lint_fixtures.py`, proving the same six cases.

## Open Questions

- **OQ-1** The owner's `due` dates for the three advisory rows, at the stage-2 merge (DEC-14).
- **OQ-2** An id for the layer rule (DEC-13).
- **OQ-3** Owner approval of the install change, and the desktop check as the @manual scenario
  "A synced copy keeps the bundle enabled", before release (RISK-1, 2).
- **OQ-4** Three copies of `CORE_BUNDLE` (`gen.py`, `lint.py`, `skill_inventory.py`): one later
  direct fix points the two older ones at `bundle_gen.CORE_BUNDLE`.
