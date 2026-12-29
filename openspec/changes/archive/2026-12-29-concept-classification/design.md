> Derives from: the EPIC `concept-classification` in `proposal.md`

## Records touched

Read: the use case `conceptual-modeller-and-ontology-engineer` (UC-W20), the specs
`external-dependency-register` and `lean-skill-standard`, `inputs/`. Changed: the register
`dependencies.yaml`, `bundles.yaml`, the use case's `catalogue.yaml`, the component rows
(`architecture/modules/architecture/examples/components.csv`). New specs: `concept-classification`
and `classification-experiments` (`specs/`); the spec of UC-W20 is generated from the use case.

## Context

Read on develop at `b88cb71f` (2026-12-29). Names used below: `SKILL` is
`skills/concept-classification`, `PKG` is `SKILL/scripts/classifier`, `FW` is
`SKILL/assets/frameworks`, `FIX` is `tests/fixtures/concept_classification`, `SRC` is the read-only
checkout of `meaningfy-ws/vaultsmith-meaningfy-tenant` at commit `b6052aaf` (a private repository
Meaningfy owns), folder `vaultsmith_tenant/classifier`.

- `tests/test_own_code_gate.py` fails on any `pyproject.toml` tracked under `skills/`; `uv.lock` is
  git-ignored. The two packages in skills (`platform_state`, `portfolio`) declare no dependency.
- `make check-own-code` runs Ruff on `skills/` (`ruff.toml`: Python 3.10 target, lines of 100,
  complexity 10, no magic number, no `os.environ` outside a file named `config_resolver.py`). mypy
  reads `tools/` only.
- `tests/test_code_records.py` asks that every `.py` under `skills/` belongs to one component row.
- The lint has no rule on `scripts/` or `assets/`; files under `references/` count in the 24,576
  bytes of `prose_budget`. Its check `agent_conformance` asks that each skill of an agent stands in
  the Background of `tests/features/agents/<agent>.feature`.
- CI installs `pyyaml` and `linkml==1.12.1` (which brings `linkml-runtime` and `pydantic`). Tests
  live in the root `tests/` and reach a skill's package through `sys.path`.
- `tools/outcome_upload.py` posts to Langfuse over HTTP with the standard library, through
  `tools/langfuse_route.py`. A skill's package ships alone and cannot import from `tools/`.
- The failure case this change answers is the run of 19 December (`inputs/reliability.md`): most
  walks ended on "cannot tell".
- Impact: none owed. Every Python file is new; the edited files hold no indexed symbol.
- No test of this change calls a model. The first real run is in a project, announced (D-11).

## Decisions

### D-1 The package is a folder of modules behind one entry script (RISK-7)

A package with a `pyproject.toml` cannot live in a skill. The dependencies are declared in the entry
script, as inline script metadata, which `uv` reads:

```python
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6", "pydantic>=2.11", "linkml-runtime>=1.8"]
# ///
```

- `SKILL/scripts/classify.py`: the block above, a docstring naming the origin (`SRC`, its commit,
  "imported and adapted"), then it puts its own folder on `sys.path` and calls
  `classifier.entrypoints.cli.main`. Run as `uv run <skill folder>/scripts/classify.py <command>`.
- `PKG`: `domain/`, `services/`, `adapters/`, `entrypoints/`, each importing only leftwards
  (`cosmic-python`).
- Tests: `tests/test_cc_*.py`, with `sys.path.insert(0, "skills/concept-classification/scripts")`.

Because: it passes the gates as they are, adds no file to the user's project, and follows
`platform_state`. So: no `pyproject.toml`, lock file or `ruff.toml` under `SKILL`, and no entry in
`ruff.toml`'s ignore list. Trap: do not fix a Ruff finding by an ignore comment or by a change to
`ruff.toml`.

### D-2 The skill is registered in stage 1, with text that is true at each stage

The lint refuses an unregistered skill folder. Stage 1 adds: `SKILL/SKILL.md` (type `practice`, the
six facets, *Boundary & Related Skills*, a description of at most 320 characters); the skill in
`meaningfy-architecture` of `bundles.yaml`; one positive and one near-miss probe (near miss of
`conceptual-modelling`) in `tests/trigger_probes.yaml`; a row in
`skills/skill-orchestration/references/meaningfy-architecture.md`; `served_by` in
`architecture/use-cases/conceptual-modeller-and-ontology-engineer/catalogue.yaml`; one component row
(`package` `skills/concept-classification`, `runs_on` `DN-3`, status `draft`); and five entries in
`dependencies.yaml`: `uv` and `Claude Code CLI` (`cli-tool`), `PyYAML`, `pydantic`, `linkml-runtime`
(`framework`, `optional: true`, `used_by` the skill). `Langfuse` gains the skill in `used_by` in
stage 6. So: `make bundles` and `make skill-inventory` follow, and their output is committed as
generated. Trap: `SKILL.md` describes only what the stage's code does; stage 6 completes it.

### D-3 What is imported, and what is not

| From `SRC` | To | Change |
|---|---|---|
| `domain/context.py`, `ports.py`, `results.py` | `PKG/domain/types.py` | merged; `justify` dropped; a class context gains `module` |
| `domain/framework.py`, `generated/frameworks` | `PKG/domain/framework.py` | the model written by hand in pydantic |
| `frameworks/metamodel.yaml` | `SKILL/assets/framework-metamodel.yaml` | gains `attribution` (D-4) |
| `adapters/linkml_reader.py`, `payload.py` | `PKG/adapters/linkml_reader.py` | merged; reads several files |
| `adapters/fake_answerer.py` | `PKG/adapters/scripted_answerer.py` | reads answers from a YAML file |
| `adapters/claude_cli_answerer.py`, and the prompt, schema and parsing of one question in `anthropic_answerer.py` | `PKG/adapters/claude_cli_answerer.py` | one class, no API client |
| `adapters/report.py`; `services/walk.py`, `tags.py`, `constraints.py`, `run.py`; `entrypoints/cli.py` | the same names | `run.py` without the findings |

Not imported: the API client of `anthropic_answerer.py` (no paid API), `alternatives.py`,
`file_cache.py` (D-9 replaces it), `bfo.yaml`, every test that names a class of the Meaningfy model,
every report, cache and fixture. Each imported file is adapted to the Ruff settings and Python 3.10.

*The model* is the schema files given to a command: files, or a folder, of which every `*.yaml`
directly in it that defines a class is taken (subfolders are not read). Each file is a *module*;
its imports are not followed. The model's hash is the SHA-256 of the files' contents in the order of
their sorted paths. `--class <name>`, repeatable, limits a command to the named classes; an unknown
name exits 2.

So: the walk stays as imported, as the mode `walk`: it is the baseline of the success measure. The
constraints run in the modes `tree` and `question` only. Trap: a builder reads `SRC` and never
writes there; no class name, definition or answer of `SRC`'s model is copied, and `FIX` is invented
(RISK-8).

### D-4 A framework file carries its attribution, and is imported after its licence is read

Each file of `FW` starts with `attribution`: `source` (URL), `licence`, `retrieved` (commit or
date), `checked_on`, `status` (`copied` or `derived`), `changes`. `THIRD_PARTY_NOTICES.md` gets one
section, written with D3, that names `FW` and says each file states its own source and licence.

| File | Check, on the day of the import | Expected |
|---|---|---|
| `d3.yaml` | `gh api repos/mkeet/D3App --jq .license.spdx_id` | `GPL-3.0` |
| `gist.yaml` | `gh api repos/semanticarts/gist --jq .license.spdx_id` | `CC-BY-4.0` |
| `rea.yaml` | the licence line of the Wikipedia page its `source` fields name | CC BY-SA 4.0 |
| `ufo-ontouml.yaml`, `ontoclean.yaml` | each question and tag text read beside the source its `source` field names | our own wording, no sentence copied |

Because: DEC-6. So: a check that gives another result stops the task; the framework is left out and
the lead is told (error matrix). No `bfo.yaml`. Trap: the text of a `copied` question is never
edited; D3 is `copied`.

### D-5 One call asks every question, each with its premise

An ask holds the question's id, its text as in the file, its premise and its options. The premise is
written by code from the one path that leads to the question: `Suppose: <text> -> <option label>`,
one per step, none for the first question. The asks of one call are shuffled with
`random.Random(seed + run)`. The answer rule:

- options labelled exactly `Yes` and `No`: one word; its value goes to `Yes`, 1 minus it to `No`;
- any other question, and each OntoClean tag: one word for each option.

The model replies in JSON: `{"answers": [{"question": id, "reason": one line that states the
assumption made, "word": w}]}`, or `"options": {"1": w, "2": w}` (the option's position) instead of
`"word"`. The class is described by its label, definition, slots and parent names, as in `SRC`.

| Mode | Prompt | Asks per call |
|---|---|---|
| `tree` | the new prompt, version `tree-1` | every question of the framework, each with its premise |
| `question` | the same prompt and reply form | one question, with its premise |
| `walk` | the prompt, schema and parsing of `SRC`, unchanged, "cannot tell" included; version `walk-1` | one question, no premise, no scale |

Trap: the new prompt offers no "cannot tell" and asks for no number; a number in a reply is not read.

### D-6 Scoring

1. A word becomes its value on the scale (D-8). For a question with a word per option, the values
   are divided by their sum.
2. Over the runs, the value of each option is the arithmetic mean.
3. The score of a leaf or a way out is the product of the option values on its path. Over one tree
   they add up to 1.
4. Leaves are ordered by score; equal scores keep the order of the file. The best category is the
   first leaf that is not a way out, the runner-up the second. When a way out scores higher than the
   best category, the result carries it as `outside: <question id>: <option label>` (DD-40).
5. A tag is a tree of one question: best value, runner-up, no product. A framework of tags
   (OntoClean) gives one result line whose `tags` hold, per tag, the best value, the runner-up, the
   band and the figures; the line's own band is the weakest of its tags' bands, so one weak tag
   sends the whole call to the second look.

Worked example, a toy tree: Q1 `Yes` -> Q2, `No` -> leaf C; Q2 `Yes` -> leaf A, `No` -> leaf B.
Averages Q1 0.75, Q2 0.25: A 0.1875, B 0.5625, C 0.25. Best B, runner-up C.

### D-7 The band

A difference of two values shrinks as a question gets more options, so the band uses a ratio. The
*lead* of a step is `v / (v + u)`: `v` the averaged value of the option taken, `u` the highest
averaged value of another option of that question. It is 0.5 when the two are level, and is rounded
to 6 decimals before it is compared. For the best category and the runner-up: `deciding` is the lead
at the question where their paths part; `weakest` is the lowest lead on the best path; `share` is the
part of the runs whose own best category, from that run's values alone, is the reported one.

| Band | Rule, tested in this order |
|---|---|
| `weak` | `deciding` < 0.6, or `weakest` < 0.5, or `share` < 0.6, or `outside` is set, or an answer on the best path is missing |
| `firm` | `weakest` >= 0.9 and `share` >= 0.8 |
| `leaning` | every other case |

Examples, five runs each. All "yes" and "no" along the path: leads 0.95, `firm`. All "probably":
leads 0.75, `leaning`, on a question of 2 options and of 8 alike. Three runs "yes" and two "no" at
the deciding step: average 0.59, `weak`. The toy tree of D-6: `deciding` 0.75 at Q1, `leaning`.

The *assumption* of a result is the reason given at the deciding question by the run with the
highest value there for the option taken; the earliest run when level. Because: DEC-14, and one rule
for every number of options (DEC-13). Trap: no band is derived from a product. The *weakest
step* is the one with the lead `weakest`; the result names it when its lead is below `deciding`
(DD-109).

### D-8 Settings

| Setting | Default | Note |
|---|---|---|
| `mode` | `tree` | `tree`: D-5; `question`: one call per question, same scoring; `walk`: the baseline |
| `scale` | `four` | the words offered: `four`: yes, probably yes, probably no, no; `five` adds unclear |
| `scale_values` | 0.95, 0.75, 0.25, 0.05; unclear 0.5 | the value of each word; a project may set them (DEC-14), never rising from a surer yes to a surer no (DD-110) |
| `runs` | 5 | 1 in the mode `walk` |
| `seed` | 0 | |
| `answerer`, `answers` | `scripted`, none | `scripted` with the path of its answers file, whose SHA-256 the run records too (DD-34), or `claude` |
| `model`, `second_look_model` | `haiku`, `sonnet` | names the `claude` command takes |
| `jobs` | 6 | calls at once |
| `band_limits` | 0.6, 0.5, 0.6, 0.9, 0.8 | the five figures of D-7, in its order |
| `describe`, `second_look` | off, on | D-11; neither applies in the mode `walk` |
| `calibrated_from` | none | the path of a gold file; the tool reads it from `--settings` only |

Settings come from the command line or a YAML file given with `--settings`; a run records all of
them, with the frameworks and classes chosen. `five` is one more list of words and nothing else: it
keeps the handout's scale possible so that a project's set may compare the two
(`evidence/decisions-log.md`, D-8); `four` is the default (DEC-10). While `calibrated_from` is none,
every report has, right under its title: "The bands are not calibrated: the scale and the limits are starting
guesses."

### D-9 The record of a run

`--out` names the run folder; its default is `<folder of the first model file>/classification/runs/
<date>-<name>/`, `--name` defaulting to `run`. A folder that exists is refused with exit 2; a run
continues only by `classify run --resume <run folder>`, which takes every setting and the model's
files from `run.yaml` and accepts no other option than `--max-calls` and `--yes`. `--max-calls`
counts the calls of one start and is not a recorded setting.

| File | Content |
|---|---|
| `run.yaml` | the settings, the model's files and hash, the frameworks with their versions, the classes with their module and parent names, the tool version (`__version__` in `PKG/__init__.py`, set by hand; 0.4.0 from stage 6 on, 0.3.0 in stages 3 to 5), the prompt version, the model name the answerer reported, start and end, `calls`: the number of lines in `answers.jsonl` (DD-45) |
| `descriptions.jsonl` | with `describe`: one line per class, its statements; a class with a line is not described again |
| `answers.jsonl` | one line per call, in clear: `key`, `class`, `module`, `framework`, `framework_version`, `mode`, `run`, `look` (1, or 2 for a second look), `model`, and `answers` (per question: its id, the word or the words per option, the reason) |
| `results.jsonl` | one line per class and framework: best, runner-up, band, the three figures of D-7, the assumption, the weakest step, `outside`, every leaf's score, missing answers, `second_look` (`none`, `done`, `pending`, or `failed` when it brought no readable answer, DD-96) and the first result when a second look replaced it |
| `report.md`, `report-detail.md` | D-12 |

`key` is the SHA-256 of prompt version, model, class payload (with its description, when there is
one), framework id and version, question ids, the scale's words, run index, seed and look. Every
answerer is wrapped by one recording answerer (`PKG/adapters/recorded_answerer.py`): a call whose
key is in `answers.jsonl` is not made, in every mode. A last line that is not whole JSON is dropped
when the file is read. `results.jsonl` and the reports are written when every call of look 1 is
recorded; a run ended by its cap or by a failure leaves `run.yaml`, `answers.jsonl` and
`descriptions.jsonl`.

In the mode `walk` a result line holds the leaf reached, or none, and the tags; band, runner-up and
figures are empty, and there is no second look and no constraint. `score` counts such a line in "no
category" or by its leaf, and never as weak.

`classify rescore <run>` writes the results and reports again from `answers.jsonl`, `run.yaml` and
the framework files, with no call and without the model's files; the constraints use the parent
names in `run.yaml`. `--settings` may give new `band_limits`, `scale_values` and `calibrated_from`,
which it records. For a result that is weak at its first look, it uses the lines of look 2 when they
exist and writes `second_look: pending` when they do not; `--resume` then makes those calls. For a
result no longer weak, the lines of look 2 are left unused. On a run in the mode `walk` it rewrites
the same lines. Trap: nothing is written outside the run folder, and never into the model.

### D-10 The gold set, the worksheet, the scores, the comparison

- `gold.yaml`, beside `runs/`: `model`, `model_version`, `labelled_by`, `labelled_on`, `checked_by`,
  and `entries`, each a `class`, a `framework` and either `categories` (one or two ids) or
  `none_fits: true`. For a framework of tags an entry also names its `tag`, and `categories` are
  values of that tag; it is scored against that tag's best value and runner-up. *The gold path* is
  the path to the first category listed.
- `classify worksheet <model> --framework <id> --size 30 --seed <n> --out <file>` draws the classes
  with `random.Random(seed)`: one from each module while the size allows, the rest from all classes
  left. It writes a Markdown sheet: per class its label, definition, slots and parents; then the
  framework's categories. It reads no run. A model with fewer classes than the size gives all.
- `classify score <run> --gold gold.yaml` writes `<run>/scores.md`: the share with no category; the
  share weak; of the gold entries with categories, the share whose best is among them, and whose
  best or runner-up is; per question on the gold path, the share of averaged answers that point
  along it; of the wrong ones, the share marked weak, and of the firm ones, the share right; the
  mean `share`; the calls. Entries with `none_fits` are counted on a line of their own.
- `classify compare <run>... [--gold gold.yaml] --out <file>` writes one column per run and one row
  per figure, except those per question (without `--gold`, only those that need no gold), then one
  row per setting that differs, by its short name (DD-39). A run with another model hash or class set is marked "not comparable".

### D-11 Calls on the subscription

- **The command.** `claude -p --model <model> --output-format json --tools "" --setting-sources ""
  --strict-mcp-config --no-session-persistence --system-prompt <prompt> --json-schema <schema>`, as in `SRC`, with a
  time limit of 300 seconds. The child's environment is built in `PKG/adapters/config_resolver.py`:
  a copy of the caller's environment, `HOME` and the login included, without `ANTHROPIC_API_KEY`,
  so that a key in it never pays for a run. Of the names that start with `ANTHROPIC` or `CLAUDE`
  only two are passed on (DD-93). Tests replace the function that starts it.
- **Announcement.** With the answerer `claude`, in every mode, the command prints the calls it will
  make, the model and `jobs`, and stops; it runs only with `--yes`. `tree`: classes x frameworks x
  runs. `question`: classes x questions and tags of the frameworks x runs. `walk`: at most classes
  x the sum over the frameworks of the longest path, or of the tags. Plus one per class with
  `describe`. The second look is announced as "at most as many again". The skill tells the agent
  to show the announcement and wait for the owner.
- **At once and capped.** A thread pool of `jobs`; one lock guards the writes to `answers.jsonl`.
  `--max-calls` (default 2,000, also on a resume) ends the run cleanly, to be resumed.
- **Second look.** After scoring, each `weak` result is asked again with `second_look_model`, with
  the same runs, as look 2; its result replaces the first, which stays in the line. One line per
  class and framework remains.
- **Describe.** One call per class returns statements, each `stated` or `assumed`; they are stored
  in `descriptions.jsonl`, added to the class in every ask, and the assumed ones are listed in the
  report.

### D-12 The report

`report.md`: the calibration line (D-8); one table per framework with class, best category, band,
runner-up, assumption, the weakest step and `outside` when set, and a column per tag; `weak` rows first; then the
findings of the constraints. A framework of tags only has no columns for a category. `report-detail.md`: per class and framework the answers per question and, in the modes
`tree` and `question`, every leaf's score. In the mode `walk`, `report.md` has class and category
only, and a stopped walk reads "no category".

### D-13 Langfuse

`classify upload <run> --gold <gold.yaml>` posts the gold entries as a dataset and the run as an
experiment, over HTTP with the standard library, as `tools/outcome_upload.py` does. `config_resolver.py` reads the three
connection variables; without them the command names the missing ones and exits 2. It writes no
file. Nothing else depends on it.

It goes to the server in `LANGFUSE_BASE_URL` only: https, or http to this computer, and no redirect
is followed. Per entry it sends the class name, framework, tag, label, best category or value, band,
the state of the second look, whether asking failed, and the score `right` (1 or 0), or `doubt-shown`
for a "none fits" label; for the run, the model's name and version from the gold file, the name of
the run folder, its start, and whether its bands are calibrated. It sends no definition, slot,
parent, reason, description, path or person's name. No message shows a key or quotes a reply. The
ids are worked out from the entry and the run, so the same entries overwrite; an entry taken out, or
changed to or from "none fits", leaves its old score. A server that refuses or cannot be reached
gives exit 3 (DD-103, DD-113).

### D-14 Six stages, each shown on `FIX` with the scripted answerer

| Stage | Shows |
|---|---|
| 1 | from a model to a readable report: the baseline walk, D3 |
| 2 | the record of a run, a gold file scored, two runs compared |
| 3 | the new method on D3: every class a best category and a band. Riskiest task: 3.2 |
| 4 | the five frameworks, OntoClean and the constraints included |
| 5 | the `claude` answerer in the three modes: announcement, calls at once, resume, second look, description |
| 6 | the method for the modeller, the agent, the docs, the upload |

Because: the measures exist before the method changes (DEC-2), and the first result is early.

## Algorithm / approach

`classify run <model> --framework <id>...`: read the model into class contexts; load each
framework; build the asks (D-5); for each class, framework and run, take the answers from
`answers.jsonl` or the answerer; score (D-6, D-7); second look (D-11); write the record (D-9).
Scoring is a pure function of answers, settings and framework, in `PKG/domain/scoring.py` and
`bands.py`.

## Invariants

From `inputs/qa.md`, accepted by the owner with the shape.

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | The scores of all leaves and ways out of one tree add up to 1, within 1e-9 | state | holds: the example of D-6; breaks: an option left out of the division | create: scoring a result; update: rescore; replace: second look; delete: none; bulk or import: a framework file with a new shape; internal: none | model: `scoring.py` | builder: one property over generated trees and answers, task 3.2, which every path calls |
| INV-2 | In the modes `tree` and `question`, `results.jsonl` holds exactly one line with one band for each class and framework, and one best category where the framework has leaves | state | holds: equal scores keep the file order; breaks: a second look appends a second line | create: a run; update: rescore; replace: second look; delete: none; bulk or import: none; internal: a resumed run | service: `tree_run.py` | builder: one example per path: a run in task 3.4, rescore in 3.6, second look in 5.6, resume in 5.4 |
| INV-3 | The results are a function of `answers.jsonl`, `run.yaml` and the framework files | state | holds: `rescore` with the model's files removed gives the same lines; breaks: scoring calls the answerer or reads the model | create: a run; update: rescore, also with new limits; replace: second look; delete: none; bulk or import: none; internal: a resumed run | service: `tree_run.py` | builder: one example per path: a run in task 3.4 (the same record gives the same lines twice), rescore in 3.6, second look in 5.6, resume in 5.4 |
| INV-4 | No number written by the model enters a score | state | holds: "0.9" in a reply is a missing answer; breaks: a figure parsed from a reason | create: parsing a reply; update: none; replace: none; delete: none; bulk or import: none; internal: none | model: `types.py` | builder: one example, task 3.1 |
| INV-5 | The text of a question in an ask equals its text in the framework file | state | holds: the premise is a separate field; breaks: the premise merged into the text | create: building an ask; update: none; replace: none; delete: none; bulk or import: none; internal: none | service: `tree_run.py` | builder: one property over the files of `FW`, task 3.4 |
| INV-6 | A command writes only inside its run folder or to its `--out` file, and never changes the model | history | holds: the model's hash is equal before and after; breaks: a result written beside the schema | create: run, worksheet, score, compare; update: resume, rescore; replace: none; delete: none; bulk or import: upload; internal: none | service: `cli.py` | builder: one example per command: tasks 1.11, 2.4, 2.5, 3.6, 5.4 and 6.4 |

## Error matrix

| Failure | How it is detected | Handling |
|---|---|---|
| A licence check gives another result | D-4's command or reading | stop the task; leave the framework out; tell the lead |
| A reply lacks a question, answers it twice with different words, or holds a word outside the scale | parsing | ask that call once more; then record the answers as missing, with the neutral value (0.5, or 1 over the number of options); a result with a missing answer on its best path is `weak` |
| The `claude` command fails or passes the time limit | exit code, timeout | try twice more, 5 seconds apart, but not after HTTP 401 or 403 or when the command cannot be started; then end the run with exit 3, the record kept, to be resumed |
| The usage limit of the subscription is reached | the command's message | the same: exit 3, resume later |
| `--max-calls` is reached | the counter | keep the answers, write no results unless the first look is complete (DD-85), exit 0 with "continue with --resume" |
| `--class` names an unknown class | at the start | exit 2 with the name |
| The run folder exists | at the start | exit 2 with "use --resume" |
| `--resume` meets another option, or a model whose hash differs from `run.yaml` | at the start | exit 2; nothing is called |
| The last line of `answers.jsonl` is cut | reading | drop it; its call is made again |
| A framework file breaks the metamodel, or a question is reached twice | the loader | exit 2 with the node's id |
| A gold entry names an unknown class or category | `score` | exit 2 with the entry |
| A Ruff finding in an imported file | `make check-own-code` | rewrite the code; never an ignore (D-1) |
| `make lint` refuses the skill | its message | complete the registration of D-2; never a lint exception |
| `CHANGELOG.md`, `bundles.yaml`, `dependencies.yaml` or `openspec/roadmap.yaml` conflict with develop | the merge | keep both sides, run the generators again |

## Risks / Trade-offs

RISK-1 to RISK-8 of `proposal.md` stand. RISK-7 is closed by D-1. Added:

- **RISK-9** Scope trap: a builder improves the imported walk. Possible. Cut: D-3, the walk is the
  baseline and stays as imported.
- **RISK-10** `uv` resolves newer versions of a dependency than the tests used. Possible, low.
  Accepted: lower bounds only; `run.yaml` records the tool version.
- **RISK-11** The reply for D3's 24 questions is cut short. Unknown before a real run. Mitigated:
  missing answers are recorded and make the result `weak`; the mode `question` remains.
- **RISK-12** The three files pass the byte budget of `clarity-gate` for LARGE. Certain. Accepted:
  the proposal holds 16 decisions (`evidence/decisions-log.md`).
- **RISK-13** The limits of D-7 are guesses, and a hedged answer may still read `leaning` where a
  person would say weak. Certain until a project calibrates. Accepted: DEC-14 and the calibration
  line.

## Open Questions

None for delivery. The closing round was taken by recommendation (`evidence/decisions-log.md`).
