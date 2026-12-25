> Derives from: the EPIC `own-code-repository-tools` in `proposal.md`

One pull request per stage, stages in order; delivery starts only after `own-code-architecture` is
archived. `EV` is `openspec/changes/own-code-repository-tools/evidence`. `LISTS` is the two root
settings files of `own-code-gate` that hold the Ruff and mypy lists (names confirmed in 1.1).
`QA` (D-5): the task first deletes from `LISTS` the debt entries of its files (a task for named
rules: those rule codes), fixes until `ruff check <files>` and `mypy <files>` report nothing, and
commits the deletion with the fix; `LISTS` comes beside each task's files. For a test file `QA`
is Ruff only: its mypy section stays (A-4). Before each stage's pull request the lead runs D-2 on base and head and writes
`EV/compare-<stage>.md`; a row that differs sends the stage back. Impact: none run at planning
(RISK-9); 1.1 runs it and the lead copies a task's lines into its brief. Stage 5 holds the
riskiest task (5.2). "Entry" means a debt entry of a file, never a lasting line of the template
(A-1). A file with an entry that no task names (none at planning) joins its stage's last cleaning
task.

## 1. Stage 1: baseline, and the method on the single-file tools

- [ ] 1.1 Re-measure the baselines and confirm the assumptions · D-1 · DEC-5
  Files: `EV/baseline.md`
  Steps: 1. Count the debt entries of `LISTS`, and the files that have one, per area of design.md's Context table and per test group, and write the table with them. 2. Write for A-1 to A-8 "holds" or "fails" with the evidence. 3. Run `npx gitnexus analyze --skip-agents-md`, then `impact` upstream on `_bundle_list`, `_frontmatter`, `_skill_paths`, `lint.main` and each name `lead-precheck.py` uses from `tools.roadmap.derive`; write at most ten lines per task. 4. On a failed assumption or a HIGH or CRITICAL result: stop, log it, and return the PLAN to the planner.
  Reuses: the gate's pinned Ruff and mypy; no script.
  Keep: no other file changes. Done when: every row has a number and every assumption a verdict.
- [ ] 1.2 Add the test that holds the import set · INV-4 · DEC-1 · small 0
  Files: `tests/test_tools_imports.py`
  Steps: write a test that parses each tracked `tools/**/*.py` with `ast` and fails on an absolute import whose first name is not in `sys.stdlib_module_names`, `tools`, `yaml`, `jsonschema` or `referencing`.
  Reuses: new, because no test holds INV-4.
  Keep: no product file. Done when: it passes, and fails with `import pydantic` added to one file by hand.
- [ ] 1.3 Add `tools/config_resolver.py` · D-6 · D-10 · DEC-1 · small 15
  Files: `tools/config_resolver.py`, `tests/test_config_resolver.py`, `architecture/modules/architecture/examples/components.csv`
  Steps: 1. Write tests for `environment`, `require` (same `KeyError` as `os.environ[name]`) and `optional`. 2. Write the three functions. 3. Add one `draft` row to `components.csv`: a copy of C-26 with `tools/config_resolver.py` added to `package` (D-10).
  Reuses: new, because the settings exempt this file name from `TID251` (A-3) and no module reads the environment for others; the row form of `own-code-architecture` D-5.
  Keep: no class, no caching, no default values of its own; row C-26 itself unchanged, no `read_by` written. Done when: `QA`, the tests and `make check-records` pass.
- [ ] 1.4 Clean `pr_trace.py` and `spine_ids.py` · D-4 · D-5 · D-6 · DEC-1 · DEC-4 · small 10
  Files: `tools/pr_trace.py`, `tools/spine_ids.py`, `tests/test_pr_trace_present.py`
  Steps: 1. Apply D-4. 2. Apply D-5; the environment read becomes `require("GITHUB_EVENT_PATH")`.
  Reuses: `tools/config_resolver.py`; skills `refactoring`, `working-effectively-with-legacy-code`.
  Keep: output and exit codes; no existing test edited (D-3). Done when: `QA` is clean and the files' tests pass.
- [ ] 1.5 Confirm area 1 left the lists · D-9 · DEC-5 · small 0
  Files: `LISTS`, `CHANGELOG.md`, `EV/compare-1.md`
  Steps: 1. Search `LISTS` for each file of the area; delete an entry a task left by mistake, and write each entry kept under D-9 with rule and reason. 2. Add one changelog line.
  Reuses: the lists of `own-code-gate`.
  Keep: no entry added, no rule switched off. Done when: `LISTS` names no file of the area but D-9's, and `make validate` passes.

## 2. Stage 2: packaging and generators

- [ ] 2.1 Test the untested lines that carry a finding in area 2 · D-4 · DEC-4
  Files: `tests/test_skill_inventory_present.py`, `tests/test_bundle_gen_present.py`, `tests/test_generators_present.py`
  Steps: run D-4 on each file of the area; write a test per missed line that has a Ruff finding or a type error, or sits in a function flagged as too complex.
  Reuses: the fixtures of `tests/test_skill_inventory.py`, `tests/test_bundle_gen.py`, `tests/test_artefact_overview.py`, `tests/test_docs_site.py`.
  Keep: no product file. Done when: each such line is run by a test, or `EV/compare-2.md` names it as left unchanged.
- [ ] 2.2 Clean `skill_inventory.py` · D-5 · DEC-1 · DEC-4
  Files: `tools/skill_inventory.py`
  Steps: apply D-5 (18 Ruff findings, 62 type errors at planning).
  Reuses: its dataclasses and constants as they are.
  Keep: the bytes of the catalogue map; the names `lint.py` imports (`_UC_BODY`, `GITHUB`, `USE_CASE_STATUSES`, `USE_CASES_DIR`). Done when: `QA` is clean and `make skill-inventory` changes no file.
- [ ] 2.3 Clean `bundle_gen` · D-5 · DEC-1 · DEC-4
  Files: `tools/bundle_gen/gen.py`, `tools/bundle_gen/__main__.py`
  Steps: apply D-5; `_link_errors` is split into private functions.
  Reuses: `gen.load` and `CORE_BUNDLE` as they are.
  Keep: the bytes of `bundles/`, the marketplace file and the setup manifest. Done when: `QA` is clean and `make bundles` changes no file.
- [ ] 2.4 Clean the other generators · D-5 · DEC-1 · DEC-4
  Files: `tools/artefact_overview.py`, `tools/docs_site/publish.py`, `tools/setup_manifest.py`
  Steps: apply D-5.
  Reuses: no new helper.
  Keep: the bytes of the artefact overview and the manifest. Done when: `QA` is clean and `make artefact-overview bundles` changes no file.
- [ ] 2.5 Confirm area 2 left the lists · D-9 · DEC-5 · small 0
  Files: `LISTS`, `CHANGELOG.md`
  Steps: as 1.5, into this stage's `EV/compare-<stage>.md`.
  Reuses: the lists of `own-code-gate`.
  Keep: as 1.5. Done when: as 1.5.

## 3. Stage 3: the scenario tools

- [ ] 3.1 Test the untested lines that carry a finding in area 3 · D-4 · DEC-3 · DEC-4
  Files: `tests/test_scenarios_present.py`, `tests/test_triggers_present.py`, `tests/test_uploads_present.py`
  Steps: as 2.1; a line that needs a paid model or the network gets no test and is named in `EV/compare-3.md`.
  Reuses: the fakes of the existing scenario, trigger and Langfuse tests.
  Keep: no product file; no model or network call. Done when: as 2.1.
- [ ] 3.2 Move the exceptions of `scenarios/` and clean `home.py` and `layout.py` · D-5 · DEC-1
  Files: `tools/scenarios/exceptions.py`, `tools/scenarios/home.py`, `tools/scenarios/layout.py`
  Steps: 1. Create the module with `HomeError`, `LoginMissing`, `LoginExpired`, `LayoutError`. 2. Import them back into their old modules by name. 3. Apply D-5.
  Reuses: new module, because DEC-1 asks one exceptions module per package.
  Keep: each class importable from its old module; base classes and messages. Done when: `QA` is clean and the tests pass.
- [ ] 3.3 Clean `approvals.py` and `compare.py` · D-5 · DEC-1 · DEC-4
  Files: `tools/scenarios/approvals.py`, `tools/scenarios/compare.py`, `tools/scenarios/exceptions.py`
  Steps: 1. Move `Refused` to the exceptions module. 2. Apply D-5.
  Reuses: `Policy` for `compare`'s grouped arguments.
  Keep: no caller outside the module changes its call. Done when: as 3.2.
- [ ] 3.4 Clean `run.py`, `session.py` and `commands.py` · D-5 · D-6 · DEC-4
  Files: `tools/scenarios/run.py`, `tools/scenarios/session.py`, `tools/scenarios/commands.py`
  Steps: apply D-5; the default of `Deps.env` becomes `environment`.
  Reuses: `Deps`; `tools/config_resolver.py`.
  Keep: as 3.3. Done when: as 3.2.
- [ ] 3.5 Clean `record.py`, `measure.py` and `baseline.py` · D-5 · DEC-4
  Files: `tools/scenarios/record.py`, `tools/scenarios/measure.py`, `tools/scenarios/baseline.py`
  Steps: apply D-5.
  Reuses: no new helper.
  Keep: the written record lines. Done when: as 3.2.
- [ ] 3.6 Clean `upload.py`, `affected.py` and `scenario_run.py` · D-5 · DEC-4
  Files: `tools/scenarios/upload.py`, `tools/scenarios/affected.py`, `tools/scenario_run.py`
  Steps: apply D-5.
  Reuses: no new helper.
  Keep: the request bodies and the command line. Done when: as 3.2.
- [ ] 3.7 Clean the trigger tools and `langfuse_route.py` · D-5 · D-6 · DEC-4
  Files: `tools/trigger_run.py`, `tools/trigger_upload.py`, `tools/langfuse_route.py`
  Steps: apply D-5; each environment read goes through `require` or `optional`.
  Reuses: `tools/config_resolver.py`.
  Keep: the `KeyError` on a missing variable; the request bodies. Done when: as 3.2.
- [ ] 3.8 Add `tools/exceptions.py` with `PostRefused` · D-5 · D-10 · DEC-1
  Files: `tools/exceptions.py`, `tools/langfuse_route.py`, `architecture/modules/architecture/examples/components.csv`
  Steps: 1. Create the module with `PostRefused`; import it back into `langfuse_route.py` by name. 2. Add one `draft` row to `components.csv`: a copy of C-19 with `tools/exceptions.py` added to `package` (D-10).
  Reuses: new module, because DEC-1 asks one per package and the single-file tools form one; the row form of `own-code-architecture` D-5.
  Keep: `langfuse_route.PostRefused` is the same class object and still extends `SystemExit`; row C-19 itself unchanged, no `read_by` written. Done when: as 3.2, and `make check-records` passes.
- [ ] 3.9 Clean `outcome_upload.py` and move `Refused` · D-5 · D-6 · DEC-1 · DEC-4
  Files: `tools/outcome_upload.py`, `tools/exceptions.py`
  Steps: 1. Move `Refused` to `tools/exceptions.py` with D-5's alias rule; import it back by name. 2. Apply D-5; the environment reads go through `tools/config_resolver.py`, imported after the path insert.
  Reuses: `tools/exceptions.py`; `tools/config_resolver.py`.
  Keep: `outcome_upload.Refused` importable. Done when: as 3.2, and `grep -rnE '^class \w+\(.*(Exception|Error|SystemExit)' tools/scenarios tools/*.py` names only `exceptions.py` files.
- [ ] 3.10 Confirm area 3 left the lists · D-9 · DEC-5 · small 0
  Files: `LISTS`, `CHANGELOG.md`
  Steps: as 1.5, into this stage's `EV/compare-<stage>.md`.
  Reuses: the lists of `own-code-gate`.
  Keep: as 1.5. Done when: as 1.5.

## 4. Stage 4: `repo_lint` cleaned in place

- [ ] 4.1 Test the untested lines that carry a finding in `repo_lint` · D-4 · DEC-4
  Files: `tests/test_repo_lint_present.py`
  Steps: 1. As 2.1. 2. For each check function that 4.2 to 4.7 will edit, in `lint.py` and in the modules of `checks/`, first the nine flagged as too complex, write a test that asserts the whole returned list, equal, on a tree where the check fires (D-4).
  Reuses: the tree builders of `tests/test_repo_lint_negative.py`.
  Keep: no product file. Done when: as 2.1, and each such function has a whole-message test that passes on the base.
- [ ] 4.2 Split the too-complex functions of `lint.py` · D-5 · DEC-4
  Files: `tools/repo_lint/lint.py`
  Steps: extract private functions from each function Ruff reports under `C901` or `PLR0912`.
  Reuses: the helpers of the read layer.
  Keep: every message and its order; `ALL_CHECKS`. Done when: `QA` for those rules is clean and the lint's tests, 4.1's included, pass unchanged.
- [ ] 4.3 Remove the other Ruff findings of `lint.py` · D-5 · DEC-1
  Files: `tools/repo_lint/lint.py`
  Steps: apply D-5 to the rest (magic values, `B905`, `E741`, imports).
  Reuses: the constants at the top of the file.
  Keep: as 4.2. Done when: `QA` for every Ruff rule of the file is clean, or D-9 names the rest.
- [ ] 4.4 Type `lint.py` · D-5 · DEC-1
  Files: `tools/repo_lint/lint.py`
  Steps: apply D-5's annotation row.
  Reuses: `CheckResult`, `Finding`.
  Keep: no runtime change. Done when: `QA` of the file is clean.
- [ ] 4.5 Move the exceptions of `repo_lint` and clean `contract.py` · D-5 · D-6 · DEC-1
  Files: `tools/repo_lint/exceptions.py`, `tools/repo_lint/contract.py`, `tools/repo_lint/checks/contract_checks.py`
  Steps: 1. Create the module with `RegistryError` and `CatalogueError`; import them back. 2. Apply D-5; the date read becomes `optional("REPO_LINT_DATE")`.
  Reuses: new module (DEC-1); `tools/config_resolver.py`.
  Keep: `contract.py` imports no lint code (`tests/test_lint_contract.py`); the JSON bytes. Done when: as 3.2.
- [ ] 4.6 Clean `agents.py`, `plan_shape.py` and `skill_types.py` · D-5 · DEC-4
  Files: `tools/repo_lint/checks/agents.py`, `tools/repo_lint/checks/plan_shape.py`, `tools/repo_lint/checks/skill_types.py`
  Steps: apply D-5.
  Reuses: no new helper.
  Keep: each finding's file, message and fix. Done when: `QA` is clean and `tests/test_lint_fixtures.py` passes.
- [ ] 4.7 Clean `workflow_contract.py` · D-5 · DEC-4
  Files: `tools/repo_lint/checks/workflow_contract.py`
  Steps: apply D-5; `workflow_schema` is split.
  Reuses: no new helper.
  Keep: as 4.6. Done when: as 4.6.
- [ ] 4.8 Confirm `repo_lint` left the lists · D-9 · DEC-5 · small 0
  Files: `LISTS`, `CHANGELOG.md`
  Steps: as 1.5, into this stage's `EV/compare-<stage>.md`.
  Reuses: the lists of `own-code-gate`.
  Keep: as 1.5. Done when: as 1.5.

## 5. Stage 5: the split of `lint.py`, alone (riskiest: 5.2)

Tasks 5.2 to 5.8 move bodies unchanged and edit `tools/repo_lint/lint.py`; they run in order. After 5.8 the lead runs D-7's body command on base and head into `EV/compare-5.md`.

- [ ] 5.1 Add the name test · D-7 · INV-2 · DEC-4 · small 0
  Files: `tests/test_repo_lint_names.py`
  Steps: write a test holding every name of `vars(tools.repo_lint.lint)` that is no dunder and no imported module, taken from the stage's base; it asserts each is an attribute and each of `ALL_CHECKS` and `ADVISORY_CHECKS` keeps its `__name__` and order. A name holding the retired word is written split in two.
  Reuses: the form of `LEGACY_NAMES` and the split name in `tests/test_lint_contract.py`.
  Keep: no product file. Done when: it passes on the base.
- [ ] 5.2 Move the read layer to `reading.py` · D-7 · DEC-1 · DEC-4
  Files: `tools/repo_lint/reading.py`, `tools/repo_lint/lint.py`
  Steps: 1. Move the constants and the functions of the section "read layer". 2. Re-export each from `lint.py`.
  Reuses: the six modules of `checks/` keep `lint.<name>`.
  Keep: `reading.py` imports neither `lint` nor `checks`; no test edited. Done when: 5.1's test, the lint's tests and `make lint` pass.
- [ ] 5.3 Move the skill-file and catalogue checks · D-7 · DEC-1
  Files: `tools/repo_lint/checks/skill_files.py`, `tools/repo_lint/checks/catalogue.py`, `tools/repo_lint/lint.py`
  Steps: move the functions D-7 names for the two modules; re-export.
  Reuses: `reading.py`.
  Keep: bodies and order. Done when: as 5.2, and each new module imports first in a fresh interpreter.
- [ ] 5.4 Move the bundle and link checks · D-7 · DEC-1
  Files: `tools/repo_lint/checks/bundles.py`, `tools/repo_lint/checks/links.py`, `tools/repo_lint/lint.py`
  Steps: as 5.3; `normalize_spec_links` moves with the link checks and `main` still calls it.
  Reuses: `reading.py`.
  Keep: as 5.3. Done when: as 5.3, and `make fix-spec-links` changes no file.
- [ ] 5.5 Move the lean-standard and ownership checks · D-7 · DEC-1
  Files: `tools/repo_lint/checks/lean.py`, `tools/repo_lint/checks/ownership.py`, `tools/repo_lint/lint.py`
  Steps: as 5.3.
  Reuses: `reading.py`.
  Keep: as 5.3; `_prose_size` importable from `lint`. Done when: as 5.3.
- [ ] 5.6 Move the foundation and agent-standard checks · D-7 · DEC-1
  Files: `tools/repo_lint/checks/foundation.py`, `tools/repo_lint/checks/agent_standard.py`, `tools/repo_lint/lint.py`
  Steps: as 5.3.
  Reuses: `reading.py`.
  Keep: as 5.3; the names `checks/agents.py` reads through `lint`. Done when: as 5.3.
- [ ] 5.7 Move the role-inventory checks · D-7 · DEC-1
  Files: `tools/repo_lint/checks/role_inventory.py`, `tools/repo_lint/lint.py`, `tests/test_repo_lint_budget.py`
  Steps: 1. As 5.3. 2. Retarget the three patches of `_bundle_list` to `checks.role_inventory`.
  Reuses: `reading.py`.
  Keep: as 5.3; nothing else in the test changes. Done when: as 5.3.
- [ ] 5.8 Move the retired-name checks and leave `lint.py` as the entry point · D-7 · DEC-1
  Files: `tools/repo_lint/checks/retired.py`, `tools/repo_lint/lint.py`, `tools/repo_lint/checks/__init__.py`
  Steps: 1. As 5.3; add `tools/repo_lint/checks/retired.py` to the allowed paths of the retired-name check. 2. Check that `lint.py` defines only `main`, the three tuples and any function D-9 kept listed. 3. State both result shapes in the docstring of `checks/__init__.py`.
  Reuses: `reading.py`.
  Keep: `python -m tools.repo_lint` and `tools.repo_lint.lint.main`; no other allowed path changes. Done when: `grep -c '^def ' tools/repo_lint/lint.py` prints 1 plus the functions `EV/compare-4.md` names, and `make validate` passes.
- [ ] 5.9 Correct the pages that say where a check lives · D-7 · small 0
  Files: `docs/modules/ROOT/pages/development/governance.adoc`, `docs/modules/ROOT/pages/development/agent-template.adoc`, `docs/modules/ROOT/pages/development/agent-skills-spec.adoc`
  Steps: change only a sentence the split made false.
  Reuses: none.
  Keep: every other sentence. Done when: `make build-docs` passes.
- [ ] 5.10 Correct the two other texts that name `lint.py` · D-7 · small 0
  Files: `docs/modules/ROOT/pages/bundles/meaningfy-navigator/navigator.adoc`, `skills/test-strategy/references/inventory.md`, `CHANGELOG.md`
  Steps: as 5.9; add one changelog line; then `gh pr list` and merge only when no other open pull request edits `lint.py`.
  Reuses: none.
  Keep: the skill's prose stays within 24 KB. Done when: `make validate` passes.

## 6. Stage 6: `roadmap`

- [ ] 6.1 Test the untested lines that carry a finding in `roadmap` · D-4 · DEC-4
  Files: `tests/test_roadmap_present.py`
  Steps: as 2.1.
  Reuses: the fixtures of `tests/test_roadmap.py`.
  Keep: no product file. Done when: as 2.1.
- [ ] 6.2 Move `RoadmapError` and clean `derive.py` · D-5 · DEC-1 · DEC-4
  Files: `tools/roadmap/exceptions.py`, `tools/roadmap/derive.py`
  Steps: 1. Create the module; import the class back with a relative import. 2. Apply D-5 with its `tools/roadmap` row.
  Reuses: new module (DEC-1); `Changes`, `Position`, `Stage`.
  Keep: every name `lead-precheck.py` and `portfolio/adapters/roadmap.py` use; `derive.RoadmapError`. Done when: `QA` at Python 3.10 is clean; `tests/test_lead_precheck.py` and the roadmap tests pass unchanged.
- [ ] 6.3 Clean `cli.py`, `diagrams.py` and `page.py` · D-5 · DEC-4
  Files: `tools/roadmap/cli.py`, `tools/roadmap/diagrams.py`, `tools/roadmap/page.py`
  Steps: apply D-5.
  Reuses: no new helper.
  Keep: the bytes of the roadmap page; the command line. Done when: `QA` at Python 3.10 is clean and `make roadmap` changes no file.
- [ ] 6.4 Clean `queue.py` · D-5 · DEC-4
  Files: `tools/roadmap/queue.py`
  Steps: apply D-5.
  Reuses: `Item`, `Queue`.
  Keep: the queue's output. Done when: as 6.3.
- [ ] 6.5 Confirm `roadmap` left the lists · D-9 · DEC-5 · small 0
  Files: `LISTS`, `CHANGELOG.md`
  Steps: as 1.5, into this stage's `EV/compare-<stage>.md`.
  Reuses: the lists of `own-code-gate`.
  Keep: as 1.5. Done when: as 1.5.

## 7. Stage 7: the tests that name `tools/`

The files are the tracked test files that match `from tools|import tools|tools/|tools\.` (66 at planning).

- [ ] 7.1 Apply the automatic fixes · D-8 · DEC-2
  Files: the stage's files with a `PT018` or a safely fixable finding
  Steps: 1. Record per file the two counts with D-8's command. 2. Delete `PT018` and the safely fixable rule codes from the files' entries (`QA`). 3. Run `ruff check --fix` and then `ruff check --select PT018 --fix --unsafe-fixes` on them. 4. Restore the `PT018` code for each file where a composite assertion is left (7.4 takes them). 5. Compare the counts.
  Reuses: Ruff's own fix; no script file.
  Keep: INV-3; no product file. Done when: no file's clause count fell, the function counts are equal and the tests pass.
- [ ] 7.2 Route the tests' environment reads · D-6 · D-8 · DEC-2
  Files: the stage's files with a `TID251` finding
  Steps: replace `os.environ` by `environment()`, `require` or `optional`; an assignment to `os.environ` becomes `monkeypatch.setenv`; a read in a script a test writes as text, or in a file run by its path, stays (D-6).
  Reuses: `tools/config_resolver.py`.
  Keep: the environment each child process receives. Done when: `QA` for `TID251` is clean there, or D-9 names the rest, and the tests pass.
- [ ] 7.3 Remove the naming and redefinition findings · D-8 · DEC-2
  Files: the stage's files with `F811`, `N812` or `E741`
  Steps: rename the second definition or the alias; no test function is dropped.
  Reuses: none.
  Keep: INV-3. Done when: `QA` for those rules is clean there and the collected count is not lower.
- [ ] 7.4 Split by hand the composite assertions Ruff did not fix · D-8 · DEC-2
  Files: the stage's files that still list `PT018`
  Steps: split each such assertion; its message stays on the clause it describes; compare D-8's counts with those of 7.1.
  Reuses: none.
  Keep: INV-3. Done when: `QA` for `PT018` is clean there and no count fell.
- [ ] 7.5 Remove the other rules, one rule per commit · D-5 · D-8 · D-9 · DEC-2
  Files: the stage's files with a finding of another rule (`B905`, `SIM117`, `RUF100`, `PLR0913`, `I001`; under 80 findings of further rules in both test stages at planning)
  Steps: per rule, apply D-5's row or the rule's own fix; a finding with no behaviour-keeping fix is written to `EV/compare-7.md` (D-9).
  Reuses: none.
  Keep: INV-3. Done when: `QA` for each rule is clean there, or D-9 names the rest.
- [ ] 7.6 Confirm these tests left the lists · D-9 · DEC-5 · small 0
  Files: `LISTS`, `CHANGELOG.md`, `EV/compare-7.md`
  Steps: as 1.5, into this stage's `EV/compare-<stage>.md`.
  Reuses: the lists of `own-code-gate`.
  Keep: as 1.5. Done when: as 1.5.

## 8. Stage 8: the other tests

The files are the tracked test files stage 7 did not take (123 at planning), without the data files
of D-9 (`tests/fixtures/`, `tests/lint_fixtures/`, inputs of `tests/scenarios/`), which no task edits.

- [ ] 8.1 Apply the automatic fixes · D-8 · DEC-2
  Files: the stage's files with a `PT018` or a safely fixable finding
  Steps: as 7.1.
  Reuses: Ruff's own fix.
  Keep: INV-3; no script under `skills/`. Done when: as 7.1.
- [ ] 8.2 Route the tests' environment reads · D-6 · D-8 · DEC-2
  Files: the stage's files with a `TID251` finding
  Steps: as 7.2.
  Reuses: `tools/config_resolver.py`.
  Keep: as 7.2. Done when: as 7.2.
- [ ] 8.3 Remove the naming and redefinition findings · D-8 · DEC-2
  Files: the stage's files with `F811`, `N812` or `E741`
  Steps: as 7.3.
  Reuses: none.
  Keep: INV-3. Done when: as 7.3.
- [ ] 8.4 Split by hand the composite assertions Ruff did not fix · D-8 · DEC-2
  Files: the stage's files that still list `PT018`
  Steps: as 7.4.
  Reuses: none.
  Keep: INV-3. Done when: as 7.4.
- [ ] 8.5 Remove the other rules, one rule per commit · D-5 · D-8 · D-9 · DEC-2
  Files: the stage's files with a finding of another rule
  Steps: as 7.5, into `EV/compare-8.md`.
  Reuses: none.
  Keep: INV-3. Done when: as 7.5.
- [ ] 8.6 Confirm these tests left the lists · D-9 · DEC-5 · small 0
  Files: `LISTS`, `CHANGELOG.md`, `EV/compare-8.md`
  Steps: as 1.5, into this stage's `EV/compare-<stage>.md`.
  Reuses: the lists of `own-code-gate`.
  Keep: as 1.5. Done when: as 1.5.

## 9. Stage 9: the sorting table and the close

- [ ] 9.1 Sort the scenarios · DEC-6 · small 0
  Files: `EV/feature-sorting.md`
  Steps: 1. Write the rule of design.md's approach. 2. Write one row per feature file under `tests/` with the three counts. 3. Check the sum against the `grep` count.
  Reuses: none; no script.
  Keep: no feature file edited. Done when: the sums are equal.
- [ ] 9.2 Write the close and the BDD question · DEC-7 · D-9 · small 0
  Files: `EV/close.md`
  Steps: 1. Measure the success table of `proposal.md` again. 2. List each file still listed, with rule and reason, and each stage not reached. 3. Put the count of `code` scenarios and a recommendation on executable scenarios to the owner. 4. Name the two `draft` rows of D-10 for the owner's read-back, and D-10's flip command for the archiver.
  Reuses: `EV/baseline.md`, the comparison reports.
  Keep: no step definition, no runner; no agent makes a row `planned` or runs the flip before the archive. Done when: the owner has the table, the question and the two rows to read; the acceptance demo follows `epic-delivery`.

## Verification

`make validate` on each stage's head, D-2's comparison equal per stage, and the success table of `proposal.md` measured again in `EV/close.md`.
