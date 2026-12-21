# Skillery living specification: architecture as documentation

Dec 20, 2026 · @Eugeniu Costetchi

## Summary

A project keeps a single source of truth: one living specification, in one place, written in the present tense, and it is the text its owner actually reads. It is the requirements, the model, the architecture and the documentation at once, so there is no second copy that could drift. It grows out of a conversation, changes only through a change that carries deltas, and everything else is generated from it. This handover defines that framework and eleven packages that build it into Skillery.

**Companions.** [Skillery coding toolkit](https://claude.ai/artifact/7CqyeucuKbnssmRKA1iEoA) covers the checks on code (packages WP 1 to 12). [Skillery modelling and architecture toolkit](https://claude.ai/artifact/NvGskCtPFgcakx91jkwiaC) covers the model, the architecture records and the kinds of work shape (MA 1 to 9). The packages here are LS 1 to LS 9.

**Basis.** The bundles `meaningfy-building`, `meaningfy-core` and `meaningfy-architecture`, version 4.4.0, as synced on 20 December 2026.

**Scope.** What is true of the system: reference and explanation. Pages that teach, tutorials and how-to guides, are out of scope for now; the framework gives them one hook and no more.

### The framework in seven statements

1. **A single source of truth, in one place.** One folder holds everything that is true. Each fact has exactly one home in it, and everything outside it is generated from it or cites it.
2. **What is read is what is true.** The source is the text the owner reads and corrects. A file nobody reads cannot be validated by a person, so it cannot be the source; it can only be generated from the source.
3. **The use case is the requirement.** Behaviour is stated once, as a use case with its scenarios. OpenSpec spec files and Gherkin features are projections of it, never written by hand beside it.
4. **From a story to the source.** The owner tells the story, an agent derives the artefacts, and the owner reads them back and corrects them. Only then are they the source.
5. **Present tense.** Every statement is true now, or carries a flag saying it is planned and by which change.
6. **One way to change.** A shape is a bet and lives for one cycle. A change is a delta and lives until it is archived. The source is permanent, and nobody edits it directly: the archive merges the deltas.
7. **Documentation is the source, rendered.** Reference and explanation pages are the source itself or a deterministic rendering of it. A stale view, a statement the code contradicts, or a planned statement no change will realise, fails a gate.

| LS | Change | Closes | Effort |
| --- | --- | --- | --- |
| 1 | A framework skill, `living-specification`, that states the seven rules once, with a lint for facts stated twice | The method is spread over five skills and none owns the whole | Small |
| 2 | A change carries deltas for the use cases, the model and the other records, and the archive merges them all | Only OpenSpec spec files have deltas, and the owner does not read those | Medium |
| 3 | The draft, planned and present status, with its lint | The architecture page describes one build iteration, in draft, and ages from the day it is written | Small |
| 4 | Documentation pages typed as source, generated, view or hand-written, with a freshness gate | The requirements page is typed by hand beside what it repeats | Medium |
| 5 | arc42 as the coverage checklist; two missing drawers added | Cross-cutting concepts and a standing risk register have no home | Small |
| 6 | The fit test at intake | Nothing decides whether a new requirement needs an architecture shape first | Small |
| 7 | A generated orientation index as the agent’s first read | Agents read whole documents to find three facts | Small |
| 8 | The pages-owed list generated from identifiers | Finding stale pages is a manual search for old wording | Small |
| 9 | Stewardship widened from the specs to the whole source | `spec-stewardship` cares for `openspec/specs/` only | Small |
| 10 | The use case is the requirement: OpenSpec spec files are generated from use cases | Behaviour is written twice, as use cases and as spec files, and only one of the two is read | Medium |
| 11 | From story to source: derive, read back, correct | An artefact an agent derived can become the truth without its owner having read it | Small |

LS 10, LS 2 and LS 4 carry most of the effect. LS 10 and LS 2 each open with a spike.

## The framework at a glance

*Diagram: Architecture changes only through a change; documentation is its view (the loop · 8 steps from a new requirement to updated documentation)*

New requirement · a need, a defect, · a changed driver\
Fit test · does it fit today's · decisions and model?\
Shape · the business bet, · of one kind\
Change · the PLAN and the · deltas to the truth\
Build and check · code, gates, · acceptance\
Archive · deltas merge; planned · becomes present\
Living specification · use cases, model, records, · in the present tense\
Documentation · generated views and · a few taught pages\
is read by

Read it clockwise from the top left. A new requirement is first tested against the living specification. The answer decides the kind of shape. The shape yields a change, which holds the plan and the deltas. After the build passes its gates, the archive merges the deltas, and the documentation is rendered again from the result.

The loop is the same in every phase of a project. What differs between designing, building and maintaining is only which kind of shape dominates.

## Four views

The four diagrams below show the same framework from four sides: the process, the folders, the derivations and the status of a statement.

### View 1: the process

A story becomes the source only through the owner’s read-back. After that, every new requirement passes the fit test, becomes a shape of one kind, and returns to the source through a change and its archive.

```mermaid
flowchart LR
  story["Story<br/>the owner tells it"] --> derive["Derive<br/>an agent drafts the artefacts"]
  derive --> readback{"Read back<br/>the owner corrects"}
  readback -- "not right" --> derive
  readback -- "read and corrected" --> source[("Source<br/>architecture/")]
  req["New requirement"] --> fit{"Fit test"}
  source -. "is read by" .-> fit
  fit -- "needs a decision" --> arch["Architecture shape"]
  fit -- "needs a model change" --> mod["Modelling shape"]
  fit -- "fits" --> dev["Development shape"]
  arch --> change["Change<br/>PLAN and deltas"]
  mod --> change
  dev --> change
  change --> build["Build and gates"]
  build --> archive["Archive<br/>merge the deltas"]
  archive --> source
  source --> gen["Generate<br/>specs, code, site"]
```

### View 2: what sits in which folder

Thick borders mark the single source of truth. Dashed borders mark what is generated and never edited. Plain borders mark what is written by hand outside the source: work in flight, behaviour in code, and teaching pages.

```mermaid
flowchart TB
  subgraph A["architecture/ : the single source of truth"]
    drivers["drivers"]
    uc["use-cases/ with scenarios"]
    model["model/ in LinkML"]
    contracts["contracts/"]
    structure["structure"]
    decisions["decisions/"]
    risks["risks"]
  end
  subgraph O["openspec/"]
    inputs["changes/ID/inputs/ : the story"]
    shape["changes/ID/proposal.md : the shape"]
    plan["changes/ID/design.md and tasks.md : the PLAN"]
    deltas["changes/ID/ deltas to the source"]
    archived["changes/archive/ : history"]
    specs["specs/"]
    index["config.yaml : orientation index"]
  end
  subgraph C["src/ and tests/"]
    behaviour["services, adapters, entrypoints"]
    tests["unit and integration tests"]
    genmodels["models"]
    features["tests/feature/"]
  end
  subgraph D["docs/"]
    teach["tutorials and how-to guides"]
    srcpages["source pages, shown as written"]
    views["view pages"]
    genpages["reference pages"]
  end
  subgraph R["repository root"]
    il[".importlinter"]
  end
  classDef src stroke-width:4px
  classDef gen stroke-dasharray:6 4
  class drivers,uc,model,contracts,structure,decisions,risks src
  class specs,index,genmodels,features,srcpages,views,genpages,il gen
```

### View 3: what is derived from what

Each arrow is a `make` target or a generated skeleton. Nothing on the right is edited by hand.

```mermaid
flowchart LR
  uc["use-cases/"] -->|make specs-project| specs["openspec/specs/"]
  uc -->|make specs-project| features["tests/feature/"]
  model["model/"] -->|make generate-models| code["models, JSON Schema, OWL, SHACL"]
  model -->|make docs-generate| glossary["glossary and model reference"]
  contracts["contracts/"] -->|make api-docs| apiref["API reference"]
  contracts -->|skeleton| ctests["contract tests"]
  structure["structure"] -->|make architecture-derive| il[".importlinter"]
  structure -->|make architecture-derive| c4["C4 diagrams"]
  drivers["drivers"] -->|skeleton| fitness["fitness tests"]
  decisions["decisions/"] -->|named command| confirm["Confirmation checks"]
  whole["all of architecture/"] -->|make index| index["openspec/config.yaml"]
  whole -->|make docs-generate| site["docs site"]
  classDef src stroke-width:4px
  classDef gen stroke-dasharray:6 4
  class uc,model,contracts,structure,drivers,decisions,whole src
  class specs,features,code,glossary,apiref,ctests,il,c4,fitness,confirm,index,site gen
```

### View 4: the status of a statement

A statement in the source is in one of three states, and only two events move it forward: the owner’s reading and the archive of the change that realises it.

```mermaid
stateDiagram-v2
  [*] --> Draft: an agent derives it from the story
  Draft --> Draft: the owner corrects it
  Draft --> Planned: the owner has read it
  Planned --> Present: its change is archived and its Confirmation passes
  Planned --> [*]: cut by a change, never built
  Present --> [*]: removed or superseded by a change
```

## From a story to the source

The source begins as a conversation. The owner tells the story of what the system is for, an agent turns the story into artefacts, and the owner reads them back and corrects them. An artefact joins the source at that reading, not when it is written.

| Stage | Who | What exists | Its standing |
| --- | --- | --- | --- |
| 1 Tell | The owner, in conversation: needs, scenarios, constraints, in any order | The narrative | A seed. Kept with the change under `inputs/`, never groomed, never the truth |
| 2 Derive | An agent: `system-architect`, `conceptual-modeller` | Draft artefacts: drivers, use cases, model, contracts, structure, decisions | Draft. Nothing may be built on it |
| 3 Read back | The owner; the domain expert for the model | The same artefacts, corrected | The source |
| 4 Shape and change | The planner | Shapes, and changes carrying deltas to the source | Deltas, until the archive merges them |
| 5 Build | The delivery team | Code, and everything generated | Outputs |

Three rules follow:

- **People validate, agents verify.** The toolkit already holds this rule for models. It holds for every artefact: an agent can check that a use case is well formed, and only its owner can say that it is right.
- **Nothing derived becomes true silently.** Each artefact records who read it and when. Until then its status is draft, and a change that builds on a draft fails a check (LS 11).
- **The owner may step in at any stage.** Writing a use case by hand or modelling a concept directly is the same stage 3, without stage 2.

### Seven kinds of artefact

Seven kinds are the minimum that a specification needs. They are not all the same sort of thing, and the owner reads them in two ways.

| Kind | The question it answers | Form | How the owner reads it |
| --- | --- | --- | --- |
| Drivers | Why, and how well: goals, constraints, quality targets with a number | Prose rows | As written |
| Use cases | What the system does, for whom, with what guarantee, including failures. Their scenarios are the requirements | Prose in a fixed template | As written |
| Domain model | What the terms mean; aggregates and invariants | Data: LinkML | Through generated diagrams, the glossary and example instances |
| Contracts | What crosses each boundary, and what happens on failure | Data: OpenAPI, AsyncAPI, JSON Schema | Through the generated reference |
| Structure | Which components exist, what depends on what, what runs where | Data: a table | Through the table and the generated diagrams |
| Decisions | Why this way, and what was rejected | Prose: ADRs | As written |
| Risks | What may go wrong, and what debt is carried | Prose rows | As written |

A Critical-tier system adds lifecycles, trust boundaries and failure rules.

**Prose artefacts are read as written.** The file the owner reads is the source file, with no copy in between.

**Data artefacts are read through a deterministic rendering.** Reading the rendering counts as reading the source, because a script and no judgement sits between them. A rendering made by an agent does not count.

### The use case is the requirement

An OpenSpec spec file holds requirement statements with WHEN and THEN scenarios, one file per capability. A use case holds a goal, a main scenario and its extensions. They state the same behaviour twice.

| In the use case catalogue | In an OpenSpec spec file | In a Gherkin feature |
| --- | --- | --- |
| A White use case, or a group of them | A capability | A feature file |
| A Blue use case and its guarantee | A requirement, as a SHALL statement | The feature’s narrative |
| The main scenario and each extension | A scenario, as WHEN and THEN | A scenario |

Only the left column is written by hand, because it is the one the owner reads. The other two are projections. `bdd-gherkin` already derives features from use cases and treats a scenario with no use case as a gap in the catalogue. LS 10 adds the same derivation for the spec files, so that OpenSpec’s validation and archive keep working on files nobody has to write or read.

If the spike of LS 10 shows that a clean projection is not possible, the fallback keeps one file: the spec file is the use case, written in the use case template under OpenSpec’s headings, and placed where the owner reads it.

## The single source of truth

Everything that is true of the system lives in one folder, and each fact lives in exactly one file of it. Requirements, use cases, the model, contracts, structure and decisions are parts of that one source. Documentation, generated code and diagrams are outputs. Drift needs two copies of a fact, and this rule leaves only one.

### One folder

The source is the architecture folder, because that is the folder its owner reads. The model, which sits at the repository root today, moves into it. `openspec/` keeps what is in flight and what is generated for its own tooling.

```text
architecture/                   the single source of truth: what the owner reads
  drivers                       goals, constraints, quality targets
  use-cases/                    White and Blue use cases; their scenarios are the requirements
  model/                        LinkML schemas, example instances, competency questions
  contracts/                    OpenAPI, AsyncAPI, JSON Schema, with failure rules
  structure                     components, dependencies, deployment
  decisions/                    ADRs
  risks                         risks and technical debt
openspec/
  changes/<id>/                 in flight: inputs (the story), the shape, the PLAN, the deltas
  changes/archive/              history
  specs/                        generated from the use cases, for OpenSpec's tooling
  config.yaml                   the orientation index, generated
docs/                           the site: the source rendered, plus teaching pages
```

Everything outside `architecture/` is derived: `openspec/specs/`, the Gherkin features, the generated models in the package, `.importlinter`, the API reference, the diagrams and the site. Whether the folder sits at the repository root or is a module of the documentation site is a decision for the owner, listed at the end with the two other layouts considered.

### Six rules

1. **What is read is what is true.** A file is part of the source only if its owner reads it, as written or through a deterministic rendering. Anything else is generated.
2. **One home per kind of fact.** The table below assigns each kind to one place. A fact found in two places is a defect, whichever copy is right.
3. **Cite, never restate.** A record or a page that needs a fact owned elsewhere refers to its identifier. The renderer pulls the text in.
4. **Nothing outside the folder is normative.** No page, spec file or feature holds a requirement, decision or definition typed by hand.
5. **Generated files are never edited.** Each carries a marker, and a freshness gate regenerates and compares, as `make check-models` does for the model today.
6. **Present tense.** A statement is true now, or it is flagged planned with the change that will make it true, or draft until its owner has read it (LS 3, LS 11).

### The home of each kind of fact

| Kind of fact | Its one home, under `architecture/` | Read or published as | Removed from |
| --- | --- | --- | --- |
| What the system does, for whom, and what must hold: use cases and their scenarios, which are the requirements | `use-cases/` | Read as written. Projected into `openspec/specs/` and into Gherkin features | Spec files written by hand; the functional requirements table and the use case skeleton typed into the requirements page |
| Quality targets and constraints: drivers | `drivers` | Read as written | The non-functional requirements table on the requirements page |
| What terms mean; the shape, constraints and invariants of data | `model/` | Glossary, concepts and model reference pages; generated code | Any glossary typed by hand |
| Interface shapes and failure rules: contracts | `contracts/` | The API reference, generated as today | Endpoint descriptions written by hand |
| Components, their dependencies and where they run | `structure` | C4 diagrams; the structure page of the developer guide; `.importlinter` | A dependency specification kept separately by hand |
| Why: decisions | `decisions/` | Read as written | A second copy of ADRs as pages of their own |
| Known risks and technical debt | `risks` | Read as written | `RISK-` entries that end with their EPIC |
| What is in flight | `openspec/changes/` and `roadmap.yaml` | The roadmap page, generated as today | None |

One kind has its home in code: configuration options and command-line flags, which live in the settings model and the command definitions. Their reference pages are generated from there. The rule is the same; only the home differs.

### What a documentation page is

Every page of the site has one of four types, declared in its header (LS 4).

| Type | What it holds | Examples | Check |
| --- | --- | --- | --- |
| Source | A prose artefact of the source, shown as written | Drivers, use cases, decisions, risks | The checks on the source |
| Generated | Nothing typed by hand | API reference, model reference, configuration reference, roadmap | Freshness gate |
| View | A fixed frame whose tables and diagrams are pulled from the source; a few sentences of connective prose | The architecture overview, the structure page of the developer guide, the glossary | Freshness gate; a lint that finds normative words in the prose |
| Hand-written | Teaching: tutorials and how-to guides. Each cites the use case it serves and states no fact the source lacks | Getting started | The cold reader; out of scope here |

### Coverage: arc42 as the checklist

[arc42](https://arc42.org/overview) sorts architecture knowledge into twelve sections. It is used here as a checklist of what the source must be able to answer, not as a document to fill in (LS 5).

| arc42 section | Where it lives in the source | Status |
| --- | --- | --- |
| 1 Introduction and goals | Drivers; the summary of the architecture page | Exists |
| 2 Constraints | Drivers of the constraint kind | Exists |
| 3 Context and scope | C4 level 1; external contracts | Exists |
| 4 Solution strategy | The summary, linking the decisions | Exists |
| 5 Building block view | Component inventory; C4 levels 2 and 3 | Exists as diagrams; records are MA 4 |
| 6 Runtime view | Key flows; Blue use cases | Exists |
| 7 Deployment view | Deployment records | Critical tier only |
| 8 Cross-cutting concepts | The domain model; the rules every component follows | Model exists; no home for cross-cutting rules of one system |
| 9 Architecture decisions | ADRs | Exists |
| 10 Quality requirements | Drivers written as scenarios with a number | Partial; MA 5 |
| 11 Risks and technical debt | A standing risk register | Missing: risks live in each EPIC’s PLAN |
| 12 Glossary | The model | Exists |

### Where the single source is broken today

- **Behaviour is written twice, and the copy treated as truth is the one nobody reads.** `openspec/specs/` holds requirements and scenarios written by hand, and `spec-stewardship` calls it the durable truth. The owner reads the architecture folder and its use cases, not the spec files.
- **Requirements appear a third time.** The template `requirements/index.adoc` holds hand-typed functional and non-functional tables and a use case skeleton.
- **The architecture page is a snapshot.** `architecture/index.adoc` carries a status of draft and the scope of one build iteration.
- **The model sits outside the source**, in `model/` at the repository root.
- **Two skills disagree on memory.** `technical-writing` tells the writer to read `MEMORY.md` first; `spec-stewardship` states that there is no `MEMORY.md` as truth and that orientation comes from `openspec/config.yaml`.

## How the source changes

The source changes in one way only: a change proposes deltas, the build proves them, and the archive merges them. OpenSpec already works this way for its spec files: [its specs folder is the source of truth, and a change’s delta specs merge into it on archive](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/overview.md). The framework keeps that mechanism and points it at the source the owner reads: use cases, the model and the other records (LS 2, LS 10).

### Three lifetimes

| Artefact | What it is | Lifetime | After that |
| --- | --- | --- | --- |
| The story (`changes/<id>/inputs/`) | A seed: the owner’s narrative | Kept for good, never groomed | History; never the truth |
| The shape (`proposal.md`) | A bet, in business terms | One cycle | History, in the archive |
| The change (`changes/<id>/`) | The PLAN and the deltas to the source | Until archived | History, in the archive |
| The source (`architecture/`) | What is true | Permanent | Changed only by a merge |

Shape Up supplies the first row: a bounded bet with an appetite, not a backlog item. OpenSpec supplies the second and third. Neither gives structure or the model a delta, which is the gap this section closes.

### A change carries deltas to all three parts

| Part of the source | Delta form | Merge at archive |
| --- | --- | --- |
| Use cases and their scenarios | Added, modified, removed or renamed use cases and scenarios, by identifier. The OpenSpec spec delta is generated from this | A deterministic merge into `use-cases/`; `openspec/specs/` is then regenerated |
| The model | The schema edit itself, on the change’s branch, classed as breaking or not (MA 3) | Git, after `make check-models` and the constraint gate pass |
| Drivers, contracts, structure, decisions, risks | Added, modified, removed or superseded records, by identifier | A deterministic merge, by the same operations |

Two things are not established here and are for spikes: whether OpenSpec’s validation and archive can run on spec files and spec deltas that are generated rather than written, and whether its archive can merge an artefact type other than specs through the forked `meaningfy` schema. The fallback in both cases is a small merge script beside the existing `make fix-spec-links`, with OpenSpec kept for the change folder, the shape and the PLAN.

### Rules of change

- **No direct edit.** A commit that changes the source outside a change fails the integrity guard (WP 2). The one exception is a correction of wording that alters no meaning, marked as such.
- **Decisions are superseded, never rewritten.** An accepted ADR changes only in its status line. A new ADR names the one it replaces.
- **A delta is complete.** A modified record or requirement carries its full new text, as `spec-stewardship` already requires for requirements.
- **Planned becomes present at archive.** A statement added as planned loses the flag when the change that realises it is archived and its Confirmation passes.
- **Reality wins by changing the source.** When code and source disagree, the fix is a change to the source or to the code, through a change. This is the rule of divergence `spec-stewardship` already states.

### The fit test (LS 6)

Every new requirement is tested against the source before a shape is written. The planner answers four questions in order and records the answer, with the identifiers it consulted, in the seed intake.

| Question | If yes | Shape needed |
| --- | --- | --- |
| 1. Does it contradict a driver, an accepted decision or a trust boundary, or need a new component or external system? | The architecture must change first | An architecture shape, then the rest |
| 2. Does it need a new or changed concept, or break an invariant or a contract? | The model or a contract must change first | A modelling shape, or an architecture shape for a contract |
| 3. Does it add only an optional slot or field? | It may ride along | A development shape, with the change declared |
| 4. None of the above | It fits | A development shape, with a behaviour delta only |

The test is cheap because the source is small and typed: the planner reads the orientation index and the few records the requirement touches. One script backs it: a change whose kind is development and whose deltas touch `architecture/` or make a breaking model change fails.

## Three phases, one mechanism

Designing, building and maintaining use the same loop. An evolving architecture is safe on one condition: it evolves through changes, each reviewed, proven and merged. It is dangerous only when it evolves by editing.

| Phase | What dominates | State of the source | Ends when |
| --- | --- | --- | --- |
| **Baseline** | Architecture and modelling shapes | Mostly planned statements: drivers, decisions, contracts, the first model | The walkthrough passes and the model is validated |
| **Build** | Development shapes, slice by slice | Planned statements turn present as each slice is archived | No planned statement of the baseline remains, or the rest is cut on purpose |
| **Evolution** | Whatever the fit test selects | Present, with a few planned statements per open change | Never; this is the steady state |

Three consequences:

- **There is no separate as-designed and as-built document.** The planned flag is the only difference, and it disappears as the build proceeds.
- **A slice is a development shape that realises named planned statements.** The build plan is therefore a query: which planned statements does no open change claim?
- **A planned statement that nothing will realise is a defect.** It is either claimed by a shape or removed by one. A source that keeps old intentions is as wrong as one that omits new facts.

## Keeping it consistent: linters and checks

Sixteen checks hold the framework together, all deterministic and all local, in line with the rule that local gates are the merge gate. Four exist today and two exist in part. Each prints only failures, one line apiece.

| # | Check | What it catches | Tool | Status |
| --- | --- | --- | --- | --- |
| 1 | Delta validity | A malformed delta; a requirement with no scenario | `openspec validate --strict` | Exists |
| 2 | Record validity | A record with a missing field or a wrong type | `linkml-validate` on the records schema (MA 4) | New |
| 3 | Reference integrity | An identifier that resolves to nothing; an identifier defined twice | A trace script (MA 7) | New |
| 4 | Single home | A normative statement, a definition or a requirement id typed into a page or into a second file | A script over `docs/` and the source: normative words outside generated blocks; duplicate ids | New |
| 5 | Status and tense | A statement with no status; a planned statement naming no open change; future wording such as “will” or “to be decided” in the source | A status field per record; Vale rules | New |
| 6 | Vague wording | “Gracefully”, “as appropriate”, “etc.” in a normative statement | Vale, with the word list of `clarity-gate` | Partly exists, as a reviewer’s check |
| 7 | Vocabulary | A term in a spec or a page that the model does not define | A Vale vocabulary generated from the model’s class, slot and alias names | New |
| 8 | View freshness | A generated page, diagram or config that no longer matches the source | Regenerate, then `git diff --exit-code`, as `make check-models` does | Exists for the model and the roadmap; new for pages |
| 9 | Links | A broken cross-reference | The Antora build; `make fix-spec-links` and its validator | Exists |
| 10 | Structure conformance | An import the component inventory forbids; a module no component claims | import-linter, generated from the inventory | Exists, with a hand-written config |
| 11 | Contract conformance | An endpoint or message that differs from its contract | Schemathesis; the generated API reference | Exists |
| 12 | Decision integrity | An accepted ADR edited beyond its status; a superseded ADR with no successor; an ADR with no Confirmation | A script, part of the integrity guard (WP 2) | New |
| 13 | Fit | A development change that alters the architecture or breaks the model | The fit script (LS 6) | New |
| 14 | Coverage | A capability with no page; a public endpoint missing from the reference; a component missing from the developer guide | The trace script | New |

Two further checks come from the rule that what is read is what is true:

| # | Check | What it catches | Tool | Status |
| --- | --- | --- | --- | --- |
| 15 | Read-back | A change that builds on an artefact still in draft, which its owner has not read | The status field and the trace script (LS 11) | New |
| 16 | Projection freshness | An OpenSpec spec file or a Gherkin feature that differs from the use case it is projected from, or was edited by hand | Regenerate and compare (LS 10) | New |

### Where they run

| Moment | Checks | Run by |
| --- | --- | --- |
| Each edit of a source file | 2, 5, 6, 7 on the file touched | The author’s narrow check |
| Once per task | 1, 3, 4, 8 | The builder’s task gate |
| Once per stage | All sixteen | The lead’s full gates |
| At archive | 1, 3, 8, 12, then the merge | The lead |

They join the profile of the coding handover (WP 10): a Script-tier project runs none beyond links; a Standard-tier project runs all but 13 and 14 as blocking; a Critical-tier project runs all.

### What the checks cannot do

They prove that the source is consistent with itself and with the code. They cannot prove that it says the right thing. That remains the work of the walkthrough, the model validation and the acceptance demo, and of the people who decide there.

## Automations

Eight automations run without an agent, each a `make` target. An agent’s part is to write the source and the behaviour; everything that can be derived is derived by a script.

| Automation | Trigger | What it does | Status |
| --- | --- | --- | --- |
| `make generate-models` | A model change | Renders the model into code, schemas, OWL and SHACL | Exists |
| `make docs-generate` | A change to the source | Renders the generated pages and the tables and diagrams of the view pages into the documentation module | New; the API reference half exists |
| `make architecture-derive` | A change to the component inventory | Writes `.importlinter` and the container diagram | New |
| `make roadmap` | A change to an EPIC’s position | Rewrites the roadmap page | Exists |
| `make index` | Archive; any source change | Writes the orientation index into `openspec/config.yaml` (LS 7) | New; `spec-stewardship` deferred it until needed |
| `make pages-owed` | The docs stage of an EPIC | Lists the pages that cite an identifier the change touched (LS 8) | New; today a manual search for old wording |
| Archive | The close of an EPIC | Validates, merges the deltas of all three parts, flips planned to present, runs the four targets above, fixes links | Exists for specs; extended by LS 2 |

One more automation follows from the use case being the requirement: `make specs-project` renders `openspec/specs/` and each change’s spec delta from the use cases, so that OpenSpec’s own tooling runs on files nobody writes by hand (LS 10). The Gherkin features are projected by the same step, as `bdd-gherkin` already describes.

### The orientation index (LS 7)

An agent’s first read is a generated digest of the source, a few hundred lines at most: the capabilities, the components with their tiers, the open decisions, the planned statements and which change claims each, with identifiers throughout. The agent then loads only the records its task names. This is the largest single saving in tokens that the framework offers, and it removes the temptation to keep a hand-written memory file.

### The pages-owed list (LS 8)

Because pages cite identifiers, the question “which pages does this change make stale” has an exact answer: every page that cites an identifier in the change’s deltas. Generated and view pages are fixed by regenerating. Only hand-written pages reach a writer, with the identifier that changed beside each.

### What is not automated, on purpose

- **No scheduled job.** Every check runs at a gate someone owns. A report nobody reads was the reason an earlier scheduled run was dropped.
- **No agent in a derivation.** Generation that passes through a model is not reproducible.
- **No automatic rewrite of a hand-written page.** The list names it; a writer changes it.

## Skills and agents

One new skill states the framework; nine existing skills change; no agent is added. Most of the method already exists in pieces, and the work is to give it one owner and close the joins.

### One new skill

**`living-specification`**, a methodology skill. It owns the seven statements, the single-source rules, the home of each kind of fact, the three lifetimes, the status flag, the phases and the fit test. Every other skill cites it and restates none of it. It is short: the tables of this handover, and pointers.

Its natural home is `meaningfy-building`, beside `spec-stewardship`, because it governs the spine. The architects and ontologists consume it from there.

### What changes in existing skills

| Skill | Today | Change |
| --- | --- | --- |
| `spec-stewardship` | Cares for `openspec/specs/`: archive, merge, grooming, the orientation policy, the roadmap | Widened to the whole source: merges all three parts, flips planned to present, runs the derivations, generates the index (LS 2, LS 7, LS 9) |
| `epic-planning` | Seed intake, elicitation, shape, PLAN | The fit test in seed intake; deltas for the model and the architecture in a change; the kind of shape (LS 6, MA 8) |
| `architecture` | An index page per build iteration, drawn and written by hand; ADRs | Records in `openspec/architecture/` as the home; the page becomes a view; the arc42 coverage table; the risk register and the cross-cutting rules (LS 3, LS 5, MA 4) |
| `conceptual-modelling`, `linkml-engineering` | The model in `model/`; generated code and schemas | The model under the spine; a model reference page and a Vale vocabulary among the generated targets (LS 4) |
| `technical-writing` | A documentation workflow: inventory by searching old wording, write, verify, cold-read, publish. Its checks are steps, not gates | Pages typed as generated, view or hand-written; the inventory generated from identifiers; the freshness and single-home checks as gates; the `MEMORY.md` reference replaced by the orientation index (LS 4, LS 8) |
| `project-setup` | The docs templates, the Makefile, the OpenSpec schema | The requirements page as a rendered view; the new targets; the Vale rules; the schema’s artefact types; the model’s place under the spine |
| `clarity-gate` | The lightweight check on prose | Its word list becomes Vale rules that run on the source |
| `meaningfy-code-review`, `stage-check` | The `design` lens reviews ADR conformance; the checker reads the diff | Both read the output of checks 3, 10, 12 and 13 as evidence, and review only what no check decides |

Three further changes follow from the reading rule:

- **`architecture`** runs the read-back. After deriving artefacts from the owner’s story, the architect presents them for correction and records who read each one. `conceptual-modelling` already does this for the model through its domain-expert review.
- **`bdd-gherkin`** and **`spec-stewardship`** treat the use case as the single statement of behaviour. Features and spec files are projections; `spec-stewardship` stops calling `openspec/specs/` the durable truth and cares for `architecture/`.
- **`epic-planning`** files the owner’s story under the change’s `inputs/` as it does with seeds today, and writes behaviour deltas against use cases.

### Agents

The existing agents cover the work: `system-architect` and `conceptual-modeller` write the source, `epic-planner` runs the fit test and writes the change, `technical-writer` writes the hand-written pages, the lead archives, and `verifier` reads the check outputs. No drift-checking agent is needed, because drift is found by scripts.

### Why this serves agent-driven development

- **Precision.** An agent works from typed records with identifiers, not from narrative it must interpret.
- **Accuracy.** There is one copy of each fact, so an agent cannot pick the stale one.
- **Efficiency.** The index and the cited records are a few hundred lines; a documentation site is tens of thousands.
- **Safety.** An agent cannot change what is true except through a change, and the guard fails anything else.

## Work packages

Each package is a seed for one Skillery EPIC. Paths are relative to `meaningfy-building/skills/` unless a bundle is named.

| LS | Files to change | Change | Done when |
| --- | --- | --- | --- |
| 1 Framework skill | New `living-specification/SKILL.md`; a citation from each skill in the table above; `meaningfy-core` `skill-orchestration` (who owns what) | The seven statements, the six single-source rules, the home of each kind of fact, the lifetimes, the phases | A cold reader given only the skill can say where a given fact lives and how it changes. No other skill restates a rule of it |
| 2 Deltas for the whole source | `project-setup/assets/openspec-schema/meaningfy/schema.yaml`; `spec-stewardship/SKILL.md` (the lifecycle); `epic-planning/SKILL.md` (step 6, behaviour deltas against use cases); a merge script in the quality templates; the scaffold’s folder layout (`architecture/` with the model inside it) | A spike on what OpenSpec’s archive can merge; then the delta form and the merge for use cases and records; the model’s move | Archiving a sample change that adds a scenario, a slot and a component leaves all three in `architecture/`, and a second archive of the same change is refused |
| 3 Status and tense | The record and use case templates (a status of draft, planned or present); Vale rules in Skillery’s `quality/`; `meaningfy-architecture` `architecture/references/architecture-index-page.md` (the draft and iteration header removed) | The three states; the lint; the flip from planned to present at archive | A planned statement with no open change fails. A sentence with “will” in the source fails. After archive the flag is gone |
| 4 Typed pages and the freshness gate | `project-setup/assets/templates/docs/` (a type in each page header; `requirements/index.adoc` removed or reduced to a view; `architecture/index.adoc` as a view); `Makefile.tmpl` (`docs-generate`, `check-docs`); `meaningfy-core` `technical-writing/SKILL.md` and `references/docs-checks.md` | Four page types; generation of pages and view blocks; the single-home lint | Editing a use case and not regenerating fails `make check-docs`. A requirement typed into a hand-written page fails the single-home lint |
| 5 arc42 coverage | `meaningfy-architecture` `architecture/SKILL.md` and a new reference with the coverage table; templates for a risk and a cross-cutting rule | The twelve-row checklist; the two missing homes | Each arc42 section of a sample project resolves to artefacts or to a stated “not applicable” |
| 6 Fit test | `epic-planning/references/seed-intake.md` (the four questions and the record of the answer); a fit script in the quality templates | The test at intake; the script at the task gate | A development change that adds a component fails the script and names the architecture shape it needs |
| 7 Orientation index | `spec-stewardship/SKILL.md` (the deferred generator becomes a target); `Makefile.tmpl` (`index`); the `AGENTS.md` template (read the index first) | The generated digest in `openspec/config.yaml` | The index of a sample project is under a set line budget, regenerates identically, and fails the freshness gate when stale |
| 8 Pages owed | `meaningfy-core` `technical-writing/references/docs-checks.md` (the old-wording search replaced); `Makefile.tmpl` (`pages-owed`) | The list generated from the identifiers in a change’s deltas | For a change that modifies one use case, the list names exactly the hand-written pages that cite it |
| 9 Stewardship widened | `spec-stewardship/SKILL.md` (title, overview, grooming); `meaningfy-core` `test-strategy` matrices | The steward cares for `architecture/`; `openspec/specs/` is described as generated | The skill’s hand-over checks cover a use case delta, a model delta and a record delta |
| 10 The use case is the requirement | `meaningfy-architecture` `architecture/references/use-cases-cockburn.md` (the mapping to requirements and scenarios; an identifier per scenario); `bdd-gherkin/SKILL.md`; `schema.yaml` (the specs artefact as generated); `Makefile.tmpl` (`specs-project`); `spec-stewardship/SKILL.md` | A spike on OpenSpec with generated spec files; then the projection of use cases into spec files, spec deltas and features | From one sample use case with two extensions, the projection yields one requirement and three scenarios that pass `openspec validate --strict`. A spec file edited by hand fails the freshness gate |
| 11 From story to source | `meaningfy-architecture` `architecture/SKILL.md` (the read-back step after deriving; who read what, when) and `conceptual-modelling/SKILL.md`; `epic-planning/references/seed-intake.md` (the story filed under `inputs/`); `meaningfy-core` `live-conversation` if the session has it (how to present a draft for correction) | The five stages; the draft status; the read-back record; the check | A change that cites a use case still in draft fails. After the owner’s read-back is recorded, it passes |

### Order

1. **LS 1** first: it fixes the vocabulary every other package uses.
2. **LS 11** next. It changes behaviour, not tooling: derive, read back, record. It can start in the next shaping session.
3. **The spike of LS 10**, then **LS 10 and LS 4** together. They remove the duplicated requirements, which is the largest source of drift today.
4. **The spike of LS 2**, then **LS 2 and LS 3**.
5. **LS 7 and LS 8**, which both need identifiers in pages and artefacts.
6. **LS 6, LS 5 and LS 9** when convenient.

### Dependencies on the other two handovers

| This handover | Needs | From |
| --- | --- | --- |
| LS 2 records delta, LS 5 | The architecture records and their schema | MA 4 |
| LS 3 flip at archive | A Confirmation on every record | MA 5 |
| LS 6 fit test | The kinds of shape | MA 8 |
| The rule against direct edits | The integrity guard | WP 2 |
| Which checks block | The assurance profile | WP 10 |

LS 1, LS 4, LS 7 and LS 8 depend on none of them and can start now.

## Decisions, risks and limits

### Decisions for the owner

- [ ] **What is read is what is true.** The source is the architecture folder the owner reads; `openspec/specs/` becomes generated. This reverses what `spec-stewardship` says today, that `openspec/specs/` is the durable truth.
- [ ] **The use case is the requirement.** Behaviour is written once, as use cases with scenarios. Spec files and features are projections.
- [ ] **Where the folder sits.** Three layouts were considered. (A) One folder: everything true under a single path, recommended, with that path being `architecture/` and not `openspec/`. (B) Several folders and one manifest that declares the home of each kind of fact: no migration, but the single place is only logical; useful as a stepping stone for existing repositories. (C) One graph: every fact a typed record and all prose generated: the strongest guarantee and the largest build, and it takes away the prose the owner reads, so the graph is better taken as a generated output. Still open within A: `architecture/` at the repository root, or as a module of the documentation site.
- [ ] **The model moves into the source folder.** It leaves the repository root.
- [ ] **Read-back before truth.** No artefact an agent derived is built on until its owner has read it.
- [ ] **No direct edit of the source.** Every change to what is true goes through a change, with one exception for wording that alters no meaning.
- [ ] **arc42 as a checklist only.** It decides what must be answerable, not how a page is laid out.
- [ ] **The name.** “Living specification” for the single source, and `living-specification` for the skill.

### Risks

| Risk | Mitigation |
| --- | --- |
| OpenSpec’s archive cannot merge artefacts other than specs | The spike of LS 2; a small merge script as the fallback, kept outside the agent’s path |
| Moving `model/` breaks existing repositories | A path variable in the Makefile; the move is one step of the modernisation path, with the setup drift check (WP 12) reporting repositories not yet moved |
| The no-direct-edit rule slows small corrections | The wording exception; a TINY change is a few lines |
| Generated pages read poorly | View pages keep a hand-written frame and connective prose; only tables, lists and diagrams are pulled in |
| Vale rules give false alarms on ordinary prose | They run on the source and on normative statements only, never on teaching pages |
| The framework becomes a second process beside Shape Up and OpenSpec | It adds no step to the loop: it widens what a change may carry and what the archive merges |
| A future OpenSpec release changes its schema or archive behaviour | The OpenSpec version is pinned, as `epic-planning` already requires for validation |

### Limits of this analysis

- **Read in full for this handover:** `spec-stewardship`, `technical-writing` and its docs-checks reference, the `meaningfy` OpenSpec schema, the documentation templates for navigation, architecture, requirements and reference, and the skills read for the two companion handovers.
- **Looked up:** OpenSpec’s public overview of specs, changes, delta specs and archive; the arc42 section list. Shape Up and Diátaxis are described from general knowledge and from how the toolkit already uses them.
- **Not verified:** whether OpenSpec’s archive merges custom artefact types; how Antora best takes pages rendered from outside its module. Both are for the spikes.
- **Not read:** `scaffold.sh`, the documentation workflow file, `decision-package`, the remaining documentation templates.
- **Not run:** nothing here was executed against a repository.
- **One sign of movement:** this session lists a skill named `assurance-profile` that the synced copy does not contain, so part of the coding handover may already be under way in a newer version.

* **Taken from the owner’s own account, not from the toolkit:** that he reads the architecture folder and not `openspec/specs/`, and that the source begins as a story told in conversation. The second, third and fourth statements of the framework rest on that account.

### Sources

- [OpenSpec overview](https://raw.githubusercontent.com/Fission-AI/OpenSpec/main/docs/overview.md) and [concepts](https://raw.githubusercontent.com/Fission-AI/OpenSpec/e062b9572be933564ba3899d059377dfa1393e32/docs/concepts.md), from the [OpenSpec repository](https://github.com/Fission-AI/openspec)
- [arc42: the twelve sections](https://arc42.org/overview) and [arc42 as docs-as-code](https://arc42.org/documentation/)
- The two companion handovers, linked in the summary
