# Decisions log: architecture-records

## Shaping and planning

2026-12-20 · DEC-1 · source folder `architecture/`, layout A' · spike rule from round 1 Q-1 (main session default, shown to the owner): A' needs two lines of `antora.yml` and `start_paths`, no generator, no copy
2026-12-20 · DEC-2 · form R, one CSV table per kind · spike: least hand-written code failing all six cases
2026-12-20 · DEC-9 · the schema's home is `quality/architecture-records/records.yaml`, owned by `architecture` · revises round 1 claim C-9 and INV-5's wording ("an asset of architecture"): bundles install apart, so a sibling-path copy breaks
2026-12-20 · Appetite · kept LARGE, not MEDIUM · the migration moves about nine template files and the three shaped files measure 28 KB, over MEDIUM's 22.5 KB budget
2026-12-20 · D-6 · the folder renders where the pages did (`WITH_DOCS=1`, every tier) · plan writing: the ROOT pages link it, so rendering it only above Script would leave dangling xrefs; the spec's Script scenario became a `--no-docs` one
2026-12-20 · PLAN · plan attack and gate run 1 gaps applied · `evidence/clarity-gate.md`
2026-12-20 · task 4.3, What Changes · this EPIC edits the `architecture` row of the table of homes in `skills/living-specification/SKILL.md` when it lands, offset inside that skill's 6,144-byte body cap · cross-check F10, main session default, shown to the owner (that skill's DEC-3: a later EPIC edits its row)
2026-12-20 · D-3 · Decision `file` relative to `pages/`, UseCase `file` relative to the repository root · cross-check F11b, main session default, shown to the owner
2026-12-20 · not edited · cross-check F2 (a use case's typed fields) · `use-case-requirements` modifies the requirement by a delta of its own; main session default, shown to the owner

## Revision after gate run 2: round 2 decisions (`/tmp/claude-1000/single-source-round-2.md`)

2026-12-20 · R-A · DEC-1, DEC-2, D-3, spec: use case files stay in `openspec/specs/<white-name-kebab>/spec.md`; no use case folder under `architecture/`; UseCase has no `refines` slot (folds in the F2 delta above) · owner, 2026-12-20: go on the main session's round 2 proposal
2026-12-20 · R-B · DEC-14, D-11, INV-1, tasks 2.3, spec: at most one present and one not-present row per id; a reference resolves on any row · owner, 2026-12-20: go on the main session's round 2 proposal
2026-12-20 · R-C · DEC-15, D-12, INV-6, task 2.5, spec: `read_by` checked against the project's readers list · owner, 2026-12-20: go on the main session's round 2 proposal
2026-12-20 · R-D · DEC-13, D-9, D-10, RISK-7, task 2.1: CI installs `linkml==1.12.1`; record tests carry no skip · owner, 2026-12-20: go on the main session's round 2 proposal
2026-12-20 · R-E · DEC-13, tasks header and 1.2: one sample project `tests/fixtures/sample-project/`, later EPICs extend it · owner, 2026-12-20: go on the main session's round 2 proposal
2026-12-20 · planner choice · the list is `architecture/readers.txt`, one name per line, trimmed, blank lines skipped, absent file read as empty; the check takes `<architecture-dir>` (D-5) to reach both tables and list
2026-12-20 · planner choice · the scaffold ships no `readers.txt` and ships ADR-0001 as draft with no reader (was present, read by `project maintainers`, a group, not a person): the scaffold knows no person (D-7)
2026-12-20 · planner choice · UseCase `file` pattern `^openspec/specs/<kebab>/spec\.md$`, with a test and a spec scenario
2026-12-20 · planner choice · the sample project's tables sit at the real layout `architecture/modules/architecture/examples/`; DR-7 present beside DR-7 planned is in the valid set
2026-12-20 · planner choice · the LinkML-missing test runs the script under `python -S`; the CI task is 2.1, before any test needs LinkML; group 2 renumbered (old 2.1 to 2.3 are 2.2 to 2.4)
2026-12-20 · planner choice · RISK-7 (CI install cost, measured locally: 96 packages, 164 MB, no pin conflict; CI time not measured) and RISK-8 (the list proves a name, not a reading)
2026-12-20 · planner choice · the Success measure counts seven invalid cases (the reader case added), target 7 of 7

## Second cross-check (`/tmp/claude-1000/single-source-cross-check-2.md`)

2026-12-20 · finding 5 · task 1.1: DR-2 and the second DR-7 are planned by `add-rate-limit` (was `add-retry`) · main session choice following from round 2
2026-12-20 · finding 10 · task 4.3: the `architecture` row of the table of homes names no folder path; the owning skill holds it · main session choice following from round 2
2026-12-20 · finding 11 · task 4.3: the read-back-field Common-mistakes line excepts a record row's `read_by` and `read_on` · main session choice following from round 2
2026-12-20 · planner choice · gate run 3 gap 1: Decision `level` is one of `L1` to `L4` (the C4 level `architecture` groups ADRs by); free text with no pattern: `title`, `confirmation`, `read_by`, Driver `source`, Component `package`, Decision `file` (relative to `pages/`), Contract `file` (relative to the repository root)
2026-12-20 · planner choice · gate run 3 gaps 2, 3: header order `id`, `title`, DEC-10 slots in order, then D-3 slots; an empty or repeated header cell is exit 1 with the table's rows unread; an unreadable or non-UTF-8 table or `readers.txt` is exit 2
2026-12-20 · offset · cut "(that skill's DEC-3)" in 4.3 and the unmeasured-CI-time clause in D-10; no decision lost

## Re-shape to the handovers (owner ruling, 2026-12-21)

2026-12-21 · DEC-1 · the folder also holds `use-cases/` and `model/`, and renders at Standard and Critical with or without docs (D-6, spec) · owner ruling 2026-12-21: the EPICs follow LS "One folder" (L228-247); this reverses R-A of 2026-12-20 for this EPIC
2026-12-21 · DEC-2 · records are instances of the LinkML schema with relations as multivalued slots, still kept as CSV tables; a loader splits relation cells (D-1, D-3); `refines` added; was: one CSV per kind with relations as patterned strings, no RDF · owner ruling 2026-12-21, MA 4 L153-157, L373
2026-12-21 · DEC-16 · RDF rendering, `make records-rdf`, one query test (D-13, task 2.6), spike task 0.1 first with an rdflib fallback · owner ruling 2026-12-21; the Turtle conversion is untried
2026-12-21 · DEC-5 · re-pointed to MA 7, not expanded · owner ruling 2026-12-21
2026-12-21 · DEC-8 · dropped with task 4.2 (the `design` lens and the ADR template's strength): MA 5 content, not this EPIC's · owner ruling 2026-12-21, budget preference (a); the id is not reused
2026-12-21 · planner choice · relations in scope: `shapes`, `depends_on`, `supersedes`, `refines`; MA 4's `realises`, `crosses`, `confirms` need code-path, trust-boundary and test records that are out of scope
2026-12-21 · planner choice · tasks 1.1 to 1.4 prove the schema with `linkml-validate records.yaml` only (the CSV loader rejects list cells); the row cases stay in 2.2 and 2.3; the wrong-kind case moves to 2.3 (`test_wrong_target_kind_fails`), since the target's kind is no longer a pattern
2026-12-21 · planner assumption, listed for the owner · the schema `id` `https://github.com/meaningfy-ws/skillery/quality/architecture-records/` and the scaffolded `RECORDS_BASE` placeholder `https://example.org/<<PROJECT_SLUG>>/architecture/`
2026-12-21 · Appetite · LARGE to VERY LARGE · the ruling's scope (RDF rendering, spike, two homes) brings the shaped files to 36,145 bytes after cutting DEC-8 and task 4.2; no budget raised
2026-12-21 · re-gated since · the revised PLAN's gate runs are recorded in `evidence/clarity-gate.md`

## Revision after gate run 1 of the revised PLAN, 8.7

2026-12-21 · DEC-1 · layout deviates from `inputs/seeds/handover-living-specification.md#one-folder` (`contracts/`, `decisions/` at the folder's root): records sit in Antora's `architecture/modules/architecture/` (`pages/decisions/`, `examples/`), because Antora reads nothing outside `modules/<name>/<family>/` (`evidence/spike.md#verdicts`) · DEC-1, owner ruling 2026-12-21; recorded here at gate run 1
2026-12-21 · G1 · Goals name DEC-1 to DEC-7 and DEC-9 to DEC-16; `inputs/qa.md` Q-8 marked dropped; seven table kinds; task 4.3 renumbered 4.2 (no other open change cites it); the Appetite's history line cut; the links counted from the templates: `nav.adoc` and four ROOT pages (home, requirements, tutorial, how-to), plus the moved index page's ADR link · planner, from the files
2026-12-21 · G2 · D-6 points to DEC-1's tier rule; DEC-2 points to D-1 for the loader · planner
2026-12-21 · G3 · `features/architecture-records.feature` (`@manual`, copied to `tests/manual/` by task 5.1, as `living-specification` did); the Demo points to it; task 4.1 greps the skill for the spec's "The skill names the source" · planner
2026-12-21 · G4 · Invariants gain *Kind* and *Home* (clarity-gate item 10) and a test per write path; INV-2 reads "of its target class"; new tests `test_status_flip_duplicate_fails`, `test_missing_target_table_fails` (2.3), `test_appended_planned_without_change_fails` (2.2), `test_appended_row_unknown_reader_fails`, `test_reader_removed_from_list_fails` (2.5), `test_rdf_planned_row_alone` (2.6) · planner
2026-12-21 · G5 · the render: setup errors exit 2, failed records exit 1; D-9's standard-library-first rule applies to it; three matrix rows; spike 0.1's failure criterion · planner
2026-12-21 · G6 · D-13 holds the `records-rdf` recipe and `RECORDS_BASE ?=` (override on the command line); task 2.6's base IRI `https://example.org/sample/architecture/` and one asserted IRI; the schema `id` stays assumed and is Open Question 1, blocking task 1.1 · planner
2026-12-21 · G7 · D-1 reads the unknown-column message `Additional properties are not allowed ('<c>' was unexpected) in /`, seen 2026-12-21 at linkml 1.11.1 and 1.12.1 on a throwaway schema outside the repository; D-3 lists the id patterns (DR, CT, C, ADR, RK from the spike; UC and XC from DEC-3); who carries `refines` is Open Question 2, blocking task 1.2; `linkml-validate <schema>` without `-s` validates the schema against the metamodel (CLI help, 1.11.1), so 1.1's command stands with its full path · planner
2026-12-21 · G8 · "(spike)", seed line numbers, "D-10" and "the Success measure" replaced by path and anchor; MA 7 added to the Parents · planner
2026-12-21 · G9 · task 3.1 runs the check on a Script `--no-docs` scaffold · planner
2026-12-21 · G10 · `evidence/spike.md` carries a dated superseded note; D-3 cites the spike's class rule by anchor · planner

## Revision after gate run 2 of the revised PLAN, 8.9

2026-12-21 · DEC-9 · the schema's `id` is `https://github.com/meaningfy-ws/skillery/quality/architecture-records/`; task 1.1 unblocked · owner, 2026-12-21 (`inputs/qa.md` Q-14)
2026-12-21 · DEC-2, D-3, INV-8, task 2.3, spec · only a `UC-B` row carries `refines`, each id a `UC-W`: item pattern `^UC-W[0-9]+$` and a UseCase class rule (White id → `refines` absent); tests `test_white_row_refines_fails`, `test_refines_blue_target_fails`; task 1.2 unblocked · owner, 2026-12-21 (`inputs/qa.md` Q-15)
2026-12-21 · planner assumption · a Blue row need not carry `refines`: no seed, DEC or spec line makes it required, and D-3 lists it optional · reported to the owner
2026-12-21 · gap 4 · seen at linkml 1.11.1 and 1.12.1: a class-range reference is not checked against the target's id pattern (`C-1` in `shapes` passes), so the kind is step 4's; a list item's path is `/<slot>/<n>`, stripped to the slot; a forbidding class rule reports `should not be valid under {'required': ['<slot>']}` (`evidence/spike.md#messages-seen-2026-12-21`) · planner, from the run
2026-12-21 · gap 5 · D-7's shipped cells: `title`, `source`, `shapes`, `file` and the empty `level` from the scaffold's index page and ADR-0001; `confirmation_strength` and `confirmation` assumed (no template holds a Confirmation) · planner
2026-12-21 · gaps 1, 3, 6 to 9, 11 · INV-7's paths cell bare `none`; DEC-2 names the direction; every fixture driver's `shapes` stated; the use case scenario's title; six stages, groups 0 to 5; two lines in `living-specification`; spec and Open Questions anchored; the duplicate `DR-1` appended in task 2.3 as in the spec; the Demo reads this repository's schema, as the feature does · planner

## Revision after gate run 3 of the revised PLAN, 8.9

2026-12-21 · gap 1 · task 5.1, the feature and the Demo run `check_records.py` and `render_records.py` directly against this repository's `quality/architecture-records/records.yaml`; no `make` target; `QUALITY_DIR` is never pointed at the repository (`quality-fetch` deletes it on a version difference) · planner
2026-12-21 · gap 2 · task 3.1 asserts a Script scaffold with docs has `architecture/`; no spec scenario added (the spec's form asks one scenario per requirement, and the requirement has two) · planner
2026-12-21 · gap 3 · budget, measured after this revision: proposal 12,120 + design 16,947 + tasks 15,158 = 44,225 bytes, within VERY LARGE's 45,056; supersedes the 36,145 above · planner
2026-12-21 · gap 4 · `evidence/clarity-gate.md` marks its earlier runs as the PLAN before the 2026-12-21 revision and lists the revised PLAN's three runs · planner
2026-12-21 · gap 5 · D-4 names the `header` record form; D-13 marks the `RECORDS_BASE` default assumed; tests `test_unreadable_readers_list_exits_2` (2.5), `test_rdf_unreadable_table_exits_2` (2.6) · planner
2026-12-21 · owner acceptance · 2026-12-21: the owner accepted the PLAN at 8.9/10 (run 3); the five gaps of run 3 were fixed afterwards and not re-scored · owner, 2026-12-21 (`evidence/clarity-gate.md`)

## Delivery decisions

2026-12-21 · task 0.1 · DEC-16, D-13, RISK-9 · spike passed at linkml 1.12.1: `rdflib_dumper` writes the Turtle, one `shapes` triple per id, the SPARQL query returns the one driver; the rdflib fallback is not used; ids and relation values go to the dumper as `<base-iri><id>` (`evidence/spike.md#records-to-turtle-task-01-2026-12-21`) · builder, stage 1
2026-12-22 · stage 2 · D-14 · review under the floor: nine findings, none Critical, rejected and not fixed, kept for the EPIC's follow-up lines: untyped tuples between check_records and render_records; ROOT_SLOTS repeats TABLES; render assumes the Records class (AttributeError, not exit 2); RELATIONS repeats the multivalued slots (RISK-1); a "?" failure does not suppress step 4 and the bare-name import; render exception exits 1 like a failed check; readers.txt read without utf-8-sig; row n counts records not lines; the `python -S` tests assert only exit 2 · lead, stage 2
2026-12-22 · stage 3 · D-15 · builder decisions beyond the PLAN, accepted: task 3.7 also regenerates `quality/setup-manifest.json` with `make bundles` (check-setup flagged drift once the scaffold gained files and the tiers row); the `records` row sits after `spine` in `tiers.tsv`; ADR-0001's body says "present" and names the supersedes cell in place of "Accepted" and a status line; tasks 3.4 to 3.6 were edited before their tests (green on first run); the stage's review is skipped as a small stage (97 added lines outside tests and docs, no security surface, not the last stage) · lead, stage 3
2026-12-22 · task 5.1 · D-16 · the demo's three scenarios pass; the pull request's `validate` run could not be linked (no such run exists for the stage PRs), so the 1.12.1 test result is recorded from a local run (35 passed); `choose-tier` not run (no spend without the owner's dated acceptance); the sample was committed in a throwaway git repository in `/tmp` because the local Antora playbook reads `HEAD` · builder, stage 5
