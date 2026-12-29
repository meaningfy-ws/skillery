# Survey: the classifier as it exists

Secondary input, written on 2026-12-29 from a read-only checkout of the private repository
`meaningfy-ws/vaultsmith-meaningfy-tenant`. That repository is private and this one is public: this
page holds no class, definition, report or cached answer of the Meaningfy model, and no code.

## What was read

- `docs/classifier.md`, `docs/attribution.md`, `pyproject.toml`.
- The package `vaultsmith_tenant/classifier/` (domain, services, adapters, entrypoints), about 1,400
  lines in 18 files.
- `frameworks/metamodel.yaml`, the six files of `frameworks/instances/`, `frameworks/sources/`.
- The living specs `decision-tree-classification`, `classification-report` and `framework-models`.
- The archived change `2026-12-19-t6-foundational-classifier` (proposal, its decisions, the demo).
- `openspec/changes/t6-meaningfy-concepts/evidence/classification/`: the README, the reports of the
  run of 19 December, the hand-made list of leaf candidates and the answer cache.
- `tests/fixtures/gold_1.yaml` to `gold_4.yaml` and the tests that read them.

## What the tool does

`classify` reads the classes defined in one LinkML file. For each class and each framework it walks a
decision tree: it sends one question with the class's label, definition, slots and parent names to a
language model, takes the chosen option, and goes to the next question or to a leaf category. OntoClean
has no tree: its four metaproperties are asked as independent tags. After the walks it checks the
framework's constraints between a class and each of its parents. It writes two reports and never
edits the model.

## What it does well

| Strength | Why it matters for an import |
|---|---|
| The engine holds no framework name; a framework is one YAML file validated against a LinkML metamodel | A project adds or changes a framework with no code change |
| The model behind the walk is a port (`Answerer`) with four adapters: API, the `claude` command, a scripted fake, a file cache | A new answerer or a new algorithm step does not touch the walk |
| Every question and category carries its source and a status, `copied` or `derived`; a derived framework is marked `derived, unvalidated` in every report | The reader knows whose wording an answer rests on |
| Only allow-listed fields of a class are sent; the model file is read only | Safe to run on a client's model |
| Answers are cached by their full input; the number of uncached calls is capped; a run resumes from the cache | A run can be interrupted, replayed and re-reported at no cost |
| Failures are classified: retried, contained to one class, or fatal for the run | A long run does not die on one bad answer |
| Layered as domain, services, adapters and entrypoints, with tests on a fixture model | It already follows `cosmic-python` |

## What is weak

| Weakness | Consequence |
|---|---|
| A walk stops at the first `cannot_tell` | One doubtful answer, often at the root, ends the classification of that class |
| The system prompt tells the model to choose `cannot_tell` whenever the context does not decide | The model is invited to abstain on the short definitions that models usually have |
| The confidence scale is not defined, and `cannot_tell` is both a choice and a confidence value | The model states "cannot tell, medium": the confidence of an abstention has no meaning |
| Each question is asked once | Nothing says whether a second run would give the same answer |
| The model sees the question and the option labels only | The definitions of the framework's categories are never shown to it |
| The context of a class is its label, definition, slots and the names of its parents | No definition of the parent, no sibling, no description of the module, no example instance |
| One file per run; a parent defined in another file is not read | Most parent constraints stay unchecked on a model split into modules |
| The justification of an alternative, asked after a `cannot_tell`, is partly incoherent | The text meant to help the reviewer contradicts itself (named in the tool's own demo) |
| The `claude` command path sets no temperature and records the model by its alias | Two runs are not comparable by their record alone |
| A cache entry holds the answer only; its file name is a hash of the question and the context | The cache cannot be read without replaying the run on the same commit |
| A report prints no record of the run beyond the answerer and the framework version | No manifest: model commit, prompt version and settings are in a README written by hand |
| No answer agreed by people exists to compare with | Nobody knows how often a `classified` result is right |

## Generic, or of that repository

| Part | Generic | Of that repository |
|---|---|---|
| The engine: walk, alternatives, tags, constraints, run, budget | yes | |
| The answerer port and its adapters, the cache, the payload allow-list | yes | |
| The framework metamodel and the six framework files | yes, subject to the licences below | |
| The LinkML reader | yes | |
| The report writers | yes | |
| The Python package name and the command registered in `pyproject.toml` | | yes, `vaultsmith_tenant` |
| The generated Pydantic module of the metamodel, and the make target that builds and checks it | the idea | its paths and its make targets |
| The evidence notes with the passages behind each derived framework | | yes, they live in an archived change |
| The classification of the Meaningfy model, its reports and its cache | | yes, and private |
| The fixture model and the gold files | yes, as tests of the engine | |

The archived change already says it: the tool "is generic" and was built in that repository "for
now" (its DEC-1), with a no-go on extracting it in that change.

## The gold files

`tests/fixtures/gold_1.yaml` to `gold_4.yaml` are not answers agreed by people. Each lists, for the ten
classes of a toy model, the result that a scripted answerer must produce at one delivery stage of the
tool. They prove that the engine walks, stops and reports as specified. The tool's own demo compares
them with a real run and states that low agreement is expected, because the planted answers do not
follow the definitions. They can seed the engine's tests after an import; they cannot measure
reliability.

## Licences: what may be shipped

skillery is public under GPL-3.0. The table reads `docs/attribution.md` of the source repository and
adds what each licence allows here. It is a reading by an agent, not legal advice; the owner confirms
it before any file is imported, and each upstream licence is checked again at import.

| Framework | Source and its licence, as recorded | Status of our file | May skillery ship it |
|---|---|---|---|
| `d3` (DOLCE) | The D3App repository, GPL-3.0 | copied, node by node | Yes: the same licence as skillery. Keep the copyright notice, the source commit and a statement that the tree was re-encoded |
| `bfo` (BFO 2.0) | The BFO2DecisionDiagram repository, which has **no licence file**; the papers are CC BY 4.0 (2022) and CC BY-NC 4.0 (2023) | copied | **Not yet.** With no licence, all rights are reserved. The permission of one author, recorded by the owner, is not a licence to the public and does not cover the co-authors. Ways out: the authors add a licence to that repository; or the tree is re-encoded only from the 2022 paper (CC BY 4.0), if the paper holds the same questions. Text taken from the 2023 paper cannot ship: non-commercial terms do not fit GPL-3.0 |
| `ufo-ontouml` | The OntoUML specification; no licence recorded when it was read | derived, our wording | Yes for our own text, once checked that no passage is copied; record the licence of the specification |
| `ontoclean` | Guarino and Welty, a book chapter under the publisher's copyright | derived, paraphrased | Yes for our own text; no sentence of the chapter may be copied |
| `rea` | English Wikipedia, CC BY-SA 4.0 | derived from a secondary source | Yes, with credit to Wikipedia contributors; CC BY-SA 4.0 material may be used in a GPL-3.0 work, not the other way round |
| `gist` | gist 14.1.0, Semantic Arts, CC BY 4.0 | derived; a subset of its definitions is copied | Yes, with credit and a note of what was changed |

Read again on 2026-12-29, on the upstream repositories themselves: `mkeet/BFO2DecisionDiagram` still
has no licence and no licence file, its issue tracker is switched off, and its last push is of July
2023; `mkeet/D3App` is GPL-3.0, with its licence file. The owner decided: the other five ship, and a
request to the BFO authors is prepared and sent only after the owner has seen it and agreed (`qa.md`).

Three further points:

- The BFO OWL file kept beside the BFO tree was used to check labels. It need not be imported.
- The names of the seven mistake types come from the 2023 paper (CC BY-NC 4.0). The names are cited;
  no descriptive text of that paper is shipped.
- The four derived frameworks have no validation by a framework expert. That is a quality gap, not a
  licence gap.
