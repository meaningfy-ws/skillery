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
  --out <folder> [--class <name>]... [--max-calls <n>]
```

| Argument | Meaning |
|---|---|
| `<model file or folder>` | the LinkML schema files; of a folder, the `*.yaml` files directly in it |
| `--framework d3` | the questions and categories of D3 |
| `--mode walk` | follow the questions one by one down to a category |
| `--answerer scripted --answers <answers.yaml>` | take each answer from your file |
| `--out <folder>` | where the two reports are written |
| `--class <name>` | only this class; repeat for more; an unknown name exits 2 |
| `--max-calls <n>` | the most questions one start may ask |

A question with no answer in the file ends the run with an error that names it.

## Read the reports

| File | Holds | Read it to |
|---|---|---|
| `report.md` | each class and its category | see the result |
| `report-detail.md` | the answers to each question, per class | see why, and find the answer to change |

A walk that stops, for instance on "cannot tell", reads "no category". Report it as such; do not
pick a category for it.

## Not yet

- No model answers the questions.
- No other framework than `d3`, and no other mode than `walk`.
- No confidence, runner-up or second look.
- No record to resume a run from, no scoring against a gold set, no comparison of runs.

## Boundary & Related Skills

**Owns:** placing the classes of an existing model under the categories of a framework, and the
report of that placement.

**Does NOT own:**
- the domain model, its terms, names and definitions → `conceptual-modelling`;
- LinkML authoring, generation and its quality gates → `linkml-engineering`;
- questions with an exact answer that a reasoning engine can check → `formal-reasoning`.
