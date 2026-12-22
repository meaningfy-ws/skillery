# Seed: re-check of how the architecture artefacts are managed (2026-12-22)

Secondary input, never groomed. Produced by a read-only subagent on the main checkout on
2026-12-22, at the owner's request ("Re check that this aspect is specified in the existent epics").
**Not verified by the lead.** The subagent read files only and ran no check. Reproduced as reported;
the only edits are that absolute paths are made repository-relative and that the last section,
"Corrections", was added by the shaper after re-reading at `7b563a47`.

## Short answers

- Tables, `openspec/specs/` projection: well specified today.
- Guard on `architecture/`, status flip, generated `.importlinter`, use case pages: planned only.
- Weakest: model generation, C4 views, contract files, and anything recorded only in `inputs/qa.md`.
- **No architecture-specific check runs in CI.** Scaffold CI runs only `validate-spine`, `lint` and
  `check-bindings` (`T/ci/ci.yaml.tmpl`: "CI is a light lint"). Every "enforced" below means it
  blocks a local `make check-all`.

## Path keys

| Key | Path |
|---|---|
| T | `skills/project-setup/assets/templates` |
| MK | `T/root/Makefile.tmpl` |
| TIERS | `skills/assurance-profile/assets/tiers.tsv` |
| AR | `openspec/specs/architecture-records/spec.md` |
| LS | `skills/living-specification/SKILL.md` |
| ARCH | `skills/architecture/SKILL.md` |
| WF | `skills/architecture/assets/workflows/architecting.workflow.json` |
| CM | `skills/conceptual-modelling/SKILL.md` |
| LQ | `skills/linkml-engineering/references/quality-gates.md` |
| STEW | `skills/spec-stewardship/SKILL.md` |
| GUARD | `T/quality/check_test_integrity.py` |
| UCR, SC, GV, PD | `openspec/changes/` + `use-case-requirements`, `source-changes`, `generated-views`, `product-discovery` |

## Status notes

- UCR: every box is ticked and its work is on disk, but it is not archived. Marked PRESENT*.
- SC, GV and PD: every task is unticked, so PLANNED.
- "S/C" means Standard and Critical. The tier levels shown are off / enforced / enforced unless
  stated.

## 1. The table

| Artefact | Kind | A. Phase and confirmation | B. Generator and command | C. Drift check and tier | D. Guard or linter |
|---|---|---|---|---|---|
| **Drivers** (`drivers.csv`) | Authored | PRESENT. WF phase `drivers`: "the developer confirmed them". Row needs `read_by`, `read_on` (AR L82-94) | n/a | n/a | PRESENT: `check-records`, S/C (TIERS L16; AR L140-142). PLANNED: guard, SC 1.2, 1.3, 1.5 |
| **Decisions** (`decisions.csv`) | Authored | PRESENT. WF phase `decide`; same row fields | n/a | n/a | As drivers. MISSING: check that `file` exists ("The check does not test that the file exists", `docs/development/architecture-records.md`) |
| **ADR pages** | Authored | PRESENT as prose. "An ADR becomes Accepted only after the walkthrough has passed it" (`skills/architecture/references/architecture-index-page.md` L40-49) | n/a | MISSING: nothing compares page and row | MISSING today: "immutable once *present*" is template prose (`T/architecture/.../adr-0001-record-architecture-decisions.adoc`). PLANNED: SC 1.4 |
| **Use case table** | Authored | PRESENT*. WF phase `use-cases`; row fields | n/a | n/a | PRESENT*: `check-records`; `file` path pattern is checked (`quality/architecture-records/records.yaml` L193-196). MISSING: file exists. PLANNED in part: GV 2.1 fails the docs build on it |
| **Use case files** | Authored | PRESENT*. Read-back line in `inputs/qa.md` (LS L64-69) | n/a | n/a | MISSING: project check of form, scenario ids or row coverage (UCR RISK-6: "No script checks a project's scenario ids"). PLANNED: guard, SC 1.2 |
| **Contracts, risks, rules tables** | Authored | Row fields PRESENT. ARCH has a contracts step (L31-60), but WF has no such phase. MISSING: named phase for risks and rules | n/a | n/a | As drivers |
| **Contract files** (OpenAPI and others) | Authored | PARTIAL: contracts step only | n/a | MISSING | MISSING: `file` is "relative to the repository root" (`records.yaml` L157-158). SC DEC-2 watches only `architecture/` |
| **Components** (`components.csv`) | Authored | Row fields PRESENT. MISSING: named phase for the table | n/a | PLANNED: rows against imports, through `.importlinter` (GV 1.3, 1.5) | PRESENT: `check-records`. PLANNED: GV 1.2 refuses bad rows |
| **Screens** (`screens.csv`) | Authored | PLANNED: PD D-2, approval by the user; 3.3 | n/a | n/a | PLANNED: PD 1.1, 1.2 |
| **Readers list** (`readers.txt`) | Authored | PRESENT: "never an agent" (AR L92-94) | n/a | n/a | PRESENT: unlisted reader fails. PLANNED: `readers changed`, SC 1.6. MISSING: a check that a name is a person |
| **Architecture page**: prose, C4, flows | Authored | PARTIAL: WF phase `c4`, cold reader only; status line in prose | n/a (GV no-go: diagrams from records) | MISSING | MISSING today. PLANNED: any edit reported, SC 1.2 |
| **Driver and decision tables on that page** | Derived | n/a | PRESENT: `include::example$drivers.csv[]`; `make build-docs` | Built from source each time, so no copy to drift. `build-docs` has no tier row. PLANNED: fail on warnings, GV 2.5 | MISSING: check that no row is typed into the page (AR L49-52 is prose) |
| **Model** (`model/schema.yaml`) | Authored | PRESENT: `modelling` phases elicit, model, generate, validate. Developer confirms; "Domain-expert review" goes to `evidence/` (CM L35-62) | n/a | n/a | PARTIAL: `linkml-lint` is opt-in (LQ L10, L17-27). PLANNED: guard once moved to `architecture/model/`, SC 4.1 |
| **Artefacts from the model** (Pydantic, JSON Schema, OWL, SHACL, diagrams) | Derived | n/a | PARTIAL: recipe in `skills/linkml-engineering/references/generation-and-templates.md` L11-18. **MK has no `generate-models` target.** SC adds `MODEL_DIR`, not the target | PARTIAL: `check-models` is an opt-in recipe (LQ L31-36). MISSING: MK target and tier row | MISSING: "Never hand-edit a generated file" is prose |
| **`openspec/specs/` projection** | Derived | n/a | PRESENT*: `project_specs.py`; `make specs-project`, `make specs-absorb CHANGE=` (MK L303-306) | PRESENT*: `check-specs`, SHA-256 marker, S/C (TIERS L17) | PRESENT: `openspec/specs/*` in GUARD L24, plus `check-specs` |
| **Specs no row names** | Authored | Through a change and its archive (STEW) | n/a | n/a | PRESENT: `validate-spine` (also CI) and GUARD L24 |
| **Import contracts** (`.importlinter`) | Hand-written now, derived later | PRESENT: grooming prose (`skills/project-setup/references/architecture-guardrails.md`) | PLANNED: `derive_importlinter.py`, `make architecture-derive`, GV 1.1-1.4 | Code against contracts PRESENT: `check-architecture`, S/C. Contracts against `components.csv` PLANNED: GV 1.3, 1.4 | PRESENT: GUARD L25; `check_contracts.py` |
| **RDF** | Derived | n/a | PRESENT: `render_records.py`; `make records-rdf` (AR L149-153) | None by design: rebuilt into `build/`, which is git-ignored. No tier row | PRESENT: `check-records` runs first (MK L296) |
| **RDF queries** (`.rq`) | Authored, shipped | n/a | PLANNED: GV 3.1-3.3 | No gate, by design | MISSING: `check-setup` "compares only files directly in" the scripts folder (GV `design.md` L122) |
| **Use case pages on the docs site** | Derived | n/a | PLANNED: `stage_use_cases.py`, GV 2.1-2.4 | PLANNED: no freshness gate, by design ("nothing generated is committed"); failing build GV 2.5 | Not committed, so nothing to hand-edit |
| **Gherkin features** | Written from use cases | Phase is `bdd-gherkin`'s | By an agent, no generator | PARTIAL: `check-features` binds scenarios to tests, S/C. MISSING: use case to feature coverage | PRESENT: `*.feature` in GUARD L24 |
| **Prototype types and data** | Derived | n/a | PLANNED: `prepare_model.py`, PD 2.1, 2.2 | PLANNED: rerun before each build, untracked | PLANNED: lint bans, PD 2.6 |

### How a row changes status

- **Planned to present:** by hand today (STEW L69: "the change's planned rows become present").
  PLANNED: `make records-flip CHANGE=<id>`, SC 2.1.
- **Present row edited without a change:** nothing catches it today, because GUARD returns no finding
  for files under `architecture/`. PLANNED: SC 1.3, and 1.5 for a void read-back.
- **`realised_by` naming no open change:** only the kebab-case form is checked today. PLANNED: SC 2.2.
- **Development change that edits sources:** PLANNED: `check-fit`, off / advisory / enforced, SC 3.1,
  3.2.

### Hooks and other checks

- Pre-commit runs Ruff only (`T/root/dot-pre-commit-config.yaml`: "Ruff only").
- `check-layout` covers banned names and required files, none of them under `architecture/`.
- `check-profile` proves that enforced checks are in `CHECKS`, at every tier.
- `check-setup` reports missing scaffold files and gates nothing.

## 2. Missing, or prose with no check

### Missing, and in no open EPIC

1. `generate-models` and `check-models` targets in the scaffold. The scaffold's own text tells people
   to run `make generate-models` (`T/agentic/AGENTS.md.tmpl` L75; `scaffold.sh` L478), and
   `skills/project-setup/SKILL.md` lists "codegen in sync" as a product gate.
2. A tier row for model freshness.
3. Any watch on contract files outside `architecture/`.
4. A check that an ADR's or contract's `file` exists.
5. A project-level check of use case form, scenario ids and row coverage.
6. A drift check, or a recorded human read-back, for C4 views and page prose.
7. Coverage from use case scenarios to Gherkin scenarios.
8. A named phase for the components, risks and rules tables.
9. CI coverage of `check-records`, `check-specs`, `check-integrity` and `check-architecture`. This is
   a stated choice, not an oversight.
10. Any guard or `check-records` in documentation-only projects. SC's Impact says "its records stay
    unwatched". Script tier has all of these off.

### Prose only

1. `read-back:` and `fit:` lines in `inputs/qa.md`.
2. "A PLAN cites no draft" (LS L68). SC defers this check.
3. ADR Accepted only after the walkthrough.
4. A driver must shape a decision. GV 3.1 gives a query, not a gate.
5. Editing a use case file or the model after it was read. SC 1.5 compares table cells only, so the
   read-back stays valid.
6. The `confirmation` command exists or passes.
7. No table rows typed into the architecture page.
8. Generated model files are never hand-edited.

### Navigator gates that do not fit the scaffold (from reading the globs, not tested)

- `drivers` looks for `**/architecture/index.*`. The scaffold's page is
  `architecture/modules/architecture/pages/index.adoc`.
- `c4` looks for a file name containing "C4". The scaffold draws C4 inside `index.adoc`.
- The modelling gate `examples` looks for `**/examples/**`, which the record tables' folder also
  matches, so it could pass without model examples.
- SC 4.3 and 4.4 change only the `model/**` globs.

## 3. Contradictions and overlaps between the EPICs

### Conflicts

1. **Eighth table.** SC D-4 says "Read all seven tables"; PD adds `screens.csv` and has the building
   change set rows `present`. Neither says `records-flip` covers it.
2. **PD does not account for SC's guard.** Its edits to `screens.csv` and `readers.txt` would become
   `source changed` and `readers changed` findings.
3. **`check-fit` and screens.** It passes `use-cases.csv` but not other tables, so a development
   change that sets a screen `present` would fail it.
4. **Queries.** GV DEC-11 says one per relation; PD's `serves` relation has none.

### Claimed by neither

1. Typed pages, view freshness and the orientation index: UCR sends them to GV, and GV cuts them
   (`proposal.md` L55-57).
2. A "replaced by" column: SC sends it to GV, which offers only a query.
3. Generation and drift of model artefacts: SC moves the folder and watches it, and GV does not cover
   it.

### Coordinated, not conflicts

- UCR's manual flip is replaced by SC 5.2.
- UCR DEC-6 leaves the guard to SC.
- GV relies on the existing guard for `.importlinter` (DEC-6).
- SC and PD both edit `check_records.py`; the second to land rebases.

### Contradictions in delivered text

- ADR status words differ: Proposed and Accepted in ARCH, but draft, planned and present in the
  tables. No mapping found in ARCH, LS, the ADR template, the architecture-records how-to, or SC's
  and GV's proposal, design and tasks.
- AR L10-16 already names `architecture/model/`; the scaffold still creates `model/`, until SC 4.1.
- `openspec/specs/living-specification/spec.md` L26-37 forbids naming a source-folder path, but LS
  now does. This should resolve when UCR is archived.
- SC still describes UCR as not built, and GV assumptions A-3 and A-4 are out of date.

## 4. Is the whole picture in one place?

**None.** The closest is the "Homes today" table in `skills/living-specification/SKILL.md` (L37-49).
It lists the sources and owners, but names a check only for the record tables and does not list the
derived artefacts.

| Place | What it covers |
|---|---|
| `docs/development/architecture-records.md` | The tables, their check and the RDF |
| `TIERS` | Checks by tier, not tied to artefacts |
| `docs/development/conformance-and-drift.md` | Only `check-profile` and `check-setup`, despite its name |
| `T/openspec/specs-README.md.tmpl` | Only the `openspec/specs/` projection |

No open EPIC task adds such an overview.

## Limits of this search (the subagent's)

- `quality.md`, `hooks.md` and `spine.md` in `docs/development/` were searched by keyword only.
- Which checks a documentation-only project's `CHECKS` list holds was not checked. `project_specs.py`
  is installed there.

## Corrections (the shaper, re-read at `7b563a47`, 2026-12-22)

Re-read in the shaping worktree; what the proposal relies on:

- **Line numbers moved** since the re-check (`mutation-on-changed-code` stage 1 added targets to the
  Makefile template). Today: `check-records` and `records-rdf` are followed by `specs-project`,
  `specs-absorb` and `check-specs`; the `MK L…` and `TIERS L…` numbers above are stale. The facts
  they point at hold.
- **Confirmed by reading:** the Makefile template has no `generate-models`, `check-models` or
  `linkml-lint` target (its target list read in full); `tiers.tsv` has no row for model freshness;
  `ci.yaml.tmpl` runs `make install-lint`, `make validate-spine`, `make lint` and
  `make check-bindings` only, and its header says "do not add a full install, a test run or a build
  here"; `ci-doc-only.yaml.tmpl` runs `validate-spine` and `check-bindings`; the guard's
  `K4_GLOBS` is `("*.feature", "openspec/specs/*")` and `K6_NAMES` holds `.importlinter`, with
  nothing under `architecture/`; the workflow globs are as quoted (`drivers`:
  `**/architecture/index.*`, `c4`: `**/*[Cc]4*`, `model`: `model/**`, modelling `examples`:
  `**/examples/**`); `skills/architecture/SKILL.md` uses "Accepted" and "Proposed" and
  `references/architecture-index-page.md` adds "Partly accepted"; the how-to says "The check does not
  test that the file exists"; `use-case-requirements` has 25 ticked tasks, none open, and is not
  archived; its RISK-6 reads "No script checks a project's scenario ids, rows or a Blue in the wrong
  folder … Accepted: a no-go"; `source-changes` D-4 reads "Read all seven tables"; `generated-views`
  DEC-1 defers typed page headers, the single-home lint and the orientation index, and DEC-11 adds
  four queries, "one per relation the records hold (assumed)".
- **One addition:** the modelling workflow already has a check gate `generate` that runs
  `make generate-models`, a target the scaffold does not have.
- **Not re-verified:** every task number of the three open EPICs quoted above (SC 1.2 to 5.2, GV 1.1
  to 3.3, PD 1.1 to 3.3), the `AR`, `LS`, `CM`, `LQ` and `STEW` line numbers, the pre-commit and
  `check-layout` lines, and whether the navigator matches a glob the way the report reads it.
