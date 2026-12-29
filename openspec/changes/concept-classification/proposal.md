# EPIC: A reliable classification of concepts under foundational frameworks

**DRAFT, 2026-12-29: the ground for the brainstorm, not a shaped EPIC.** The owner's ideas on the
algorithm and the answers to round 1 (`inputs/qa.md`) are awaited. Every decision below is a
proposal, the appetite is provisional, and no PLAN may be derived from this file.

**Parents:** seed `inputs/seeds/owner-seed.md`; UC-W20 (conceptual modeller and ontology engineer)
**Starts after:** none
**Extends:** `skills/conceptual-modelling` (one step); the package-in-a-skill form of `skills/platform-realisation/scripts/platform_state`; the method is new, because no skill owns it

## Why

A modeller needs to know what kind of thing each class of a model is: something that lasts or
something that happens, a role or the thing that plays it. Foundational frameworks (DOLCE, BFO,
UFO/OntoUML, OntoClean, REA, gist) give the questions, and a wrong answer is a modelling mistake
that every generated artefact inherits.

Meaningfy built a tool that asks a small language model those questions for each class of a LinkML
model. It lives in a private repository and is generic. On the first real model it left most
classes undecided: of 70 classes, the uncertain results were gist 18, REA 42, DOLCE/D3 48, BFO 60
and UFO/OntoUML 62. And where it did decide, nothing says how often it is right: no answer agreed by
people exists, no question was asked twice, and the record of the run is a README written by hand.

The owner asks for three things: the tool imported into skillery, a method and script that are
robust and reliable, and a way for each project to keep the data of its past and future experiments.

The owner's brainstorm of 2026-12-29 (`inputs/seeds/algorithm-handout.md`) sharpens the second: the
input may be thousands of concepts, each a label and a definition; the solution is to be the cheapest
and easiest that gives a reliable outcome; every alternative path of a tree is to be covered; and a
score is to be computed in the same way over a tree of 6, 10 or 20 questions.

## Appetite

**LARGE**, provisional: a new skill, a shipped package with third-party dependencies, the frameworks
with their licences, a run record and the measures. It may shrink once the algorithm is chosen.

## Kind

development

## Solution outline

1. **Measure first.** A gold set and the measures of `inputs/reliability.md` exist before any
   algorithm is changed, and the tool as imported is the baseline (DEC-2, DEC-3).
2. **Import the generic parts.** The engine, the answerer port and the frameworks whose licence
   allows it become a package inside one new skill (DEC-1, DEC-5, DEC-6).
3. **Make the method reliable.** The tree stays in code and the model only answers questions. It
   answers every question of a tree for a class, several times; code turns the answers into a score
   for every path and ranks all leaves; a close call goes to a stronger model, then to a person
   (DEC-4, DEC-10). Each further step is kept only if it beats the baseline on the gold set.
4. **Every run leaves a record in the project.** Files beside the model say what was asked, what was
   answered and what makes the run comparable; an upload to Langfuse is optional (DEC-7, DEC-8).
5. **The method is written for the modeller.** When to classify, how to read a result, what the
   tool cannot detect, and how a decision of a person is recorded.

## Success measure

To be fixed after the first measured baseline (`inputs/qa.md`, question 3). Its form:

- **Measured:** on the gold set, the share of proposals that are right, per question and per leaf;
  whether a low score really marks the wrong ones; the share of classes left to a person; the
  agreement between repeated runs; and the cost per class, in calls and in money.
- **Inputs:** the public gold set shipped with the tool, and the run records.
- **Baseline:** the imported tool unchanged, run on the same gold set; for the share left to a
  person, also the counts of the first real model given under *Why*.
- **Must not be used to reach it:** forcing an answer where the tool abstained, with no gold set to
  score it; tuning the prompts on the classes they are scored on; dropping a framework that scores
  badly.

## Demo

The owner runs the classifier on a model of his choice, reads in the report which classes are
proposed and which are left to him, and sees in one comparison table how the run scores against the
baseline run on the same gold set.

## Key decisions

All proposed; none is taken.

- **DEC-1 (proposed)** The method needs a home. A new skill, working name `concept-classification`, in `meaningfy-architecture`, loaded by `conceptual-modeller`. Because: it has its own trigger, script and data, and `conceptual-modelling` would double in size. So: `conceptual-modelling` gains one step that points to it. (`inputs/structure.md`)
- **DEC-2 (proposed)** Nobody can say today how often a result is right. Reliability is measured against a gold set, between repeated runs, and by the share left to a person and the cost. Because: coverage without correctness is not reliability. So: the measures are built before the algorithm changes. (`inputs/reliability.md`)
- **DEC-3 (proposed)** A gold set needs people. Two sets: a public one from published aligned ontologies, shipped with the tool, and one per project, kept in the project. Because: the public one is free and comparable, the project one is the only fair test of its own definitions. So: the tool scores against either.
- **DEC-4 (proposed, from the owner's brainstorm)** Most walks stop at the first doubt, and one doubtful answer hides every alternative. All questions of a tree are answered for a class, in repeated runs with the questions shuffled; code averages the answers, scores every path and ranks all leaves; a small gap between the first two sends the class to a stronger model, then to a person. Because: it removes the two causes the evidence shows, covers every alternative path, and costs the same number of calls whatever the depth of the tree. So: the tool as imported, and the walk to the end with votes, are the runs it is compared with; a description of the class before classifying is the second step; a question with more than two options is scored as a choice among them. (`inputs/algorithm-options.md`, options F, A and C)
- **DEC-10 (proposed, from the owner's brainstorm)** A confidence written by the model is generated text, not a measurement; the owner objected to it. The model never writes a number: it gives a reason and one word of a fixed scale, and every score is computed in code. Because: a computed score can be checked against the gold set and tuned. So: the scale and its values are settings recorded with each run, and the score is read as firmness of the answers, never as the chance of being right.
- **DEC-5 (proposed)** The classifier is a package with dependencies, and skillery ships plain scripts. A package inside the skill, run with `uv`. Because: it ships with the plugin under one version and adds nothing to the user's project. So: the lint and the own-code gate must accept it. (`inputs/structure.md`)
- **DEC-6 (proposed)** skillery is public under GPL-3.0. A framework is imported only when its licence allows it, with its source and credit beside it. Because: one of the six has no licence. So: five ship, and BFO waits for a licence from its authors. (`inputs/survey.md`, *Licences*)
- **DEC-7 (proposed)** The data of a project's experiments stay with the project. One folder beside the model holds the gold set and, per run, the record, the answers, the results and the reports. Because: the files alone must be enough. So: the tool writes them, and skillery holds no project's results. (`inputs/experiment-data.md`)
- **DEC-8 (proposed, assumption)** The owner wrote "langsmith". Langfuse is meant, as an optional upload set up per project. Because: Meaningfy traces with Langfuse and skillery already uploads there. So: nothing depends on a server.
- **DEC-9 (proposed)** The owner left the bundle question to the planner. `meaningfy-architecture` is split into architecture and modelling in a separate EPIC, released in the coming major version. Because: it breaks installs and agent names, and this EPIC adds a capability. So: this EPIC changes no bundle boundary. (`inputs/structure.md`)

## No-gos

Proposed.

- No class, definition, report, cached answer or figure of a private model in this repository.
- No model run that costs money or quota without the owner's consent.
- No framework file imported before its licence is confirmed.
- No change to a bundle's boundary, and no renamed agent or skill.
- No change in the source repository; its adoption of the imported tool is its own change.
- No server as the record of an experiment.
- No edit of a model by the tool: it proposes, the modeller decides.

---

## What Changes

Proposed pointers; the PLAN is not derived.

- A new skill for the classification method, with the engine, the frameworks and the run record.
- `skills/conceptual-modelling`: one step that points to it.
- `agents/conceptual-modeller.md`: loads the new skill.
- `bundles.yaml`, `facets.yaml`, `dependencies.yaml`, the docs pages and the changelog, as the
  repository asks for a new skill.

## Capabilities

### New Capabilities

To be named when the shape closes.

### Modified Capabilities

To be named when the shape closes.

## Impact

- `meaningfy-architecture` gains a skill; no install breaks.
- A project that classifies needs `uv` and either the `claude` command or an API key.
- The source repository, `meaningfy-ws/vaultsmith-meaningfy-tenant`, can replace its copy of the tool.
