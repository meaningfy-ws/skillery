---
name: concept-classification
description: "Use when the classes of a LinkML model need an ontological category under a framework such as D3: classify, categorise, what kind of thing is this class. It walks the framework's questions and reports. Not for building or naming the model (conceptual-modelling)."
license: GPL-3.0
metadata:
  purpose: modelling
  area: cross-cutting
  subject: modelling
  type: practice
  stage: design
  maturity: experimental
---

# Concept Classification

Asked for a class's category in prose, an agent picks one by the sound of the name. This skill walks
the written questions of a framework instead, one at a time, and keeps each answer.

No model is asked yet: the answers are written by hand in a YAML file. So a report shows what
follows from those answers. It is not a judgement of the model by a machine.

## Quick Start

Use it when you have a LinkML model and want each class placed under a category, with the answers
that led there.

```
uv run <skill folder>/scripts/classify.py run <model file or folder>... \
  --framework d3 --mode walk --answerer scripted --answers <answers.yaml> \
  [--name <name> | --out <new folder>] [--class <name>]... [--max-calls <n>]
```

| Argument | Meaning |
|---|---|
| `<model file or folder>` | the LinkML schema files; of a folder, each `*.yaml` directly in it that defines a class |
| `--framework d3` | the questions and categories of D3 |
| `--mode walk` | follow the questions one by one down to a category |
| `--answerer scripted --answers <answers.yaml>` | take each answer from your file |
| `--name <name>` | names the run, `run` if not given: its folder is `classification/runs/<date>-<name>`, in the folder of the first model file |
| `--out <new folder>` | another place for the run folder; not together with `--name` |
| `--class <name>` | only this class; repeat for more; an unknown name is refused |
| `--max-calls <n>` | the most questions one start may ask, 2000 if not given |

A finished run prints its folder. The model's files are only read, and `run` never writes into a
folder that exists: give a second run of the same day another name.

A run that does not finish exits 2 and says why:

- refused at the start, for instance for an unknown class or a folder that exists: nothing is written;
- stopped on the way, by a missing answer or by `--max-calls`: the folder keeps `run.yaml` and the
  answers given so far, and has no results or reports.

The imports of a schema are not followed, so give every module file of the model, or their folder.

## The answers file

Each class name maps to its answers by question id. The ids and the question texts are in
`assets/frameworks/d3.yaml`.

```yaml
BookCopy:
  "1": {choice: "Yes", confidence: high, reason: "The whole copy is there whenever it exists."}
  "1.1": {choice: "No", confidence: high, reason: "A copy is one bound object."}
```

- Put names, question ids and `"Yes"` or `"No"` in quotes: YAML reads a bare `Yes` as true.
- `choice`, `confidence` and `reason` are all needed.
- `confidence` is `high`, `medium`, `low` or `cannot_tell`.
- A `choice` of `cannot_tell` stops the walk.
- Answer every question the walk reaches. The error for a missing one names the class and the
  question. The example stops short of a category, so a run of it ends with that error.

## Read the run folder

| File | Holds | Read it to |
|---|---|---|
| `report.md` | each class and its category | see the result |
| `report-detail.md` | per class, how the walk ended and each answer with its confidence and reason | see why, and find the answer to change |
| `run.yaml` | the settings, the hash of the answers file, the model's files and their hash, the framework's version, the classes, start, end and calls | know what the run was made of |
| `answers.jsonl` | each answer, one per line, written as it is given | check what was recorded |
| `results.jsonl` | each class and its category id, one per line | use the result in a program |

`run.yaml` holds absolute paths, which show the names of the user's folders: look before sharing it.

A class reads "no category" when its walk stops on `cannot_tell` or the framework ends without a
category. A class with no definition is not asked, and reads the same. Report it as such; do not pick
a category for it. An answer with `low` confidence does not stop the walk: only
`report-detail.md` marks the result as doubtful.

## The worksheet and the gold file

A gold file holds a person's own labels for some classes of the project, to measure results against.
The worksheet draws those classes at random and shows none of the tool's answers:

```
uv run <skill folder>/scripts/classify.py worksheet <model file or folder>... \
  --framework d3 --out <new file.md> [--size <n>] [--seed <n>]
```

It takes 30 classes if no size is given, at least one from each module while the size allows. The
same seed draws the same classes. An `--out` that exists is refused, so a filled sheet is safe.

A person fills the sheet before looking at any result; do not fill it for them. Then write the
labels in `gold.yaml`, in the project:

```yaml
model: Lending library
model_version: "1.0"
labelled_by: A. Reader
labelled_on: 2026-12-29
checked_by: B. Reader
entries:
  - {class: BookLoan, framework: d3, categories: [accomplishment, process]}
  - {class: CopyCondition, framework: d3, none_fits: true}
```

An entry has one or two category ids, the first choice first, or `none_fits: true`.

## Score and compare runs

```
uv run <skill folder>/scripts/classify.py score <run folder> --gold <gold.yaml>
uv run <skill folder>/scripts/classify.py compare <run folder> <run folder>... \
  [--gold <gold.yaml>] --out <new file.md>
```

`score` writes `scores.md` in the run folder, and replaces an earlier one. `compare` writes one table:
a column per run, a row per figure, then a row per setting that differs, its paths and hashes
shortened; without `--gold`, only the figures that need no labels. A run on another model or other
classes than the first is marked "not comparable" and is not scored. Both read finished runs only,
and not the model.

An entry of a framework that the run did not use is not scored: both files count such entries by
framework, so look there for a misspelt id. An entry whose class the run did not take, or whose
category the framework lacks, is refused by name.

Read `scores.md` so:

- "Best category right" counts the labels that the run agrees with, "none fits" entries apart.
- The table of questions shows where the answers leave the path to the label: look there first.
- The figures about "weak", "firm", the runner-up and the mean share say nothing in the mode `walk`.
- A share over few entries says little: quote it with its count, "4 of 7".
- It holds for this project's labels and this run only. The skill ships no accuracy figure; do not
  give one.

## Not yet

- No model answers the questions.
- No other framework than `d3`, and no other mode than `walk`.
- No runner-up, band or second look. The confidence shown is the one you wrote.
- No way to go on with a stopped run: start a new one.

## Boundary & Related Skills

**Owns:** placing the classes of an existing model under the categories of a framework, the
report of that placement, and its scores against a person's labels.

**Does NOT own:**
- the domain model, its terms, names and definitions → `conceptual-modelling`;
- LinkML authoring, generation and its quality gates → `linkml-engineering`;
- questions with an exact answer that a reasoning engine can check → `formal-reasoning`.
