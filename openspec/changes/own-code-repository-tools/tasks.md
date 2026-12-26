> Derives from: the EPIC `own-code-repository-tools` in `proposal.md`

One pull request per stage, stages in order; delivery starts only after `own-code-gate` is
archived. `EV` is `openspec/changes/own-code-repository-tools/evidence`. `LISTS` is the root
`ruff.toml` of `own-code-gate` and the root `mypy.ini` that task 1.2 creates.
`QA` (D-5): the task first deletes from `LISTS` the entries of its files (a task for named rules:
those codes), fixes until `ruff check <files>` reports nothing and `mypy`, on the whole of
`tools/`, reports nothing, and commits the deletion with the fix; the commit message holds the
decision line `Refs: own-code-repository-tools D-5` followed by the name of each settings file the
commit changes. A caller in another file that the new types turn red is handled by D-5's two
rules; such a file comes beside the task's files, and so does `LISTS` in every task that removes
an entry, the stage's last task included.
Before each stage's pull request the lead (1) runs D-2 on base and head and writes
`EV/compare-<stage>.md`, with what the builders reported as left unchanged; a row that differs
sends the stage back; (2) reads the imports the stage added to `tools/` (INV-6); (3) searches
`design.md` and `EV/decisions-log.md` for a line holding a decision id and a settings file's name,
and rewords one found (D-5). Impact: none run at planning
(RISK-9); 1.1 runs it and the lead copies a task's lines into its brief. Stage 5 holds the
riskiest task (5.2). "Entry" means the entry of a file of `tools/`, never a lasting line of the
template (A-1). A file with an entry that no task names (none at planning) joins its stage's last
cleaning task. No task edits an existing test but 1.2 and 5.7 (D-3).

## 1. Stage 1: baseline, the type check, and the method on the single-file tools

- [x] 1.1 Measure the baseline and confirm the assumptions against the delivered gate · D-1 · DEC-5
  Files: `EV/baseline.md`, and `EV/decisions-log.md` only when the task stops
  Steps: 1. Count the keys of `ruff.toml` that name a file of `tools/`, per area of design.md's Context table, and write the table with them. 2. Write for A-1 to A-7 "holds" or "fails" with the evidence (A-5 reads "not delivered" when `tests/test_code_records.py` does not exist, and that stops nothing); for A-2, on a scratch branch remove one key of `ruff.toml` and run the guard as the gate runs it, once with the decision line in the commit message (it passes) and once without (it fails); a pass without the line means a file of an open change lifts it (RISK-12): A-2 fails, and the verdict names the file and the line. 3. Run `npx gitnexus analyze --skip-agents-md`, then `impact` upstream on `_bundle_list`, `_frontmatter`, `_skill_paths`, `lint.main` and each name `lead-precheck.py` uses from `tools.roadmap.derive`; write at most ten lines per task. 4. On a failed assumption or a HIGH or CRITICAL result: stop, log it, and return the PLAN to the planner.
  Reuses: the gate's pinned Ruff and its guard; no script.
  Keep: no file outside `EV/` changes. Done when: every row has a number and every assumption a verdict with its evidence.
- [x] 1.2 Create `mypy.ini` with the type list · D-11 · INV-5 · DEC-8
  Files: `mypy.ini`, `requirements-quality.txt`, `tests/test_own_code_gate.py`
  Steps: 1. Add `test_type_settings_are_the_planned_ones` as D-11 states it; it fails, since no file exists. 2. Add the two pins of D-11 to `requirements-quality.txt` and install them. 3. Write `mypy.ini` with D-11's settings. 4. Run `mypy`; for each file with an error add one section naming its codes; repeat until `mypy` reports nothing. 5. Commit with the decision line `Refs: own-code-repository-tools D-11 mypy.ini`.
  Reuses: the scaffold's `mypy.ini.tmpl` and its pin; the helpers of `tests/test_own_code_gate.py` that read the tracked files.
  Keep: no file of `tools/` changes; no code in the `[mypy]` section, no `ignore_errors`, no wildcard section; `files = tools` only. Done when: `mypy` exits 0 and the test passes; the test fails, tried by hand one at a time, with a section for a module that does not exist, with `disable_error_code` added to `[mypy]`, and with `files = tools tests`.
- [x] 1.3 Run the type check in the gate and in CI · D-11 · DEC-8 · small 4
  Files: `Makefile`, `.github/workflows/validate.yml`, `EV/baseline.md`
  Steps: 1. Add `mypy` to the recipe of `check-own-code`, after `ruff format --check` and before the guard, run the way the recipe runs Ruff. 2. Add the two pins to the install line of the CI step that runs the target. 3. Write into `EV/baseline.md` the number of sections of `mypy.ini` per area, as the type baseline, and the seconds of a cold and of a warm `make check-own-code`.
  Reuses: the target and the CI step of `own-code-gate` D-4.
  Keep: the Ruff commands, the guard and `continue-on-error: true` as they are; no new target, no new job. Done when: `make check-own-code` passes; with a function without annotations added by hand to `tools/spine_ids.py` it fails naming the file, the line and `no-untyped-def`; the CI step runs mypy on the stage's pull request.
- [x] 1.4 Say that `tools/` is type-checked · D-11 · DEC-8 · small 0
  Files: `docs/modules/ROOT/pages/development/quality.adoc`, `CONTRIBUTING.md`, `CHANGELOG.md`
  Steps: 1. In the two pages, where `own-code-gate` says what the gate runs, add the type check of `tools/`, that `make install` installs mypy, that a cleaned module's section is removed in the same change, and that the decision line names `mypy.ini` for the type list. 2. Add one changelog line: the check, its scope, and `mypy <file>` to run it on one file.
  Reuses: the sentences of `own-code-gate` task 3.2.
  Keep: no skill prose changes; no sentence about `tests/` or `skills/` being type-checked. Done when: `quality.adoc` and `CONTRIBUTING.md` each name `mypy.ini`, `CHANGELOG.md` names `mypy`, and `make build-docs` passes.
- [x] 1.5 Add `tools/config_resolver.py` · D-6 · D-10 · DEC-1 · small 15
  Files: `tools/config_resolver.py`, `tests/test_tools_config_resolver.py`, and `architecture/modules/architecture/examples/components.csv` or `EV/baseline.md`
  Steps: 1. Write tests for `environment`, `require` (same `KeyError` as `os.environ[name]`) and `optional`. 2. Write the three functions. 3. When `tests/test_code_records.py` exists, add one `draft` row to `components.csv` as D-10 states it; when it does not, add no row and write in `EV/baseline.md` that `own-code-architecture` writes it.
  Reuses: new, because the settings exempt this file name from `TID251` (A-3) and no module reads the environment for others; the cells of row C-26 (`own-code-architecture` D-2, D-4).
  Keep: no class, no caching, no default but `None`; row C-26 itself unchanged, no `read_by` written; the file enters no list. Done when: `ruff check` and `mypy` on the file report nothing, and the tests and `make check-records` pass.
- [x] 1.6 Clean `pr_trace.py` and `spine_ids.py` · D-4 · D-5 · D-6 · DEC-1 · DEC-4 · small 10
  Files: `tools/pr_trace.py`, `tools/spine_ids.py`, `tests/test_single_tools_present.py`
  Steps: 1. Apply D-4. 2. Apply D-5; the environment read becomes `require("GITHUB_EVENT_PATH")`.
  Reuses: `tools/config_resolver.py`; skills `refactoring`, `working-effectively-with-legacy-code`.
  Keep: output and exit codes; no existing test edited (D-3). Done when: `QA` is clean, its decision line is in the commit message, and the files' tests pass.
- [x] 1.7 Confirm area 1 left the lists · D-9 · DEC-5 · small 0
  Files: `CHANGELOG.md`, `EV/compare-1.md` (and `LISTS`, beside)
  Steps: 1. Search `LISTS` for each file of the area and of the areas before it. Delete each section of `mypy.ini` found, run `mypy`, and restore only the codes that fail (D-5); delete a Ruff key a task left by mistake; commit with `QA`'s decision line. 2. Write each entry kept, with code and reason (D-9, or a call into a later stage), and each code D-5 added to a listed caller. 3. Run `git diff <base> -- ruff.toml mypy.ini` and check that no key and no section was added; `<base>` is the stage's base, and in stage 1 for `mypy.ini` the commit of task 1.2. 4. Add one changelog line.
  Reuses: the Ruff list of `own-code-gate`, the type list of 1.2.
  Keep: no key or section added, no rule or error code switched off. Done when: `LISTS` names no file of the area but those written down, step 3 finds nothing added, and `make validate` passes.

## 2. Stage 2: packaging and generators

- [x] 2.1 Test the untested lines that carry a finding in area 2 · D-4 · DEC-4
  Files: `tests/test_skill_inventory_present.py`, `tests/test_bundle_gen_present.py`, `tests/test_generators_present.py`
  Steps: run D-4 on each file of the area; write a test per missed line that has a Ruff finding or a type error, or sits in a function flagged as too complex.
  Reuses: the fixtures of `tests/test_skill_inventory.py`, `tests/test_bundle_gen.py`, `tests/test_artefact_overview.py`, `tests/test_docs_site.py`.
  Keep: no product file. Done when: each such line is run by a test, or is reported to the lead as left unchanged, for the stage's comparison report.
- [x] 2.2 Clean `skill_inventory.py` · D-5 · DEC-1 · DEC-4
  Files: `tools/skill_inventory.py`
  Steps: apply D-5 (18 Ruff findings, 63 type errors at planning).
  Reuses: its dataclasses and constants as they are.
  Keep: the bytes of the catalogue map; the names `lint.py` imports (`_UC_BODY`, `GITHUB`, `USE_CASE_STATUSES`, `USE_CASES_DIR`). Done when: `QA` is clean, its decision line is in the commit message, and `make skill-inventory` changes no file.
- [x] 2.3 Clean `bundle_gen` · D-5 · DEC-1 · DEC-4
  Files: `tools/bundle_gen/gen.py`, `tools/bundle_gen/__main__.py`
  Steps: apply D-5; `_link_errors` is split into private functions.
  Reuses: `gen.load` and `CORE_BUNDLE` as they are.
  Keep: the bytes of `bundles/`, the marketplace file and the setup manifest. Done when: `QA` is clean, its decision line is in the commit message, and `make bundles` changes no file.
- [x] 2.4 Clean the other generators · D-5 · DEC-1 · DEC-4
  Files: `tools/artefact_overview.py`, `tools/docs_site/publish.py`, `tools/setup_manifest.py`
  Steps: apply D-5.
  Reuses: no new helper.
  Keep: the bytes of the artefact overview and the manifest. Done when: `QA` is clean, its decision line is in the commit message, and `make artefact-overview bundles` changes no file.
- [x] 2.5 Confirm area 2 left the lists · D-9 · DEC-5 · small 0
  Files: `CHANGELOG.md`, `EV/compare-2.md` (and `LISTS`, beside)
  Steps: as 1.7.
  Reuses: as 1.7.
  Keep: as 1.7. Done when: as 1.7.

## 3. Stage 3: the scenario tools

"As 3.2" in a Done-when line includes the decision line in the commit message.

- [x] 3.1 Test the untested lines that carry a finding in area 3 · D-4 · DEC-3 · DEC-4
  Files: `tests/test_scenarios_present.py`, `tests/test_triggers_present.py`, `tests/test_uploads_present.py`
  Steps: as 2.1; a line that needs a paid model or the network gets no test and is reported as left unchanged.
  Reuses: the fakes of the existing scenario, trigger and Langfuse tests.
  Keep: no product file; no model or network call. Done when: as 2.1.
- [x] 3.2 Clean `home.py` and `layout.py` · D-5 · DEC-1
  Files: `tools/scenarios/home.py`, `tools/scenarios/layout.py`
  Steps: apply D-5; an exception class with an `N818` finding is renamed where it is, with its old name as an alias.
  Reuses: no new helper.
  Keep: each exception class in its module, with its base class and messages. Done when: `QA` is clean, its decision line is in the commit message, and the tests pass.
- [x] 3.3 Clean `approvals.py` and `compare.py` · D-5 · DEC-1 · DEC-4
  Files: `tools/scenarios/approvals.py`, `tools/scenarios/compare.py`
  Steps: apply D-5.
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
- [ ] 3.8 Clean `outcome_upload.py` · D-5 · D-6 · DEC-1 · DEC-4
  Files: `tools/outcome_upload.py`
  Steps: apply D-5, with its `N818` row for `Refused`; the environment reads go through `tools/config_resolver.py`, imported after the path insert.
  Reuses: `tools/config_resolver.py`.
  Keep: `outcome_upload.Refused` importable and defined in this file; `langfuse_route.PostRefused` still extends `SystemExit` (3.7). Done when: as 3.2.
- [ ] 3.9 Confirm area 3 left the lists · D-9 · DEC-5 · small 0
  Files: `CHANGELOG.md`, `EV/compare-3.md` (and `LISTS`, beside)
  Steps: as 1.7.
  Reuses: as 1.7.
  Keep: as 1.7. Done when: as 1.7.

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
  Keep: every message and its order; `ALL_CHECKS`. Done when: `QA` for those rules is clean, its decision line is in the commit message, and the lint's tests, 4.1's included, pass unchanged.
- [ ] 4.3 Remove the other Ruff findings of `lint.py` · D-5 · DEC-1
  Files: `tools/repo_lint/lint.py`
  Steps: apply D-5 to the rest (magic values, `B905`, `E741`, imports).
  Reuses: the constants at the top of the file.
  Keep: as 4.2. Done when: `QA` for every Ruff rule of the file is clean, or D-9 names the rest; its decision line is in the commit message.
- [ ] 4.4 Type `lint.py` · D-5 · DEC-1
  Files: `tools/repo_lint/lint.py`
  Steps: apply D-5's annotation row (33 type errors at planning); delete the file's section in `mypy.ini`.
  Reuses: `CheckResult`, `Finding`.
  Keep: no runtime change. Done when: `QA` of the file is clean and its decision line is in the commit message.
- [ ] 4.5 Clean `contract.py` and `contract_checks.py` · D-5 · D-6 · DEC-1
  Files: `tools/repo_lint/contract.py`, `tools/repo_lint/checks/contract_checks.py`
  Steps: apply D-5; the date read becomes `optional("REPO_LINT_DATE") or date.today().isoformat()`.
  Reuses: `tools/config_resolver.py`.
  Keep: `contract.py` imports no lint code (`tests/test_lint_contract.py`); the JSON bytes. Done when: as 3.2.
- [ ] 4.6 Clean `agents.py`, `plan_shape.py` and `skill_types.py` · D-5 · DEC-4
  Files: `tools/repo_lint/checks/agents.py`, `tools/repo_lint/checks/plan_shape.py`, `tools/repo_lint/checks/skill_types.py`
  Steps: apply D-5.
  Reuses: no new helper.
  Keep: each finding's file, message and fix. Done when: `QA` is clean, its decision line is in the commit message, and `tests/test_lint_fixtures.py` passes.
- [ ] 4.7 Clean `workflow_contract.py` · D-5 · DEC-4
  Files: `tools/repo_lint/checks/workflow_contract.py`
  Steps: apply D-5; `workflow_schema` is split.
  Reuses: no new helper.
  Keep: as 4.6. Done when: as 4.6.
- [ ] 4.8 Confirm `repo_lint` left the lists · D-9 · DEC-5 · small 0
  Files: `CHANGELOG.md`, `EV/compare-4.md` (and `LISTS`, beside)
  Steps: as 1.7; also name each function of `lint.py` that kept a listed finding.
  Reuses: as 1.7.
  Keep: as 1.7. Done when: as 1.7.

## 5. Stage 5: the split of `lint.py`, alone (riskiest: 5.2)

Tasks 5.2 to 5.8 move bodies unchanged and edit `tools/repo_lint/lint.py`; they run in order. A new module enters no list and passes `ruff check` and `mypy`; no entry is removed, so no decision line is needed. `MOVED` in a Done-when line means: for each function the task moves, `python -c "import tools.repo_lint.lint as l; print(l.<name>.__module__)"` prints the new module, and the function is no longer defined in `lint.py`. A helper or constant that two new modules share and 5.2 missed moves to `reading.py` in the task that finds it (D-7); `reading.py` then comes beside that task's files. After 5.8 the lead runs D-7's body command on base and head into `EV/compare-5.md`.

- [ ] 5.1 Add the name test · D-7 · INV-2 · DEC-4 · small 0
  Files: `tests/test_repo_lint_names.py`
  Steps: write a test holding every name of `vars(tools.repo_lint.lint)` that is no dunder and no imported module, taken from the stage's base; it asserts each is an attribute and each of `ALL_CHECKS` and `ADVISORY_CHECKS` keeps its `__name__` and order. A name holding the retired word is written split in two.
  Reuses: the form of `LEGACY_NAMES` and the split name in `tests/test_lint_contract.py`.
  Keep: no product file. Done when: it passes on the base.
- [ ] 5.2 Move the read layer to `reading.py` · D-7 · DEC-1 · DEC-4
  Files: `tools/repo_lint/reading.py`, `tools/repo_lint/lint.py`
  Steps: 1. Move the constants and the functions of the section "read layer". 2. Move each helper and constant that functions of two of D-7's new modules use: `_body`, `_agent_skill_lists`, `_bundle_membership`, `_primary_skill`, `_INSTALLED_FOLDERS`, and any other the builder finds by searching each private name's users. 3. Re-export each from `lint.py`.
  Reuses: the six modules of `checks/` keep `lint.<name>`.
  Keep: `reading.py` imports neither `lint` nor `checks`; no test edited. Done when: `MOVED`; 5.1's test, the lint's tests, `make lint` and `mypy` pass.
- [ ] 5.3 Move the skill-file and catalogue checks · D-7 · DEC-1
  Files: `tools/repo_lint/checks/skill_files.py`, `tools/repo_lint/checks/catalogue.py`, `tools/repo_lint/lint.py`
  Steps: move the functions D-7 names for the two modules; re-export.
  Reuses: `reading.py`.
  Keep: bodies and order; a new module imports from `reading.py`, never from `lint` or another new module. Done when: as 5.2 (`MOVED` for this task's functions), and each new module imports first in a fresh interpreter.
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
  Steps: search the three pages for `lint.py`; change only a sentence the split made false.
  Reuses: none.
  Keep: every other sentence. Done when: the commit message lists each line of the three pages that names `lint.py` with "true" or "changed", none is left false, and `make build-docs` passes.
- [ ] 5.10 Correct the two other texts that name `lint.py` · D-7 · small 0
  Files: `docs/modules/ROOT/pages/bundles/meaningfy-navigator/navigator.adoc`, `skills/test-strategy/references/inventory.md`, `CHANGELOG.md`
  Steps: as 5.9; add one changelog line; then `gh pr list` and merge only when no other open pull request edits `lint.py`.
  Reuses: none.
  Keep: the skill's prose stays within 24 KB. Done when: as 5.9 for these two texts, `CHANGELOG.md` names the split, and `make validate` passes.

## 6. Stage 6: `roadmap`, and the close

- [ ] 6.1 Test the untested lines that carry a finding in `roadmap` · D-4 · DEC-4
  Files: `tests/test_roadmap_present.py`
  Steps: as 2.1.
  Reuses: the fixtures of `tests/test_roadmap.py`.
  Keep: no product file. Done when: as 2.1.
- [ ] 6.2 Clean `derive.py` · D-5 · DEC-1 · DEC-4
  Files: `tools/roadmap/derive.py`
  Steps: apply D-5 with its `tools/roadmap` row (50 type errors at planning).
  Reuses: `Changes`, `Position`, `Stage`.
  Keep: every name `lead-precheck.py` and `portfolio/adapters/roadmap.py` use; `derive.RoadmapError`. Done when: `QA` is clean, its decision line is in the commit message, and `tests/test_lead_precheck.py` and the roadmap tests pass unchanged.
- [ ] 6.3 Clean `cli.py`, `diagrams.py` and `page.py` · D-5 · DEC-4
  Files: `tools/roadmap/cli.py`, `tools/roadmap/diagrams.py`, `tools/roadmap/page.py`
  Steps: apply D-5.
  Reuses: no new helper.
  Keep: the bytes of the roadmap page; the command line. Done when: `QA` is clean, its decision line is in the commit message, and `make roadmap` changes no file.
- [ ] 6.4 Clean `queue.py` · D-5 · DEC-4
  Files: `tools/roadmap/queue.py`
  Steps: apply D-5.
  Reuses: `Item`, `Queue`.
  Keep: the queue's output. Done when: as 6.3.
- [ ] 6.5 Confirm `roadmap` left the lists · D-9 · DEC-5 · small 0
  Files: `CHANGELOG.md`, `EV/compare-6.md` (and `LISTS`, beside)
  Steps: as 1.7.
  Reuses: as 1.7.
  Keep: as 1.7. Done when: as 1.7.
- [ ] 6.6 Write the close · D-9 · D-10 · DEC-1 · small 0
  Files: `EV/close.md`
  Steps: 1. Measure the success table of `proposal.md` again: the keys of `ruff.toml` and the sections of `mypy.ini` that name a file of `tools/`, and `grep -c '^def ' tools/repo_lint/lint.py`. 2. List each file still listed, with code and reason, and each stage not reached. 3. Name the `draft` row of D-10 for the owner's reading, or, when task 1.5 wrote none, say that `own-code-architecture` writes it.
  Reuses: `EV/baseline.md`, the comparison reports.
  Keep: no agent writes `read_by` or runs `make page-read`. Done when: every row of the success table holds a figure and its command; the acceptance demo follows `epic-delivery`.

## Verification

`make validate` on each stage's head, which runs the type check of `tools/` from stage 1 on; D-2's
comparison equal per stage; and the success table of `proposal.md` measured again in `EV/close.md`.

## Open todos

- Task 1.3, third clause: the CI step that runs mypy on Python 3.11 (`.github/workflows/validate.yml:46`) is unproved, because the validate workflow is disabled manually; prove it when the workflow first runs (D-13, issue #1101).
