# Experiment data: what a project keeps

Secondary input, written on 2026-12-29. A proposal for the brainstorm, not a decision.

The owner's rule: the data of past and future experiments stay with the project that owns the model.
skillery ships the method, the script and the frameworks; it holds no project's results.

## The files, and where

One folder beside the model. The path is the project's choice; the default follows the home of the
model in UC-W20, `architecture/model/`.

```
architecture/model/classification/
  gold.yaml                 the categories people agreed, per class and framework
  runs/
    <date>-<name>/
      run.yaml              the run record: everything that makes this run comparable
      answers.jsonl         one line per model call, question and context in clear, with the answer
      results.jsonl         one line per class and framework: outcome, category, path, doubt
      report.md             the brief for people, rendered from results.jsonl
      report-detail.md      the full trail, rendered from answers.jsonl
  comparison.md             derived: one row per run, scored against gold.yaml
```

- `gold.yaml` is written by people only: the class, the framework, the category or the two defensible
  ones, who decided, who checked, the date, and the version of the model it was decided on.
- `answers.jsonl` replaces the present cache as the record. A cache keyed by a hash stays a cache: it
  may be deleted. The record must be readable without the tool and without the commit it ran on.
- `results.jsonl` is the only input of every score, so that a new measure can be computed on an old
  run without a model call.
- `comparison.md` and the two reports are generated and never edited.

## What makes two runs comparable

`run.yaml` records each item below. Two runs are comparable when they share the first group and
differ in a named item of the second.

| Group | Item |
|---|---|
| The same question | The model file or files, their commit and a content hash; the selection of classes; each framework's id, version and file hash; the version of `gold.yaml` |
| What is being compared | The method and its version; the prompt version, with a hash of the prompt text; the answerer: provider, the exact model id as resolved (never an alias), and the client version; the settings: temperature, repetitions, the order or shuffle seed of the questions, the answer scale and its values, the gap below which a class is escalated and the model it is escalated to, the context fields sent, the call cap |
| The cost and the circumstances | The tool version; who ran it and when; duration, calls, tokens and money where known; the exit state |

A run with an unknown item is kept and marked: it can be read, not compared on that item.

## The run of 19 December, brought into this form

This is work for the source repository, by a change of its own; this EPIC only says how.

1. **The record.** `run.yaml` is written from the README of that run, which names the commit, the
   answerer, the client version, the prompt version and the framework versions. Two items are
   unknown and are marked so: the exact model id (the run named the alias) and the temperature (the
   `claude` command path sets none).
2. **The answers.** The cache holds answers under hashed names. Replaying the run on the recorded
   commit with a call cap of zero reads every answer back with its question and context, at no cost,
   and writes `answers.jsonl` and `results.jsonl`. The tool must first be able to write them, which
   is part of this EPIC.
3. **The reports** are kept as they are; the hand-made list of leaf candidates becomes unnecessary
   once `results.jsonl` holds the alternative walks.
4. **It is the baseline.** Its record is what every later run on that model is compared with.

## Langfuse, optional

**Assumption, and a question for the owner.** The owner wrote "langsmith experiments". Meaningfy
traces with Langfuse, and skillery already uploads its own evaluations there as datasets and
experiments (`tools/outcome_upload.py`, `tools/trigger_upload.py`). This page assumes Langfuse is
meant.

| | Langfuse | LangSmith |
|---|---|---|
| What it is | Open-source tracing and evaluation; Meaningfy hosts its own server | The hosted tracing and evaluation service of LangChain |
| Dataset | A named set of items, each an input with an expected output | The same notion |
| Experiment | One run of a method over a dataset; each item's trace is linked and scored, and runs are compared side by side | The same notion |
| Here | The gold set is the dataset; one classification run is one experiment; the scores are those of `reliability.md` | The same mapping would hold |

The rules, whichever is meant:

- **The files are the record.** Every score and comparison is computed from the files. Nothing
  requires a server.
- **Optional and per project.** An upload happens only when the project sets the three connection
  variables for its own Langfuse project. It sends what the files hold, after the run.
- **A project decides what leaves it.** Class names and definitions go to the server on upload; a
  project with a confidential model does not upload.
