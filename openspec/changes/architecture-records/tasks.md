> Derives from: `architecture-records` EPIC (`proposal.md`)

Impact: no task edits an indexed symbol (new files, shell, templates, Markdown); `gitnexus query`
on `scaffold.sh` returned no symbol of it, so no `impact` lines apply. Paths: `T` is
`skills/project-setup/assets/templates`, `A` is `T/architecture/modules/architecture`, `F` is
`tests/fixtures/architecture-records`. `linkml-validate` runs as `uv run --with linkml==1.12.1`.

## 1. Schema

- [ ] 1.1 Write the schema core and the Driver class · D-3 · DEC-2 · DEC-3 · DEC-9 · DEC-10 · small 80
  Files: `quality/architecture-records/records.yaml`, `quality/README.md`, `F/drivers.csv`
  Steps: first a valid `drivers.csv`: DR-1 draft with no reader, DR-2 planned with `realised_by`,
  `read_by`, `read_on`, DR-3 to DR-6 present with a reader. Then the abstract record (DEC-10
  slots, D-3's two class rules) and Driver; the README row.
  Keep: every other `quality/` file. Done when: `linkml-validate -s records.yaml -C Driver
  F/drivers.csv` prints no issues, the same file with DR-3's reader removed fails, and `make lint`
  passes.
- [ ] 1.2 Add Decision and UseCase · D-3 · DEC-2 · DEC-3 · small 40
  Files: `records.yaml`, `F/decisions.csv`, `F/use-cases.csv`
  Steps: valid rows first (ADR-0001 present; UC-W1, UC-B1.1 refining it); then the classes.
  Keep: Driver. Done when: `linkml-validate` passes both files.
- [ ] 1.3 Add Contract and Component · D-3 · DEC-2 · DEC-3 · small 35
  Files: `records.yaml`, `F/contracts.csv`, `F/components.csv`
  Steps: valid rows first (CT-1; C-1, C-2 depending on C-1); then the classes.
  Keep: the classes of 1.1 and 1.2. Done when: `linkml-validate` passes both files.
- [ ] 1.4 Add Risk and CrossCuttingRule · D-3 · DEC-2 · DEC-3 · small 30
  Files: `records.yaml`, `F/risks.csv`, `F/rules.csv`
  Steps: valid rows first (RK-1, XC-1); then the classes.
  Keep: the other classes. Done when: `linkml-validate` passes both files and `linkml-validate
  records.yaml` reports no issues.

## 2. Check

- [ ] 2.1 Validate rows against the schema · D-1 · D-2 · D-4 · D-9 · DEC-7 · small 100
  Files: `tests/test_check_records.py`, `T/quality/check_records.py`
  Steps: tests first, failing, each asserting table, record, field and exit code: valid set silent
  exit 0; no folder exit 0; header-only table exit 0; the valid set copied to `tmp_path` with one
  row changed for no title (DR-3), status `done` (DR-4), `test_planned_without_change_fails`
  (DR-5), no `confirmation` (DR-6), DR-2's `shapes` = `C-1` (one line), an extra cell, an unknown
  column; `test_present_without_reader_fails` (DR-3's reader removed); schema missing exit 2; LinkML missing exit 2 (runs only
  without LinkML). Then the script, steps 1 and 2.
  Keep: no field rule in Python. Done when: the tests pass locally, and in an environment without
  LinkML only the LinkML-missing and schema-missing tests run and pass.
- [ ] 2.2 Check ids and references · D-4 · DEC-7 · INV-1 · INV-2 · small 40
  Files: `tests/test_check_records.py`, `T/quality/check_records.py`
  Steps: tests first, on changed copies as in 2.1: `test_duplicate_id_fails` (a second `DR-1`),
  `test_dangling_reference_fails` (a DR-9 row appended, citing ADR-0099), `test_deleted_target_fails`; then steps 3
  and 4. Keep: 2.1's tests green. Done when: the Success measure's six cases give 6 of 6.
- [ ] 2.3 Guard the one schema file · DEC-9 · INV-5 · small 15
  Files: `tests/test_check_records.py`
  Steps: `test_one_schema_file`: `git ls-files '*records.yaml'` lists only
  `quality/architecture-records/records.yaml`. Keep: no LinkML import. Done when: it runs and
  passes without LinkML.

## 3. Templates and wiring

- [ ] 3.1 Render the source folder and the script · D-5 · D-6 · DEC-1 · small 25
  Files: `tests/test_project_setup_templates.py`, `skills/project-setup/scripts/scaffold.sh`,
  `T/architecture/antora.yml`
  Steps: tests first: a Standard scaffold has `architecture/antora.yml` naming the project slug and
  `scripts/quality/check_records.py`; a `--no-docs` scaffold has no `architecture/`. Then the
  two-line descriptor, the render loop under `WITH_DOCS=1`, the script line under `CODE=1`.
  Keep: every other pillar's output. Done when: the tests pass.
- [ ] 3.2 Ship the drivers and decisions tables · D-7 · DEC-6 · INV-4 · small 25
  Files: `tests/test_check_records.py`, `A/examples/drivers.csv`, `A/examples/decisions.csv`
  Steps: tests first: `test_template_headers_match_schema`, and the check on a Standard scaffold's
  rendered `examples/` is silent; then the tables per D-7. Keep: no other table ships. Done when:
  both tests pass.
- [ ] 3.3 Move the index page and ADR-0001 · D-7 · D-8 · DEC-1 · DEC-6 · small 60
  Files: `A/pages/index.adoc`, `A/pages/decisions/adr-0001-record-architecture-decisions.adoc`,
  `tests/test_project_setup_templates.py`
  Steps: test first: no scaffolded page under `docs/modules/ROOT/pages/architecture/` or `adr/`; the
  index includes `example$drivers.csv` and `example$decisions.csv`; ADR-0001 has no status table.
  Then `git mv` both; the two typed tables become includes; drop the status line; the index's
  `xref:requirements/` and `xref:adr/` follow D-8; ADR-0001 loses its status table and names its
  new folder and its row. Keep: the other sections. Done when: the test passes and `grep -n
  "xref:requirements/\|xref:adr/" A/pages/index.adoc` prints nothing.
- [ ] 3.4 Relink nav, home and requirements · D-8 · DEC-1 · small 10
  Files: `T/docs/modules/ROOT/nav.adoc`, `T/docs/modules/ROOT/pages/index.adoc`,
  `T/docs/modules/ROOT/pages/requirements/index.adoc`
  Steps: replace each xref per D-8. Keep: link text. Done when: none of the three contains
  `xref:architecture/` or `xref:adr/`.
- [ ] 3.5 Relink the tutorial and the how-to · D-8 · DEC-1 · small 4
  Files: `T/docs/modules/ROOT/pages/tutorials/getting-started.adoc`,
  `T/docs/modules/ROOT/pages/how-to/example-how-to.adoc`
  Steps: replace the xrefs. Keep: link text. Done when: `grep -rn "xref:architecture/\|xref:adr/"
  T/docs` prints nothing.
- [ ] 3.6 Add the second start path · D-8 · DEC-1 · small 6
  Files: `T/docs/antora-playbook.yml.tmpl`, `T/docs/antora-playbook.local.yml.tmpl`,
  `T/ci/docs.yaml.tmpl`
  Steps: `start_path: docs` becomes `start_paths: [docs, architecture]`; the path filter adds
  `architecture/**`. Keep: the url lines, other triggers. Done when: `grep -c "start_paths: \[docs,
  architecture\]"` gives 1 in each playbook and `grep -c "architecture/\*\*"` gives 1 in the workflow.
- [ ] 3.7 Register the check · D-5 · DEC-7 · small 20
  Files: `skills/assurance-profile/assets/tiers.tsv`, `T/root/Makefile.tmpl`,
  `tests/test_project_setup_templates.py`
  Steps: test first: a Script scaffold's Makefile has `check-records` in neither `CHECKS` nor
  `ADVISORY`, a Standard one in `CHECKS`, and both define the target. Then the row `records`, `make`, `check-records`, `off`, `enforced`, `enforced`, `Architecture
  records against their schema` (tab-separated); the target per D-5. The scaffold derives
  `CHECKS` and `ADVISORY` from the registry. Keep: the other rows' order. Done when:
  `tests/test_assurance_profile.py` and `tests/test_project_setup_templates.py` pass.

## 4. Skills and docs

- [ ] 4.1 Name the records in `architecture` · DEC-4 · DEC-11 · small 15
  Files: `skills/architecture/SKILL.md`, `skills/architecture/references/architecture-index-page.md`,
  `CHANGELOG.md`
  Steps: measure the skill's total; add one rule (records are rows of the `architecture/` tables
  under `quality/architecture-records/records.yaml`, checked by `make check-records`; an Enterprise
  Architect model is a view of them); cut the reference's typed drivers and decisions tables for a
  pointer to the template's includes; fix its path to `architecture/modules/architecture/pages/`;
  one `[Unreleased]` line. Keep: every rule; `living-specification`'s claim phrases out. Done when:
  total at most 24,536 bytes and `make lint` passes.
- [ ] 4.2 Ask for the strength and review every record · DEC-8 · DEC-10 · DEC-11 · small 15
  Files: `skills/architecture/assets/ADR_TEMPLATE.md`, `skills/meaningfy-code-review/SKILL.md`,
  `tests/features/agents/code-reviewer.feature`
  Steps: scenario first, the spec's design-lens scenario; the template's Confirmation asks for
  generated, checked or reviewed (`assets/` is not in the prose budget); the `design` lens reads
  "each touched record's Confirmation" (+3 bytes), offset by "by its tool where one exists, by
  reading where not" becoming "by its tool, else by reading". Keep: the template's other sections.
  Done when: `make lint` passes and the code-review skill's total is not above its measured start.
- [ ] 4.3 Edit the `architecture` row of the table of homes · DEC-11 · small 5
  Files: `skills/living-specification/SKILL.md`
  Steps: `wc -c` the body; in *Homes today*, the row owned by `architecture` (that skill's DEC-3: a
  later EPIC edits its row when it lands) names drivers, decisions, contracts, components, standing
  risks and cross-cutting rules as rows of the `architecture/modules/architecture/examples/`
  tables, checked by `make check-records`, ADR prose under `pages/decisions/`; offset every added
  byte by cutting text the same skill states twice, never a rule; `wc -c`.
  Keep: the other rows; present-tense homes only. Done when: the body is at most 6,144 bytes and
  not above its measured start, `grep -nE "source folder|generated from|flips? at archive"` on the
  file prints nothing, and `make lint` passes.

## 5. Acceptance

- [ ] 5.1 Run the demo · DEC-6 · DEC-13 · small 0
  Files: `evidence/acceptance.md`, `evidence/decisions-log.md`
  Steps: scaffold a Standard sample in `/tmp`; build its site with Antora 3.1 and
  `--log-failure-level=warn`; run the check against the repo's `records.yaml` (silent), add a
  driver citing `ADR-0099` (one line); run `tests/test_check_records.py` at linkml 1.12.1;
  `tools/scenario_run.py affected` lists `assurance-profile/choose-tier` for the `tiers.tsv` row:
  log its run as skipped (no spend without the owner's dated acceptance).
  Keep: nothing written outside `/tmp` but the evidence. Done when: the site build has no warning,
  the check gives the two results, and the owner accepts the demo.

## Roadmap

- [ ] 1.1 · 1.2 · 1.3 · 1.4 · 2.1 · 2.2 · 2.3 · 3.1 · 3.2 · 3.3 · 3.4 · 3.5 · 3.6 · 3.7 · 4.1 · 4.2 · 4.3 · 5.1

## Verification

`make validate` green, the six cases 6 of 6 at linkml 1.12.1, and 5.1's site build warning-free.
