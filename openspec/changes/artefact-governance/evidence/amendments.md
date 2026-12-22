# Amendments for the lead

What other changes need so that this one and they are both right. This change edits none of their
files. `C` = `skills/project-setup/assets/templates/architecture/modules/architecture/examples/artefacts.csv`,
the registry; its lint is `tools/artefact_overview.py`. Whichever change lands second makes the edit; the
last line of each entry says what happens if nobody does.

## AM-1

**To `source-changes`, D-1, D-2 and task 1.2: watch the files that rows name** (owner, round 1, Q4;
its folder does not hold this yet).

- D-1, add: "A path that a `file` cell of a present row in the base names, relative to the repository
  root and outside `architecture/`, gives the same finding, `source changed`, in place of the guard's other rules.
  A decision's `file` is relative to `P` and already inside. A cell starting with `https://` names no
  file."
- D-2, `read()`, add: "and `named`, those paths, from every base table with a `file` column".
- Task 1.2, Steps, add: "`test_named_contract_is_watched`: CT-1 present names
  `contracts/request-api.yaml`; an edit of it is `source changed` until an own line names it; the same
  file under a planned row only is not watched".
- Not made: a contract outside `architecture/` changes unseen, and Q4 is unmet.

## AM-2

**To `source-changes`, D-7 and task 3.2: the registry and the lane.** The lint here fails on a `make`
row of `tiers.tsv` that no registry row cites and `OTHER_CHECKS` does not hold.

- D-7, add: "In `C`, every row whose `path` starts with `architecture/` gains `integrity-guard` and
  `fit` in `checks`; D-1 and D-6 are what make that true."
- Task 3.2, Files, add `C`, as a task of its own if the three-file limit is met; Done when, add:
  "`make artefact-overview` leaves no difference".
- `check-fit` is advisory at Standard, so it joins the CI job at Critical only. There the checkout is
  detached and D-6 step 1 finds no branch name: it is silent. If it is to gate, the job must
  pass `CHANGE`; that is for the owner of `source-changes`.
- Not made: `test_registry_has_no_problem` fails on `fit`.

## AM-3

**To `source-changes`, D-10 and tasks 4.1 and 4.3: the model's move.**

- D-10, add: "`MODEL_DIR ?= architecture/model` replaces the default `model` when `artefact-governance`
  is there first; its recipes use the variable. In `C` the paths of `model` and `model-files` become
  `architecture/model/schema.yaml` and `architecture/model/generated/*`. The modelling gate `examples`
  becomes `architecture/model/instances/**`."
- Task 4.1, Files, add `C`; task 4.3, Steps, add: "the `examples` gate too".
- Not made: the lint fails on `model: path`, since the scaffold then writes no `model/schema.yaml`; the
  `examples` gate can no longer pass, which nothing reports.

The page's read-back needs no amendment: its record is `openspec/architecture-read-back.txt`, outside
`architecture/`, so neither the guard nor `check-fit` sees it (`design.md`, D-6; owner, OQ-4).

## AM-4

**To `generated-views`, D-5, D-7 and a new task after 2.4: its derived files are rows.** The lint cannot see a derived file that has no tier row of its own, so this must be a task there.

- D-5, add: "In `C` the row `layer-contract` becomes `layer-contract,Layer contract of the code (hand-written
  while no component has a package),.importlinter,cosmic-python,,,components,architecture-derive,layers
  integrity-guard,`."
- D-7, add: "In `C` a new row: `use-case-pages,Use case pages of the docs
  site,build/use-cases/modules/architecture/pages/use-cases/*.adoc,project-setup,,,use-cases
  use-case-files,build-docs,,Built with the site and never committed`."
- One task, Files `C` and the overview page, Done when: "`make artefact-overview` leaves no difference".
- Not made: the overview still calls `.importlinter` a source, and nothing fails (`design.md`, RISK-7).

## AM-5

**To `product-discovery`, D-10 and task 1.2: `screens.csv` needs a row.**

- D-10, add: "`C` (`artefact-governance`): the row `screens,Screens of the
  prototype,architecture/modules/architecture/examples/screens.csv,product-discovery,architecting/use-cases,row,,,records,`."
  The phase is assumed: `product-discovery` has no workflow file.
- A task after 1.4, Files `C` and the overview page, Done when: "`test_registry_has_no_problem` passes".
  After 1.4, because the lint wants the row's path in the sample project.
- Its approved screens are planned rows, so approval also asks for a reading of the architecture page;
  the approving user is on `readers.txt` then (its D-2) and can record it.
- Not made: `test_registry_has_no_problem` fails on `screens.csv`.

## AM-6

**To `architecture-coverage`: the answer to its AM-4.** Taken here, in `design.md` D-10 and task 4.1. If it
lands second, it adds these two rows to `C` in the task that adds the tables to the sample project:

```csv
nodes,Deployment nodes,architecture/modules/architecture/examples/nodes.csv,architecture,architecting/c4,row,,,records,
stakeholders,Stakeholders,architecture/modules/architecture/examples/stakeholders.csv,architecture,architecting/drivers,row,,,records,
```

- Its table says "Verify and trace" for the nodes, a step of the skill; the registry names a workflow
  phase. Both phases, `architecting/c4` and `architecting/drivers`, are assumed.
- Its included sections are part of `architecture-page` and need no row.
- Its new tables count in the page's state (D-6 here), so its first planned node asks for a reading.
- Not made: `test_registry_has_no_problem` fails on both tables.
