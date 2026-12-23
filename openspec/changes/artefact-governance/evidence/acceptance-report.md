# Acceptance report: every architecture file has one home, a named person and a check

Change `artefact-governance`, 2026-12-23.

## 1. In short

A project built with our toolkit keeps its architecture in files. Some are written by a person, others
are generated from those. Nothing said which was which, and a pull request could merge with a missing
decision page, stale generated model files or a broken table. A scaffolded project now holds one list
of these files (the registry), checks that the files its tables name exist, checks that generated model
files match the model, asks a named person to read the architecture page again when the tables change,
and runs these checks on pull requests. The catalogue publishes an overview generated from the list.

## 2. What was done

1. Commands to generate and check the model files:
   [#878](https://github.com/meaningfy-ws/skillery/pull/878).
2. A check that fails when a table row names a missing file, and one for the form of use case files:
   [#882](https://github.com/meaningfy-ws/skillery/pull/882).
3. The record of who read the architecture page:
   [#886](https://github.com/meaningfy-ws/skillery/pull/886).
4. The registry, the check on it and the generated overview:
   [#893](https://github.com/meaningfy-ws/skillery/pull/893).
5. The pull-request job in a scaffolded project:
   [#896](https://github.com/meaningfy-ws/skillery/pull/896).
6. One set of status words, three workflow path patterns and the documentation:
   [#898](https://github.com/meaningfy-ws/skillery/pull/898).

## 3. How it was done

Six stages, one pull request each, tests first. Each stage was reviewed or checked before merge; only
findings rated Critical were fixed, and the rest are listed in section 7.

## 4. Decisions to vet

Taken on the planner's recommendation; you were never asked. Recommendation for all: keep.

- One data file lists the files, so each new kind of file needs a row.
- The model check is off at the lightest assurance level and blocks at Standard and Critical.
- The use case form check has no switch of its own; it runs with the specs check.
- The pull-request job derives its checks from the list, and does not run on direct pushes.
- Three workflow steps now recognise the scaffold's own file paths.
- Linking use case scenarios to test scenarios is a separate change.
- This change ran beside the other open changes.
- Screens, deployment nodes and stakeholders sit in workflow steps you did not choose.
- Accepted risks: a reading can be recorded without reading; each planned change asks for a new one
  and stops an unattended run; a new generated file gets no row automatically.
- The test cases are the planner's own.

Taken during building (numbers are the decisions log's):

- D-11: the model stays in `architecture/model`, not `model` as the design said.
- D-12 to D-15: findings below Critical in stages 2 to 5 were not fixed (section 7).
- D-15, D-16: stage 5 faults fixed: the job skipped the departure check, and pages misdescribed it.
- D-16, D-17: stages merged on local test results, as your merge rule P-0009 allows.
- D-17: a skill file's size limit was raised to its size then; one builder per task.
- D-18: the modelling step watches `architecture/model/instances/`; the planned path never matched.
- D-19: two findings raised to Critical and fixed: following our upgrade notes could give a passing job
  that checked nothing, or a failing one.
- D-20: the upgrade guide now says to replace an old records command.

## 5. Demo and assessment

I ran the five scenarios myself on a fresh Standard scaffold pinned to the merge commit of #898
(`8db39049`), filled with our sample project's tables. The reader was the sample's "Maria Ionescu",
standing in for you. To fit the scaffold I renamed the sample's two code packages, created them,
regenerated the layer rules and built the specs. **Your own run is still owed.**

| Scenario | Verdict | What was seen |
|---|---|---|
| Overview says who acts and what checks | pass | Drivers: owned by the `architecture` skill, written in the drivers step, confirmed by "the person in the record's `read_by`", checked by `records`. Use cases: confirmed by a person. Model files: `make generate-models`, check `model`. This is the catalogue's overview; the project's own page shows short codes such as `row` with no key |
| Missing decision page is named | pass | `decisions.csv: ADR-0001: file: ... does not exist` |
| Page is read again after a change | pass | A changed driver title failed the check, naming `drivers.csv`; after `make page-read` it passed; a reader not on the list was refused |
| Stale model files are caught | pass | A new class gave four "differ" lines; after regeneration the check passed |
| Pull request with a broken record is stopped | **not run** | No pull request was opened. The job's commands, run locally, failed with `drivers.csv: DR-x: id: 'DR-x' does not match ...` |

## 6. Measurements

| Measure | Before | Target | Now |
|---|---|---|---|
| Invalid states rejected with a line naming the file or row | 0 of 8 | 8 of 8 | **8 of 8**, on the sample in the scaffold, which passed every lane check beforehand |
| Enforced architecture checks the pipeline runs | 0 of 4 | all, model included | **5 of 5** run by the job's command locally; **not seen on a GitHub runner** |
| Overview complete, and a second generation changes nothing | no overview | yes, twice | **yes**: generated twice with no change; its 31 tests pass |

## 7. Left open

- **Release needed.** A new scaffold still pins `v4.6.0`, which lacks the table definitions, so its
  pull-request job fails until a release is made and the pin raised.
- **Existing projects** will fail at first adoption until they follow the upgrade notes.
- In the demo, editing a driver also failed the separate integrity check until a decision line named
  the file. That is another change's rule; expect it.
- Stage 1: two skills still describe per-module model output, which the model check does not cover.
- Stage 2: five minor findings, logged by number only; one concerns the records guide, line 64.
- Stage 3: weak page-reading tests (one skips without `npx`) and repeated code.
- Stages 4 and 5: the list omits some checks and cites one for files it exempts; the project's page
  has no key; an empty list passes; malformed rows or files can be dropped or crash; no test for the
  lightest level; a tier file is parsed twice.
- Stage 6: the use case step's path pattern misses the use case folders.
- Stage 6: the guide and change log omit that editing an accepted row beside a planned one passes,
  which changes keep a reading, which pull requests are checked, that workflow paths moved, the full
  file path rule, and that removing a status section needs a decision line. The unattended delivery
  instructions do not name the page reading. The upgrade steps could be more precise about what to
  copy and that copying overwrites local edits.

## 8. Your answer

Reply `accept artefact-governance` or `reject artefact-governance: <what is wrong>`.
