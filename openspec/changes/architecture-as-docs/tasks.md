> Derives from: EPIC `architecture-as-docs` (`proposal.md`)

Impact at planning (spike 4 of `evidence/planning-spikes.md`): `_table` and `_bundle_outputs`
MEDIUM; every other changed symbol is used only in its own file and its tests.

Every stage ends with `make validate` and the pinned `openspec validate --all --strict` (INV-2);
the stage checks of stages 5 and 6 repeat task 2.16 (INV-3: stage 5 adds no line, stage 6 only the
two removed links).
A task of a range ("1.3 to 1.29") is one row of `inputs/task-batches.md`, briefed alone. Generated
files and unchanged template copies do not count towards a task's three files. `evidence/` and
`inputs/` are this change's folders.

## 1. Stage 1: the specs pass OpenSpec 2.4.2

- [x] 1.1 Record the baseline and write the guard test · D-2 · D-19 · DEC-10
  Files: `tests/test_spec_shortening.py`, `evidence/spec-shortening.tsv`, `evidence/spec-baseline/` (generated: per spec its sentences, requirement names and scenario names at `develop`)
  Steps: test first, over the baseline's specs only (every baseline sentence found verbatim, whitespace ignored, or in a `reworded` row whose new text is in the spec; a `docs/` path token compared as a placeholder; no baseline scenario name missing; every name absent from the baseline is a row of the table, whose columns the worked example names); write the baseline.
  Keep: no spec edited. Done when: the test passes on the untouched specs and fails on two fixtures: a sentence dropped; a `reworded` row whose new text is absent.
- [x] 1.2 Trial: shorten `workflow-definitions` · D-1 · D-2 · RISK-1 · small 0
  Files: `openspec/specs/workflow-definitions/spec.md`, the table of 1.1
  Steps: run `npx @fission-ai/openspec@2.4.2 validate workflow-definitions --type spec --strict`; apply D-2 (the trial: `inputs/shortening-trial/workflow-definitions.diff`); add a row per new name, written scenario and split sentence; run 1.1's test.
  Keep: D-2; `1.4.1` passes. Done when: the spec passes `2.4.2` strict and 1.1's test passes.
- [x] 1.3 to 1.29 Shorten two specs each · D-1 · D-2 · DEC-10 · small 0
  Files: the row's two `spec.md`, the table of 1.1
  Steps: as 1.2, for each.
  Keep: as 1.2. Done when: the two pass `2.4.2` strict and 1.1's test passes.
- [x] 1.30 Check the whole set · DEC-10 · small 0
  Files: none
  Steps: after 1.31, run `validate --all --strict` under `2.4.2` and under `1.4.1`.
  Keep: the pin. Done when: both exit 0 with no failed item.
- [x] 1.31 Re-base this change's deltas · D-17
  Files: the delta files under `specs/` of this change whose spec has a new-name row, three per brief
  Steps: add a `MODIFIED` entry for each split part whose words the EPIC changes; copy each new scenario into its requirement's `MODIFIED` block; drop an entry a split made a duplicate (`catalogue-governance`, "dependency edges"); validate the change under `2.4.2`, strict.
  Keep: the deltas' meaning. Done when: the command exits 0.

## 2. Stage 2: OpenSpec 2.4.2 everywhere

- [ ] 2.1 Raise the repository pin and refresh the generated skills · D-3 · DEC-10
  Files: `openspec/openspec-version.txt`, `.gitignore`; generated, never committed: `.agents/skills/`
  Steps: set `2.4.2`; ignore `.agents/`; run `npx @fission-ai/openspec@2.4.2 update`; read `git status` (spike 1); run `schema validate meaningfy`.
  Keep: `openspec/schemas/meaningfy/`, `openspec/config.yaml`. Done when: `make validate-spine` passes.
- [ ] 2.2 to 2.4 Raise the pin in the register, the scaffold and the scenario fixture, one each · DEC-10 · small 10
  Files, Steps: the task's row.
  Keep: other pins; every other template line. Done when: the row's test passes.
- [ ] 2.5 Add the lint rule for removed commands · D-4 · small 40
  Files: `tools/repo_lint/lint.py`, `tests/test_repo_lint_negative.py`, `tests/lint_fixtures/`
  Steps: tests first (`/opsx:propose` in a skill fails; the same text under `tests/`, in `mods/navigator/hook.ts` and in the guide's map section passes); add `no_opsx_commands`, advisory, with D-4's paths and exemptions.
  Keep: other rules. Done when: the lint tests pass.
- [ ] 2.6 to 2.12 Rename the commands in three files each · D-4 · small 0
  Files: the row's three files
  Steps: replace by D-4's map; for a generated page change its source and regenerate; `make bundles` after a skill.
  Keep: each sentence's meaning; body budgets; each changed template line joins `evidence/scaffold-diff.md`. Done when: the rule reports nothing for the three files.
- [ ] 2.13 Rename the runbook · D-4 · D-12 · small 0
  Files: `docs/practice/ai-coding/opsx-runbook.md` (moved to `openspec-runbook.md`), at most two pages that link to it (more: a new task from the lead)
  Steps: `git mv`; replace the commands; fix the links; update the documentation register.
  Keep: the runbook's steps. Done when: `make lint` passes.
- [ ] 2.14 State the pin and the command map in the guides · DEC-10 · small 30
  Files: `docs/development/upgrading-to-5.md`, `docs/development/spine.md`, `docs/environment/setup.md`
  Steps: add to the guide a section "Move to OpenSpec 2.4.2" (raise `OPENSPEC_VERSION`, run `openspec update`, D-4's map, shorten long requirements); change the two pin lines; correct `spine.md`'s note.
  Keep: the guide's other steps. Done when: `make lint` passes.
- [ ] 2.17 Raise the pin on the three bundle pages · DEC-10 · small 6
  Files: `docs/bundles/meaningfy-building/README.md`, `docs/bundles/meaningfy-devops/README.md`, `docs/bundles/meaningfy-navigator/README.md`
  Steps: change each hand-written `1.4.1`. Run before 2.16.
  Keep: other pins. Done when: `grep -rlw "1\.4\.1" docs skills dependencies.yaml README.md --exclude=package-lock.json` lists nothing.
- [ ] 2.15 Make the rule blocking · D-4 · small 5
  Files: `tools/repo_lint/lint.py`, `tests/test_repo_lint_negative.py`
  Steps: change the expected severity first; switch the rule.
  Keep: D-4's exemptions. Done when: `make lint` passes.
- [ ] 2.16 Record the scaffold comparison · D-18 · INV-3 · small 0
  Files: `evidence/scaffold-diff.md`
  Steps: scaffold a project from `v5.1.0` and one from the branch into two temporary folders; `diff -r`; record the command and each differing line under its allowed kind.
  Keep: no template edited. Done when: every differing line is a pin or a command name.

## 3. Stage 3: the architecture records

- [ ] 3.1 Copy the architecture component · D-5 · DEC-1
  Files: `architecture/` (copy of `skills/project-setup/assets/templates/architecture/`), `tools/repo_lint/lint.py`
  Steps: copy; fill the placeholders with `Skillery` and `skillery`; write `version: ~` unquoted in `architecture/antora.yml`; add `architecture` to `TOP_LEVEL_FOLDERS`.
  Keep: the template. Done when: `make lint` passes.
- [ ] 3.2 Add the check targets · D-5 · DEC-15 · small 25
  Files: `Makefile`, `tests/test_architecture_targets.py`, `.gitignore`
  Steps: tests first (each target exits 0 on the copied component; `check-records` exits 1 on an unknown relation and on a `present` row whose reader is not listed; `check-specs` exits 1 on a use case edited after projection; `test_projection_leaves_foreign_specs`); add `check-records`, `page-read`, `records-rdf`, `check-specs`, `specs-project` calling the template scripts with `.venv`'s Python (arguments: spike 6); `check-records` joins `validate`; ignore `build/`.
  Keep: no `QUALITY_VERSION`; `page-read` outside `validate`. Done when: the tests pass.
- [ ] 3.3 Wire the checks into the lint and CI · D-5 · small 10
  Files: `tools/repo_lint/lint.py`, `tests/test_repo_lint_negative.py`, `.github/workflows/validate.yml`
  Steps: tests first (a `build/` folder on disk passes the folder check; a `docs/node_modules/x/README.md` passes the lint); add `build` to the generated folders; each rule that walks `docs/` skips `_SKIP_DIRS`; add the `make check-records` step.
  Keep: the check for any other unknown folder. Done when: `make records-rdf`, then `make lint`, pass.
- [ ] 3.4 Write the driver rows · D-14 · DEC-16
  Files: `architecture/modules/architecture/examples/drivers.csv`
  Steps: one `draft` row per driver found in D-14's sources, `source` naming the file.
  Keep: no driver without a source. Done when: `make check-records` passes.
- [ ] 3.5 List the decision candidates · D-14 · DEC-16
  Files: `evidence/decision-candidates.md`
  Steps: per archived change whose `DEC-` still shapes the catalogue, one line: change, id, the decision in its words, C4 level. The lead shows the list to the owner once, at the stage's start.
  Keep: no decision reworded. Done when: the owner has marked which become records.
- [ ] 3.6 Write the decision rows and pages · D-14 · DEC-16
  Files, per brief (one brief per chosen decision): `…/examples/decisions.csv`, its page under `…/pages/decisions/`, `…/examples/drivers.csv`
  Steps: one `draft` row and one page, quoting the archived `DEC-` and naming its change; add the id to the `shapes` of the drivers it answers.
  Keep: the template's ADR-0001. Done when: `make check-records` passes.
- [ ] 3.7 Write the component and stakeholder rows and the readers list · D-14 · DEC-16 · small 20
  Files: `…/examples/components.csv`, `…/examples/stakeholders.csv`, `architecture/readers.txt`
  Steps: one component per bundle; three stakeholders; the owner as the one reader.
  Keep: no agent as reader. Done when: `make check-records` passes.
- [ ] 3.8 Move the architecture text into the index page · DEC-1
  Files: `architecture/modules/architecture/pages/index.adoc`, `docs/development/catalogue-architecture.md`, `docs/development/README.md`
  Steps: put the model, areas, agent roster and target structure into the page, keep its `include::` blocks; reduce the Markdown page to a pointer; update the register.
  Keep: the class diagram file. Done when: `make check-records` passes.
- [ ] 3.9 Repoint the two links to the agent roster · DEC-1 · small 2
  Files: `README.md`, `docs/development/agent-template.md`
  Steps: point each `catalogue-architecture.md#agent-roster` link at the index page.
  Keep: link text. Done when: `make validate` passes.

## 4. Stage 4: the use cases

- [ ] 4.1 Proof: convert UC-W18 · D-6 · D-7 · D-8
  Files: `architecture/use-cases/programming-partner-and-team-lead/spec.md`, its `catalogue.yaml`, `…/examples/use-cases.csv`
  Steps: `git mv`; apply D-8; move the four catalogue facts; add the `draft` row; run `make specs-project`, `make check-specs` and strict validation of the projected spec.
  Keep: every sentence. Done when: the three commands pass. A refusal changes D-8 before 4.2.
- [ ] 4.2 to 4.24 Convert one use case each, UC-W1 to UC-W24 without UC-W18, in number order · D-6 · D-7 · D-8 · small 0
  Files: `architecture/use-cases/<white-name-kebab>/spec.md`, its `catalogue.yaml`, `use-cases.csv`
  Steps: as 4.1; the folder name comes from the title; on `conflict` the folder takes `-use-case`.
  Keep: every sentence. Done when: `make specs-project`, `make check-specs` and `make check-records` pass.
- [ ] 4.25 Point the lint at the new home · D-6
  Files: `tools/repo_lint/lint.py`, `tests/test_repo_lint_negative.py`, `tests/lint_fixtures/`
  Steps: fixtures and tests first; change `USE_CASES_DIR`, the glob, `TOP_LEVEL_FOLDERS`, `_LINKABLE_TOPDIRS`; the three use-case rules read `catalogue.yaml`.
  Keep: the rules' meaning. Done when: `make lint` and the lint tests pass.
- [ ] 4.26 Point the generator and the template at the new home · D-6
  Files: `tools/skill_inventory.py`, `tests/test_skill_inventory.py`, `docs/development/use-case-template.md`
  Steps: test first; `collect_use_cases` reads `catalogue.yaml` and the body; reduce the template page to a pointer to the shipped form; `make skill-inventory`.
  Keep: the rendered page's content. Done when: the drift test passes.
- [ ] 4.27 Wire the projection check · D-5 · small 5
  Files: `Makefile`, `.github/workflows/validate.yml`
  Steps: delete the empty `use-cases/`; `check-specs` joins `validate` and the workflow.
  Keep: the existing specs. Done when: `make validate` passes and strict validation has no failed item.

## 5. Stage 5: the Antora site

- [ ] 5.1 Add the site scaffold · DEC-11 · D-12
  Files: `docs/antora.yml`, `docs/antora-playbook.yml`, `docs/antora-playbook.local.yml`; copied unchanged: `docs/supplemental-ui/`, `docs/stage_use_cases.py`, `docs/package.json`; generated: `docs/package-lock.json`; until 5.3 and 5.9, a stub ROOT `nav.adoc` and `index.adoc` that link only to each other
  Steps: copy from `templates/docs/`; fill the placeholders; write `version: ~` unquoted; `npm install --prefix docs`; add an empty `supplemental-ui/.nojekyll` (spike 6).
  Keep: the templates and their Antora versions; the root `package.json`. Done when: in a clone of the branch, `npx --prefix docs antora --log-failure-level=warn docs/antora-playbook.local.yml` exits 0.
- [ ] 5.2 Rehearse the conversion on all pages · DEC-12 · D-11 · RISK-2 · small 0
  Files: `evidence/conversion.md`
  Steps: adapt `inputs/kramdoc-trial/` (image, commands, `fix.py`) to D-12's paths; run it on the 99 pages in a temporary folder; record commands, script, each defect and the map of old to new anchors.
  Keep: the tree clean. Done when: the rehearsal's strict build exits 0 and the evidence holds all four.
- [ ] 5.3 Convert the pages in one run · DEC-12 · D-11 · D-12
  Files: every page under `docs/` outside `docs/rules/` and `usage-reports/` (converted), `evidence/conversion.md`
  Steps: from a clean tree run 5.2's commands by D-12; links between pages become `xref:`, anchors follow 5.2's map, links to files outside the site GitHub addresses; build strict; hand-fix only rejected pages and list each.
  Keep: wording; 99 pages in, 99 out. Done when: the strict local build passes and `find docs -name '*.md'` lists only `docs/rules/` and `usage-reports/`.
- [ ] 5.4 to 5.7 Make the renderers of `tools/skill_inventory.py` write AsciiDoc, one group each: helpers; map and use cases; bundles; home, chooser, practice and roles · DEC-13
  Files: `tools/skill_inventory.py`, `tests/test_skill_inventory.py` (5.6 also `tests/test_bundle_pages_text.py`)
  Steps: tests first; change the row's functions; a generated-file marker is `// GENERATED: …`.
  Keep: every generated row, edge and fact. Done when: the row's check passes.
- [ ] 5.8 Make the artefact overview write AsciiDoc · DEC-13 · small 30
  Files: `tools/artefact_overview.py`, `tests/test_artefact_overview.py`
  Steps: test first; change the renderer and its output path.
  Keep: the registry read. Done when: `make artefact-overview` writes and its test passes.
- [ ] 5.9 Generate the menu · D-10
  Files: `tools/skill_inventory.py`, `tests/test_skill_inventory.py`; generated: `docs/modules/ROOT/nav.adoc`
  Steps: test first (every page once; sections in a fixed order; an entry for the architecture index, decisions and use cases); add the output.
  Keep: no hand-written entry. Done when: the drift test passes.
- [ ] 5.10 Build with Antora · DEC-11
  Files: `Makefile`, `.github/workflows/validate.yml`, `tests/test_docs_site.py`
  Steps: tests first (a broken `xref` fails `make build-docs`; it passes when run in a linked worktree); `build-docs` copies the files of `git ls-files -co --exclude-standard` to a `mktemp` folder, links `docs/node_modules` into it, commits there and builds (spike 6) with `--log-failure-level=warn --to-dir` the checkout's `.gates/site`; `install` and the workflow run `npm ci --prefix docs`.
  Keep: `build-docs` inside `validate`. Done when: the tests and `make build-docs` pass in this worktree.
- [ ] 5.11 Remove MkDocs · DEC-11 · small 0
  Files: removed: `mkdocs.yml`, `tools/docs_site/hook.py`, `requirements-docs.txt`
  Steps: delete the three; remove their mentions from `Makefile`.
  Keep: `tools/docs_site/publish.py`. Done when: `make build-docs` passes.
- [ ] 5.12 Publish a version with Antora · D-9 · DEC-14
  Files: `tools/docs_site/publish.py`, `tests/test_docs_site.py`, `.github/workflows/releases.yml`
  Steps: tests first, on spike 3's layouts (deploy copies a built folder to `<version>/`; `latest` moves to the newest version; `5.1.0/` stays byte-equal; an older version published again leaves `latest` and the newest entry; a tag with no `docs/antora.yml` exits 1); change `deploy` and the job, which clones the tag.
  Keep: `source-ref`; the `gh-pages` layout and its root `.nojekyll`. Done when: the tests pass and a dry run on a copy of `gh-pages` leaves `5.1.0/` unchanged.
- [ ] 5.13 Show the versions in the site header · D-9 · RISK-7 · small 30
  Files: `docs/supplemental-ui/partials/header-content.hbs`, `docs/supplemental-ui/css/site.css`
  Steps: list the versions of `versions.json`; build; open the page. If the partial cannot read the file, one link to `5.1.0` on the home page, logged.
  Keep: the scaffold's templates. Done when: the built home page links to `5.1.0`.
- [ ] 5.14 Make the lint read AsciiDoc pages · D-13
  Files: `tools/repo_lint/lint.py`, `tests/test_repo_lint_negative.py`, `tests/lint_fixtures/`
  Steps: first one `.adoc` fixture per rule that read a page under `docs/`; `_iter_text_files` yields `.adoc`.
  Keep: each rule's meaning. Done when: the lint tests pass.
- [ ] 5.15 Teach the link check the new targets · D-13
  Files: as 5.14
  Steps: fixtures first (a Markdown link to a missing `.adoc` fails, to an existing one passes; an `xref` to an anchor its page lacks fails); change `broken_links`.
  Keep: the check on Markdown-to-Markdown links. Done when: the lint tests pass.
- [ ] 5.16 Point the documentation register at the new paths · D-12
  Files: as 5.14, and the register in `pages/development/index.adoc`
  Steps: fixture first; `doc_register_complete` reads `.adoc` paths; rewrite the register's paths.
  Keep: every registered page. Done when: the lint tests pass.
- [ ] 5.17 Add the single-source rule for records · INV-4 · DEC-1 · small 40
  Files: as 5.14
  Steps: fixtures first (a hand-written page under `docs/` where a heading or the first cell of a table row starts with an id of the use case, decision or driver table fails; one that cites an id in prose passes; a generated view passes); add `record_single_source`.
  Keep: citing is allowed. Done when: the lint tests and `make lint` pass.
- [ ] 5.18 to 5.51 Repoint `docs/….md` paths in three files each · D-12 · D-13 · small 0
  Files: the files beside the task's number in `inputs/path-files.txt`
  Steps: replace each path by D-12, and an anchor after it by 5.2's map; in a test, the expected path; a use case file is edited at its new place, then `make specs-project`; `make bundles` after a skill or agent.
  Keep: link text; test intent; `AGENTS.md` under its size limit. Done when: the link check reports nothing for the files and their own tests pass (the tools' tests after 5.51).
- [ ] 5.52 to 5.58 Repoint the page paths in three living specs each · D-20 · small 0
  Files: the files beside the task's number in `inputs/path-files.txt`
  Steps: change each path by D-12, in place.
  Keep: every other word (`git diff --word-diff` shows path tokens only). Done when: both strict validations and 1.1's test pass.

## 6. Stage 6: the site for two readers

- [ ] 6.1 Add the audience key · D-16 · DEC-3
  Files: `bundles.yaml`, `tools/bundle_gen/gen.py`, `tests/test_bundle_gen.py`
  Steps: test first (a missing or unknown value fails); add the key by `inputs/analysis.md` section 4.
  Keep: bundle membership. Done when: `make bundles` passes.
- [ ] 6.2 Group the role list, the chooser and the menu by audience · D-16 · D-10 · DEC-3
  Files: `tools/skill_inventory.py`, `tests/test_skill_inventory.py`
  Steps: tests first (each of the three has a technical and a business group; an `all` bundle is in both); change `render_home_roles`, `render_chooser` and the menu output.
  Keep: every role and bundle once per group. Done when: the drift test passes.
- [ ] 6.3 Split the use-case view in two · D-16 · DEC-3
  Files: as 6.2
  Steps: tests first (the user view, `pages/use-cases/index.adoc`, shows trigger, success guarantee and start line (D-16) by audience and area, and "not yet available" for a `missing` one; the gap map is `pages/development/use-case-gap-map.adoc`); add the two outputs.
  Keep: one source, the use case files (INV-4). Done when: the drift test passes.
- [ ] 6.4 Draw one diagram per bundle · DEC-8
  Files: as 6.2
  Steps: test first (no diagram above 40 edges; the two large ones gone); change `render_map` and `render_relations`; the map's page is `architecture/modules/architecture/pages/catalogue-map.adoc`.
  Keep: the facet tables. Done when: the drift test passes.
- [ ] 6.5 Explain agents, bots and workflows on the practice page · DEC-8
  Files: as 6.2, and `docs/modules/ROOT/pages/practice/index.adoc`
  Steps: test first (one mermaid per workflow file); add the renderer; write the short text from `inputs/analysis.md` section 2.
  Keep: nothing the analysis marks inferred. Done when: the drift test passes.
- [ ] 6.6 Move `executive-communication` to core · D-15 · DEC-2
  Files: `bundles.yaml`, `tests/test_bundle_gen.py`, `CHANGELOG.md`
  Steps: test first (devops resolves with no `meaningfy-consulting`); move the skill; drop the devops `requires`; the breaking line; `make bundles`; `make skill-inventory`.
  Keep: sales requires consulting. Done when: the test and `make bundles` pass.
- [ ] 6.7 Correct the two pages that name the old requirement · DEC-2 · small 4
  Files: `docs/modules/ROOT/pages/bundles/meaningfy-devops/index.adoc`, `docs/modules/ROOT/pages/environment/setup.adoc`
  Steps: remove "Requires meaningfy-consulting" from the first and the install order from the second.
  Keep: the other requirements. Done when: `grep -rn meaningfy-consulting` on the devops page's folder lists nothing.
- [ ] 6.8 Add the operating systems table · DEC-3 (delta `user-documentation`) · small 25
  Files: `docs/modules/ROOT/pages/environment/setup.adoc`
  Steps: one table from `inputs/analysis.md` section 6: both, differs, untested.
  Keep: "untested" where no run exists. Done when: the build passes.
- [ ] 6.9 Delete the philosophy page · DEC-7 · small 0
  Files: `docs/modules/ROOT/pages/practice/philosophy/` (removed), the register
  Steps: delete; drop its register row.
  Keep: other practice pages. Done when: the page is gone and the register names no missing page.
- [ ] 6.10 Move the glossary under Bundles · DEC-6 · small 0
  Files: `docs/modules/ROOT/pages/bundles/glossary.adoc`, `tools/skill_inventory.py`, `tests/test_skill_inventory.py`
  Steps: `git mv`; test first for the generated link; change it.
  Keep: the 43 terms. Done when: the drift test passes.
- [ ] 6.11 Delete future features and point the lint at the roadmap · DEC-4
  Files: `tools/repo_lint/lint.py`, `tests/test_repo_lint_negative.py`, `openspec/roadmap.yaml`
  Steps: fixture first (a `partial` use case whose `change` is not in the roadmap fails); move the open rows to `roadmap.yaml`; change `use_case_changes_registered`; delete the page.
  Keep: finished rows stay out. Done when: the lint tests and `make roadmap` pass.
- [ ] 6.12 Reduce the engineering standards to one page · DEC-5
  Files: `docs/modules/ROOT/pages/practice/engineering-standards/index.adoc` (the other pages of its folder removed)
  Steps: write the table of concern to owning skill from `inputs/analysis.md` section 10; delete the other pages.
  Keep: no rule restated. Done when: the folder holds the one page.
- [ ] 6.13 to 6.28 Repoint or remove the links to the four moved or deleted pages, three candidate files each · DEC-4 to DEC-7 · small 0
  Files: the files beside the task's number in `inputs/link-holders.txt`
  Steps: where the file links to the page, repoint it (glossary, engineering standards) or remove the link (philosophy, future features); a generated page through its generator; `make bundles` after a skill.
  Keep: a mere mention of the word; a removed template line joins `evidence/scaffold-diff.md`. Done when: the link check reports nothing for the files; after 6.28, `make validate` passes.

## 7. Stage 7: close

- [x] 7.1 Run the baseline cold read · DEC-3 · small 0
  Files: `evidence/cold-read.md`
  Steps: the Success measure's five tasks on the published 5.1.0 site, by `adversarial-reader`; record the pages opened per task. Run before stage 1.
  Keep: no hint. Done when: five results are recorded.
- [ ] 7.2 Say in the upgrade guide where skillery stands · DEC-15 · small 15
  Files: `docs/modules/ROOT/pages/development/upgrading-to-5.adoc`, `CHANGELOG.md`
  Steps: one paragraph (skillery keeps the architecture and its checks, not the tier); the CHANGELOG entry with the breaking lines (command names, the moved skill, the site addresses).
  Keep: the guide's steps. Done when: `make validate` passes.
- [ ] 7.3 The owner reads the records back · DEC-16
  Files: the tables under `architecture/modules/architecture/examples/`, `openspec/architecture-read-back.txt`
  Steps: the lead stops and asks; after the reading, set `read_by`, `read_on` and `present` on the rows read; the owner runs `make page-read READER="<name>"`.
  Keep: no agent runs `page-read`. Done when: `make check-records` passes with a `present` driver, decision, component and 24 use cases.
- [ ] 7.4 Run the cold read and the demo · DEC-3 · small 0
  Files: `evidence/cold-read.md`
  Steps: the five tasks on the built site; the Success measure's five checks; the owner's demo.
  Keep: `--strict`. Done when: each task takes at most three pages and the owner accepts.
- [ ] 7.5 Remove the shortening guard · D-19 · small 0
  Files: `tests/test_spec_shortening.py` (removed)
  Steps: delete the test.
  Keep: the table and the baseline, as evidence. Done when: `make validate` passes.

## Roadmap

Stage 0 is task 7.1 alone. Each stage is one pull request into `develop`.

- [x] 7.1
- [x] 1.1, 1.2, 1.3 to 1.29, 1.31, 1.30
- [ ] 2.1 to 2.5, 2.6 to 2.12, 2.13 to 2.15, 2.17, 2.16
- [ ] 3.1 to 3.9
- [ ] 4.1, 4.2 to 4.24, 4.25, 4.26, 4.27
- [ ] 5.1 to 5.17, 5.18 to 5.51, 5.52 to 5.58
- [ ] 6.1 to 6.12, 6.13 to 6.28
- [ ] 7.2 to 7.5

Tests written and rewritten, by task, and the CI lane that still runs each: `inputs/task-batches.md`.

## Verification

`make validate` exits 0, the Success measure's five checks meet their targets, and the cold read
and the owner's demo are accepted.
