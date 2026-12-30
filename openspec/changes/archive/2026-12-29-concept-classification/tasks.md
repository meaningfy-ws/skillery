> Derives from: the EPIC `concept-classification` in `proposal.md`

Six stages, six pull requests (D-14). `SKILL`, `PKG`, `FW`, `FIX` and `SRC` are in `design.md`,
*Context*. Impact: none owed (the same section). Riskiest task: 3.2. Every task is test-first, in
the `tests/test_cc_<name>.py` it lists; no test calls a model. Each stage ends with `make bundles`,
`make skill-inventory`, `make validate`, and its demo run on `FIX`. `RUN` is
`uv run skills/concept-classification/scripts/classify.py`.

## 1. Stage 1: from a model to a report, the baseline walk on D3

- [x] 1.1 Create the skill folder and the entry script · D-1, D-2 · DEC-1, DEC-5
  Files: `SKILL/SKILL.md`, `SKILL/scripts/classify.py`, `tests/test_cc_form.py`
  Steps: 1. Test: no `pyproject.toml` or lock under `SKILL`; the script's metadata block lists the three dependencies of D-1; its docstring names `SRC` and its commit. 2. Write the script and a `SKILL.md` that says what stage 1 does.
  Reuses: the form of `skills/platform-realisation/scripts/platform_state/cli.py`.
  Keep: `ruff.toml`. Done when: the test passes.
- [x] 1.2 Register the skill · D-2 · DEC-1, DEC-9 · small 12
  Files: `bundles.yaml`, `tests/trigger_probes.yaml`, `skills/skill-orchestration/references/meaningfy-architecture.md`
  Steps: 1. Run `make lint` and see it name the skill. 2. Add the three entries. 3. Run `make bundles`, `make skill-inventory`.
  Reuses: the entry of `formal-reasoning` in each file.
  Keep: no bundle boundary moves. Done when: `make lint` names the skill only for the records of 1.3.
- [x] 1.3 Add the use-case, component and dependency records · D-2 · DEC-5 · small 40
  Files: `architecture/use-cases/conceptual-modeller-and-ontology-engineer/catalogue.yaml`, `architecture/modules/architecture/examples/components.csv`, `dependencies.yaml`
  Steps: 1. Add `served_by`, the component row and the five entries of D-2. 2. Run `make lint`, `make skill-inventory`, `pytest tests/test_code_records.py`.
  Reuses: the row C-18 and the entry `clingo`.
  Keep: no key outside the register's format. Done when: `make lint` is green.
- [x] 1.4 Write the invented fixture model · D-3
  Files: `FIX/model/loans.yaml`, `FIX/model/people.yaml`, `tests/test_cc_fixture.py`
  Steps: 1. Test: each file loads with `SchemaView`; together 8 classes, one with an empty definition, one with a parent; each file's `description` says it is invented. 2. Write a model of a lending library.
  Reuses: new, because no fixture of `SRC` may be copied (RISK-8).
  Keep: no name or definition from `SRC`'s model. Done when: the test passes.
- [x] 1.5 Import the domain types and the model reader · D-3
  Files: `PKG/domain/types.py`, `PKG/adapters/linkml_reader.py`, `tests/test_cc_reader.py`
  Steps: 1. Test: the folder `FIX/model` gives 8 class contexts with label, definition, slots, parent names and module; the hash changes when either file changes. 2. Import and adapt.
  Reuses: `SRC` `domain/context.py`, `ports.py`, `results.py`, `adapters/linkml_reader.py`, `payload.py`.
  Keep: no `justify`. Done when: the test and `make check-own-code` pass.
- [x] 1.6 Import the framework model, loader and metamodel · D-3, D-4
  Files: `PKG/domain/framework.py`, `SKILL/assets/framework-metamodel.yaml`, `tests/test_cc_framework.py`
  Steps: 1. Test, over every file of `FW` and a toy tree written in the test: it validates against the metamodel with `linkml`, loads, has an `attribution` with the six fields, has no question reached twice, and matches its row of shapes (`d3` 24 questions, 19 leaves, 6 ways out; `ufo-ontouml` 9, 14, 0; `gist` 9, 32, 0; `rea` 2, 4, 0; `ontoclean` no question, 4 tags of 3, 2, 3 and 2 values); no `bfo.yaml`. 2. Import and adapt.
  Reuses: `SRC` `domain/framework.py`, `frameworks/metamodel.yaml`.
  Keep: the loader's errors name the node. Done when: the test passes on the toy tree.
- [x] 1.7 Import D3, after its licence is read · D-4 · DEC-6
  Files: `FW/d3.yaml`, `THIRD_PARTY_NOTICES.md`
  Steps: 1. Run D-4's check for D3 and see `GPL-3.0`. 2. Copy the file, add its `attribution`. 3. Add the section to the notices. 4. Run the test of 1.6.
  Reuses: `SRC` `frameworks/instances/d3.yaml`.
  Keep: every question text as in `SRC`. Done when: the test of 1.6 passes for `d3`.
- [x] 1.8 Import the walk for trees and tags · D-3
  Files: `PKG/services/walk.py`, `PKG/services/tags.py`, `tests/test_cc_walk.py`
  Steps: 1. Test on a toy tree and a toy tag set, with an answerer written in the test: answers reach a leaf and set the tags; a "cannot tell" stops the walk. 2. Import and adapt.
  Reuses: `SRC` `services/walk.py`, `services/tags.py`.
  Keep: the walk's behaviour (RISK-9). Done when: the test passes.
- [x] 1.9 Import the scripted answerer · D-3
  Files: `PKG/adapters/scripted_answerer.py`, `FIX/answers-d3-walk.yaml`, `tests/test_cc_scripted.py`
  Steps: 1. Test: the file answers each question of D3 for each class of `FIX`; a question with no scripted answer raises an error naming it. 2. Import and adapt; write the answers file.
  Reuses: `SRC` `adapters/fake_answerer.py`.
  Keep: invented answers. Done when: the test passes.
- [x] 1.10 Import the run service and the report · D-3, D-12
  Files: `PKG/services/run.py`, `PKG/adapters/report.py`, `tests/test_cc_run.py`
  Steps: 1. Test: the classes of `FIX` under D3 give a `report.md` with one row per class, a stopped walk as "no category", and a `report-detail.md` with the answers per question. 2. Import and adapt, without the findings.
  Reuses: `SRC` `services/run.py`, `adapters/report.py`.
  Keep: the call cap. Done when: the test passes.
- [x] 1.11 Wire the command `run` · D-1, D-12 · INV-6
  Files: `PKG/entrypoints/cli.py`, `tests/test_cc_cli.py`
  Steps: 1. Test: `run FIX/model --framework d3 --mode walk --answerer scripted --answers FIX/answers-d3-walk.yaml --out <tmp>` exits 0, writes the two reports in `<tmp>` only, and leaves the model's hash unchanged; `--class` with one name of `FIX` reports that class alone, and with an unknown name exits 2. 2. Import and adapt.
  Reuses: `SRC` `entrypoints/cli.py`.
  Keep: the answerer `claude` is not offered before stage 5. Done when: the test passes, `RUN --help` prints the command, and the demo prints a report.

## 2. Stage 2: the record and the measures

Carried from the stage 1 review ([#1177](https://github.com/meaningfy-ws/skillery/issues/1177)), before 2.2: an ask carries the framework's id and version, which the key of D-9 needs.

- [x] 2.1 Write the files of a run · D-8, D-9 · DEC-7
  Files: `PKG/domain/settings.py`, `PKG/adapters/run_record.py`, `tests/test_cc_record.py`
  Steps: 1. Test: given settings, answers and results, the folder holds `run.yaml`, `answers.jsonl` and `results.jsonl` with the fields of D-9, the classes with module and parents and the tool and prompt versions included; a result line of the mode `walk` has an empty band; a cut last line is dropped on reading; an existing folder is refused. 2. Write both modules and `__version__` in `PKG/__init__.py`.
  Reuses: new, because `SRC`'s cache holds answers only.
  Keep: the default folder of D-9. Done when: the test passes.
- [x] 2.2 Record every call of `run` · D-9 · DEC-7
  Files: `PKG/adapters/recorded_answerer.py`, `PKG/entrypoints/cli.py`, `tests/test_cc_recorded.py`
  Steps: 1. Test: `run` in the mode `walk` writes the folder of 2.1; the same answers given a second time through the recorded answerer make no call to the inner one. 2. Write the wrapper; wire it and the record into `run`.
  Reuses: `run_record.py`.
  Keep: the key of D-9. Done when: the test passes.
- [x] 2.3 Score a run against a gold file · D-10 · DEC-2, DEC-3
  Files: `PKG/services/gold.py`, `FIX/gold.yaml`, `tests/test_cc_gold.py`
  Steps: 1. Test: each figure of D-10 on results written in the test for the 8 classes; an entry with two categories uses the first for the gold path; a line of the mode `walk` counts as "no category" or by its leaf, never as weak; an unknown class raises an error naming the entry. 2. Write the module.
  Reuses: new.
  Keep: `none_fits` entries on their own line. Done when: the test passes.
- [x] 2.4 Draw the worksheet · D-10 · DEC-3 · INV-6
  Files: `PKG/services/worksheet.py`, `PKG/entrypoints/cli.py`, `tests/test_cc_worksheet.py`
  Steps: 1. Test: size 4 on `FIX/model` gives 4 classes, at least one per module, the same for the same seed; size 20 gives all 8; no run folder is read and only the `--out` file is written. 2. Write the module and the command.
  Reuses: the reader of 1.5.
  Keep: no answer of the tool on the sheet. Done when: the test passes.
- [x] 2.5 Add the commands `score` and `compare` · D-10 · INV-6
  Files: `PKG/services/compare.py`, `PKG/entrypoints/cli.py`, `tests/test_cc_compare.py`
  Steps: 1. Test: `score` writes `<run>/scores.md` and exits 2 on an unknown class; `compare` of two runs of the mode `walk` with different answers files writes one row each and the settings that differ to `--out`; another model hash reads "not comparable"; neither writes another file. 2. Write the module and both commands.
  Reuses: `gold.py`.
  Keep: no figure for a run without gold. Done when: the test passes and the demo shows `scores.md` and the comparison.

## 3. Stage 3: the new method on D3

Carried from the stage 2 review ([#1177](https://github.com/meaningfy-ws/skillery/issues/1177), DD-35):

- before 3.1: a setting absent from an older `run.yaml` reads as "not recorded", not as today's default (`finished_run.py`);
- in 3.2: the path to a category moves from `services/gold.py` to `domain/framework.py`, which the scoring needs too;
- in 3.4: the types of a recorded answer move from `adapters/run_record.py` to `domain/results.py`, and `recorded_answerer.py` takes run, look, model, scale and several questions per call;
- before 3.6: a finished run whose `answers.jsonl` lost lines is refused.

- [x] 3.1 Add the scales and the whole-tree answer · D-5, D-8 · DEC-10 · INV-4
  Files: `PKG/domain/settings.py`, `PKG/domain/types.py`, `tests/test_cc_scale.py`
  Steps: 1. Test: `four` and `five` map each word to D-8's value; `scale_values` given in the settings replace them; a word outside the scale, and a number, give a missing answer. 2. Write both.
  Reuses: `settings.py` of 2.1.
  Keep: `four` is the default. Done when: the test passes.
- [x] 3.2 Score every path · D-6 · DEC-4, DEC-13 · INV-1, INV-2
  Files: `PKG/domain/scoring.py`, `tests/test_cc_scoring.py`
  Steps: 1. Test: the example of D-6; a question with three options; a way out above the best category gives `outside`; one property over generated trees and answers: the scores add up to 1 and there is one best category. 2. Write the pure functions.
  Reuses: new.
  Keep: no import outside `domain/`. Done when: the tests pass.
- [x] 3.3 Compute the band and the assumption · D-7 · DEC-11, DEC-14 · INV-2
  Files: `PKG/domain/bands.py`, `tests/test_cc_bands.py`
  Steps: 1. Test: the four examples of D-7, the "probably" one on 2 and on 8 options; one case per condition of the row `weak`; the limits read from the settings; the assumption when no run chose the best category; one property: exactly one band. 2. Write the module.
  Reuses: `scoring.py`.
  Keep: no band from a product. Done when: the test passes.
- [x] 3.4 Run the tree mode · D-5, D-9 · DEC-4 · INV-5
  Files: `PKG/services/tree_run.py`, `PKG/adapters/scripted_answerer.py`, `tests/test_cc_tree_run.py`
  Steps: 1. Test: premises as D-5 writes them; the same seed gives the same order; a run writes one line per class, each with one best category and one band, and the same record scored twice gives the same lines; the property of INV-5 over `FW`. 2. Write the service on the recorded answerer; let the scripted answerer answer a whole tree.
  Reuses: `recorded_answerer.py`, `run_record.py`.
  Keep: the text of a question. Done when: the test passes.
- [x] 3.5 Report the new results · D-8, D-12 · DEC-11
  Files: `PKG/adapters/report.py`, `tests/test_cc_report.py`
  Steps: 1. Test: `weak` rows first and marked; the calibration line on top while `calibrated_from` is none, absent otherwise; `outside` shown; `report-detail.md` lists every leaf's score. 2. Extend the report.
  Reuses: the report of 1.10.
  Keep: the report of the mode `walk`. Done when: the test passes.
- [x] 3.6 Wire the mode `tree` and the command `rescore` · D-9 · INV-2, INV-3, INV-6
  Files: `PKG/entrypoints/cli.py`, `FIX/answers-d3-tree.yaml`, `tests/test_cc_cli.py`
  Steps: 1. Test: `run` in the mode `tree` gives every class of `FIX` a best category and a band; `rescore`, with `FIX/model` copied to a folder since removed, makes no call, writes the same lines, one per class, and nothing outside the run; with new `band_limits`, `scale_values` or `calibrated_from` it records them, and the calibration line leaves the report once `calibrated_from` is set; on a run of the mode `walk` it writes the same lines. 2. Extend the commands.
  Reuses: `tree_run.py`.
  Keep: the mode `walk`. Done when: the test passes and the demo shows no "no category".

## 4. Stage 4: the five frameworks

Carried from the stage 1 review ([#1177](https://github.com/meaningfy-ws/skillery/issues/1177)), before 4.1: the loader refuses a repeated id or option label, a question with no options and a question no option leads to; also, from stage 3 (DD-52), a category that two options lead to and a tree with no category, because the scoring takes one path to each.

The licence check of each import (D-4) also asks whether the licence allows shipping under the GPL-3.0 of this skill (DD-28). In the mode `walk` a framework of tags only counts as "no category" in every score: settle this in 4.2.

- [x] 4.1 Score tags as separate choices · D-6, D-7 · DEC-13
  Files: `PKG/services/tree_run.py`, `PKG/adapters/report.py`, `tests/test_cc_tags.py`
  Steps: 1. Test on a toy framework of two tags written in the test: in the mode `tree` each tag has a best value, a runner-up and a band, no product, from one call per class and run; the line's band is the weakest tag's; the report shows a column per tag; in the mode `walk` the tags of 1.8. 2. Extend both.
  Reuses: `scoring.py`, `bands.py`.
  Keep: the tags of the mode `walk`. Done when: the test passes.
- [x] 4.2 Score gold entries for tags · D-10 · DEC-3 · small 25
  Files: `PKG/services/gold.py`, `tests/test_cc_gold.py`
  Steps: 1. Test: an entry with `tag` is right when the tag's best value is among its `categories`; an unknown tag raises an error naming the entry. 2. Extend the module.
  Reuses: `gold.py` of 2.3.
  Keep: the figures of entries without `tag`. Done when: the test passes.
- [x] 4.3 Import UFO/OntoUML, after its check · D-4 · DEC-6
  Files: `FW/ufo-ontouml.yaml`, `FIX/answers-ufo-ontouml-tree.yaml`, `tests/test_cc_frameworks.py`
  Steps: 1. Make D-4's check. 2. Test, one case per framework id in a list that starts with `d3` and gains this one: `run` in the mode `tree` with the framework's answers file gives every class of `FIX` a best category and a band. 3. Copy the file, add `attribution`; write invented answers. 4. Run it and the test of 1.6.
  Reuses: `SRC` `frameworks/instances/ufo-ontouml.yaml`; `FIX/answers-d3-tree.yaml` as the form.
  Keep: no sentence of the source. Done when: both tests pass for it.
- [x] 4.4 Import REA, after its check · D-4 · DEC-6
  Files: `FW/rea.yaml`, `FIX/answers-rea-tree.yaml`, `tests/test_cc_frameworks.py`
  Steps: as 4.3, adding `rea` to the list. Reuses: `SRC` `frameworks/instances/rea.yaml`. Keep: the credit to Wikipedia contributors. Done when: both tests pass for it.
- [x] 4.5 Import gist, after its check · D-4 · DEC-6
  Files: `FW/gist.yaml`, `FIX/answers-gist-tree.yaml`, `tests/test_cc_frameworks.py`
  Steps: as 4.3, adding `gist` to the list. Reuses: `SRC` `frameworks/instances/gist.yaml`. Keep: the credit and the note of what was changed. Done when: both tests pass for it.
- [x] 4.6 Import OntoClean, after its check · D-4 · DEC-6
  Files: `FW/ontoclean.yaml`, `FIX/answers-ontoclean-tree.yaml`, `tests/test_cc_frameworks.py`
  Steps: as 4.3, adding `ontoclean` to the list; its case expects a best value and a band for each of the four tags. Reuses: `SRC` `frameworks/instances/ontoclean.yaml`. Keep: no sentence of the chapter. Done when: both tests pass for it.
- [x] 4.7 Import the constraints · D-3, D-9
  Files: `PKG/services/constraints.py`, `PKG/services/tree_run.py`, `tests/test_cc_constraints.py`
  Steps: 1. Test: a finding for a subclass whose best category its parent's excludes, on a toy framework; the parents come from `run.yaml`, so `rescore` gives the same finding without the model. 2. Import and adapt; feed it the best categories.
  Reuses: `SRC` `services/constraints.py`.
  Keep: a finding is reported, never applied; none in the mode `walk`. Done when: the test passes.
- [x] 4.8 Report the findings · D-12 · small 20
  Files: `PKG/adapters/report.py`, `tests/test_cc_report.py`
  Steps: 1. Test: the findings of 4.7 are listed after the tables of `report.md`. 2. Extend the report.
  Reuses: the report of 3.5.
  Keep: the order of the tables. Done when: the test passes and the demo runs the five frameworks on `FIX`.

## 5. Stage 5: the `claude` answerer

Carried from the stage 1 review ([#1177](https://github.com/meaningfy-ws/skillery/issues/1177)), before 5.1: class names and reasons are escaped in the Markdown reports (done in stage 2, DD-20); a class whose ask failed is told apart from "no category" in `results.jsonl` (DD-35). In 5.1, 5.3 and 5.4, `calls` in `run.yaml` is the number of lines in `answers.jsonl`, also after a failed ask or a resume (DD-45). From stage 3 (DD-52): before 5.1, `rescore` of a walk tells a class whose ask failed from one without a definition (`replay.py`), and a reply whose text cannot be written as UTF-8 is a bad reply; in 5.6, a line of the second look and its key name the second model (`recorded_answerer.py`).

- [x] 5.1 Ask through the `claude` command · D-3, D-5, D-11 · DEC-12
  Files: `PKG/adapters/claude_cli_answerer.py`, `PKG/adapters/config_resolver.py`, `tests/test_cc_claude_cli.py`
  Steps: 1. Test with the starter function replaced: the arguments of D-11; no `ANTHROPIC_API_KEY` in the child's environment when one is set; `HOME` is passed on; the prompt `tree-1` holds every ask, no "cannot tell" and no request for a number; for the mode `walk` one question is asked with the prompt of `SRC` (`walk-1`); a good reply parses; each reply and command row of the error matrix. 2. Import and adapt.
  Reuses: `SRC` `adapters/claude_cli_answerer.py`, `anthropic_answerer.py` (prompt, schema, parsing).
  Keep: no test starts `claude`; no API client. Done when: the test passes.
- [x] 5.2 Announce a real run and offer the answerer `claude` · D-11 · DEC-12
  Files: `PKG/services/calls.py`, `PKG/entrypoints/cli.py`, `tests/test_cc_announce.py`
  Steps: 1. Test, with the starter function replaced: `--answerer claude` without `--yes` prints the count of D-11 for `tree` and for `walk`, the model and `jobs`, and makes no call; `--class` lowers the count; with `--yes` the calls are made. 2. Write the count; add `claude` to `--answerer` and `--yes`.
  Reuses: the answerer of 5.1.
  Keep: the scripted answerer needs no `--yes`. Done when: the test passes.
- [x] 5.3 Run calls at once, under a cap · D-9, D-11 · DEC-16
  Files: `PKG/services/calls.py`, `PKG/adapters/run_record.py`, `tests/test_cc_calls.py`
  Steps: 1. Test: 8 classes, 5 runs, `jobs` 6 give 40 calls and 40 whole lines in `answers.jsonl`; `--max-calls 10` stops at 10, exits 0, and writes no `results.jsonl`; a failing command exits 3 with the answers kept. 2. Write the pool and the cap; put the lock in the record's writer.
  Reuses: `recorded_answerer.py`.
  Keep: one writer of `answers.jsonl`. Done when: the test passes.
- [x] 5.4 Resume a run · D-9 · DEC-16 · INV-2, INV-3, INV-6
  Files: `PKG/entrypoints/cli.py`, `tests/test_cc_resume.py`
  Steps: 1. Test: after the cut run of 5.3, `run --resume <run>` takes the answerer, the answers file and every setting from `run.yaml`, makes the other 30 calls, leaves one line per class and the same results as an uncut run, and writes nothing outside the run; `--resume` with `--runs`, or after a change of the model, exits 2. 2. Add the option for every mode.
  Reuses: `run_record.py`, `calls.py`.
  Keep: `--max-calls` and `--yes` are the only options beside it. Done when: the test passes.
- [x] 5.5 Add the mode `question` · D-5, D-11 · DEC-4 · small 40
  Files: `PKG/services/tree_run.py`, `PKG/services/calls.py`, `tests/test_cc_tree_run.py`
  Steps: 1. Test: one call per question, each with its premise and the prompt `tree-1`; the same results as `tree` for the same answers; the announcement for D3 and 8 classes reads 8 x 24 x 5. 2. Extend both.
  Reuses: `scoring.py`.
  Keep: the mode `tree` as default. Done when: the test passes.
- [x] 5.6 Take a second look at weak results · D-9, D-11 · DEC-4 · INV-2, INV-3
  Files: `PKG/services/second_look.py`, `PKG/services/tree_run.py`, `tests/test_cc_second_look.py`
  Steps: 1. Test: a weak result is asked again with `second_look_model` as look 2; the line is replaced, not doubled, keeps the first result, and follows from the record alone; `second_look` off, and the mode `walk`, make no such call; `rescore` with limits that make a result weak writes `pending`, and with limits that make it no longer weak leaves look 2 unused. 2. Write and wire it.
  Reuses: `tree_run.py`.
  Keep: a firm or leaning result is not asked again. Done when: the test passes.
- [x] 5.7 Describe the class first · D-9, D-11 · DEC-15
  Files: `PKG/services/describe.py`, `PKG/adapters/claude_cli_answerer.py`, `tests/test_cc_describe.py`
  Steps: 1. Test: with `describe`, one call per class; the statements are in `descriptions.jsonl` and in every ask; a resumed run describes no class again and repeats no recorded call; the report lists the assumed ones; the announcement adds one call per class. 2. Write and wire it.
  Reuses: `tree_run.py`, `calls.py`.
  Keep: off by default. Done when: the test passes and the demo shows the announcement for `FIX` in the three modes.

## 6. Stage 6: the method, the agent, the docs, the upload

Carried from stage 2 (DD-30), in 6.1: say where a person labelling under D3 reads what each category means.

- [x] 6.1 Write the method for the modeller · DEC-1, DEC-3, DEC-11
  Files: `SKILL/SKILL.md`, `SKILL/references/reading-a-result.md`, `SKILL/references/gold-set.md`
  Steps: 1. Run `make lint`. 2. Write: when to classify, the commands, the announcement before a real run, how to read a band, what the tool cannot detect, how a person's decision is recorded; the five steps of `inputs/reliability.md`, *A gold set per project*. 3. Run `make lint`.
  Reuses: `inputs/reliability.md`, `inputs/experiment-data.md`.
  Keep: the body CLI-agnostic; no accuracy figure. Done when: `make lint` is green and the prose budget holds.
- [x] 6.2 Point the modelling skill to it · DEC-1 · small 4
  Files: `skills/conceptual-modelling/SKILL.md`, `tests/features/concept-classification.feature`
  Steps: 1. Copy `features/concept-classification.feature` of this change, each scenario with its `# Proved by:` line. 2. Add one step under *Model validation*. 3. Run `make lint`.
  Reuses: the step form of *Model validation*.
  Keep: the description; the prose budget of `conceptual-modelling`. Done when: `make lint` is green.
- [x] 6.3 Let the agent load the skill · DEC-1 · small 4
  Files: `agents/conceptual-modeller.md`, `tests/features/agents/conceptual-modeller.feature`
  Steps: 1. Run `make lint` after adding the skill to the agent and see `agent_conformance` name the feature. 2. Add the skill to the Background and one scenario: the review offers the classification. 3. Run `make lint`, `make bundles`.
  Reuses: the scenarios of that feature.
  Keep: the agent's description and tools. Done when: `make lint` and `make test` are green.
- [x] 6.4 Upload a run to Langfuse · D-13 · DEC-8 · INV-6
  Files: `PKG/adapters/langfuse_upload.py`, `PKG/adapters/config_resolver.py`, `tests/test_cc_upload.py`
  Steps: 1. Test with the HTTP function replaced: a dataset item per gold entry, one experiment per run with the fields of D-13; without the variables, an error naming them; no file written. 2. Write both.
  Reuses: the requests of `tools/outcome_upload.py` and `tools/langfuse_route.py`, rewritten here because a skill cannot import `tools/`.
  Keep: the standard library only. Done when: the test passes.
- [x] 6.5 Add the command `upload` and its register entry · D-13 · DEC-8 · small 15
  Files: `PKG/entrypoints/cli.py`, `dependencies.yaml`, `tests/test_cc_upload.py`
  Steps: 1. Test: `upload <run> --gold FIX/gold.yaml` without the variables exits 2. 2. Add the command; add the skill to `used_by` of `Langfuse`. 3. Run `make skill-inventory`.
  Reuses: `langfuse_upload.py`.
  Keep: no other command depends on it. Done when: the test and `make lint` pass.
- [x] 6.6 Write the user docs and the changelog · DEC-1
  Files: `docs/modules/ROOT/pages/bundles/meaningfy-architecture/index.adoc`, `README.md`, `CHANGELOG.md`
  Steps: 1. Add the hand-written paragraph on the page, an "I want to" row in the README, a line under `### Added`. 2. Run `make skill-inventory`, `make validate`.
  Reuses: the paragraph of `formal-reasoning` on that page.
  Keep: generated blocks. Done when: `make validate` is green.
- [x] 6.7 Fix what the first real run showed, and the order of `scale_values` · D-6, D-12 · DD-108 to DD-110
  Files: `PKG/adapters/claude_cli_answerer.py`, `PKG/domain/bands.py`, `PKG/domain/results.py`, `PKG/domain/settings.py`, `PKG/services/tree_run.py`, `PKG/adapters/report.py`, their tests
  Steps: 1. Test: a question answered twice with the same words needs no second call; the report names the least certain step when the assumption is about another one; values that rise from a surer yes to a surer no are refused. 2. Write the three.
  Reuses: the form of the column "Outside".
  Keep: the order of the results; the text of the questions. Done when: the tests pass.

## Verification

On each stage's head: `make validate`, the stage's demo, and each scenario of
`features/concept-classification.feature` under that stage's comment traced to its test. At the
close: the lines *Reached in this repository when* of `proposal.md`. The two `@manual` scenarios
are checked by a person: the modeller's offer in a session of the agent, and the owner's announced
run in a project, which is after this EPIC.
