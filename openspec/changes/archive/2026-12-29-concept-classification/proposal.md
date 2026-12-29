# EPIC: A reliable classification of concepts under foundational frameworks

**Parents:** seed `inputs/seeds/owner-seed.md`; seed `inputs/seeds/algorithm-handout.md`; UC-W20 (conceptual modeller and ontology engineer)
**Starts after:** none
**Extends:** `skills/conceptual-modelling` (one step); the package-in-a-skill form of `skills/platform-realisation/scripts/platform_state`; the method is new, because no skill owns it

## Why

A modeller needs to know what kind of thing each class of a model is: something that lasts or
something that happens, a role or the thing that plays it. Foundational frameworks (DOLCE, BFO,
UFO/OntoUML, OntoClean, REA, gist) give the questions, and a wrong answer is a modelling mistake
that every generated artefact inherits.

Meaningfy built a tool that asks a small language model those questions for each class of a LinkML
model. It lives in a private repository and is generic. On the first real model it left most
classes undecided under most frameworks. And where it did decide, nothing says how often it is right:
no answer agreed by people exists, no question was asked twice, and the record of the run is a README written by hand.

The owner asks for three things: the tool imported into skillery, a method and script that are
robust and reliable, and a way for each project to keep the data of its past and future experiments.

The owner's brainstorm of 2026-12-29 (`inputs/seeds/algorithm-handout.md`) sharpens the second: the
input may be thousands of concepts, each a label and a definition; the solution is to be the cheapest
and easiest that gives a reliable outcome; every alternative path of a tree is to be covered; and a
score is to be computed in the same way over a tree of 6, 10 or 20 questions.

## Appetite

**LARGE**: a new skill, a shipped package with third-party dependencies, five frameworks with their
licences, a scoring method over trees of different shapes, a run record and the measures. If it
outgrows this, the class description (DEC-15) is cut first, then the upload to Langfuse.

## Kind

development

## Solution outline

1. **The means to measure come first.** skillery ships the format of a project's gold set (the
   categories its people agreed), a method to build one at little cost, and the scoring. The set and
   every score stay in the project (DEC-2, DEC-3).
2. **Import the generic parts.** The engine, the answerer port and the five frameworks whose licence
   allows it become a package inside one new skill (DEC-1, DEC-5, DEC-6).
3. **Always a best category, with its doubt shown.** The tree stays in code and the model only
   answers questions. One call answers every question of a tree for a class, in words of a fixed
   scale; the call is repeated; code turns the answers into a score for every path and orders all
   leaves. Every class gets its best category in every framework, with a band, the runner-up and the
   assumption the answer rests on; "cannot tell" is no longer an ending. A weak result is asked once
   more of a stronger model before it is reported (DEC-4, DEC-10, DEC-11, DEC-13, DEC-14).
4. **Every run leaves a record in the project.** Files beside the model say what was asked, what was
   answered and what makes the run comparable; an upload to Langfuse is optional (DEC-7, DEC-8).
5. **The method is written for the modeller.** When to classify, how to read a result, what the
   tool cannot detect, how to build a gold set, and how a decision of a person is recorded.

## Success measure

**What follows from a gold set per project only (DEC-3).** skillery holds no gold set, so skillery
itself can publish no accuracy figure, now or later. The first baseline runs in a project, and its
figures stay there. In this repository the EPIC is proven on an invented fixture model with a
scripted answerer: that proves the engine, the scoring, the record and the comparison, and nothing
about accuracy.

- **Reached in this repository when:** on the fixture, every class has a best category with a band in
  each of the five frameworks and none ends on "cannot tell"; the same recorded answers give the same
  results; a gold file gives a score table and two runs give one comparison table.
- **Measured in a project,** in the owner's order (`inputs/qa.md`, answer 3):
  1. the share of classes left with no category, which the method brings to none;
  2. the share of results marked weak, which is what a person still has to look at;
  3. on the project's gold set, the share of best categories that are right, per question and per
     leaf, and how often the right one is the best or the runner-up;
  4. whether the doubt is honest: the wrong ones must sit among those marked weak;
  5. the agreement between repeated runs, and the cost per class in calls.
- **Inputs:** the fixture, in this repository; the project's gold set and its run records, in a project.
- **Baseline:** the imported tool unchanged, run on the same classes; for the share left with no
  category, the result on the first real model, given in words under *Why*. Targets for 2 to 5 are
  fixed in the project after its first baseline; none is set here.
- **Must not be used to reach it:** showing a weak answer as a sure one; moving the line between
  firm and weak with no gold set to justify it; tuning the prompts on the classes they are scored
  on; dropping a framework that scores badly.

## Demo

The owner runs the classifier on a model of their choice and reads, for every class and framework, a
best category with its band, its runner-up and its assumption, the weak ones marked. In a project
that has a gold set, one comparison table shows how the run scores against the baseline run on the
same classes.

## Key decisions

Those marked *owner* rest on the owner's answers of 2026-12-29 (`inputs/qa.md`). The others were
taken by the planner's recommendation at the close of the shape and are logged in
`evidence/decisions-log.md`; the owner can overturn any of them.

- **DEC-1 (recommended)** The method needs a home. A new skill, working name `concept-classification`, in `meaningfy-architecture`, loaded by `conceptual-modeller`. Because: it has its own trigger, script and data, and `conceptual-modelling` would double in size. So: `conceptual-modelling` gains one step that points to it. (`inputs/structure.md`)
- **DEC-2 (recommended)** Nobody can say today how often a result is right. Reliability is measured in a project: against its gold set, between repeated runs, and by the share marked weak and the cost. Because: coverage without correctness is not reliability. So: the scoring is built before the algorithm changes. (`inputs/reliability.md`)
- **DEC-3 (owner)** A gold set needs people, and the owner wants only a set per project. skillery ships the format of a gold set, the method to build one and the scoring, and no set. Because: the owner's answer; no set classified by hand exists yet. So: skillery publishes no accuracy figure, and the first baseline runs in a project. Recommended with it: a first set of 30 classes for one framework, labelled blind to the tool's answer; 100 to 200 where the input is thousands. (`inputs/reliability.md`, *A gold set per project*)
- **DEC-11 (owner)** Every method trades classes left to a person against wrong categories shown as sure; the owner chose fewer classes left to a person. The tool always gives a best category for each class and framework, with a band, the runner-up and the assumption it rests on. Because: the owner's answer. So: no walk ends on "cannot tell"; a weak answer is marked weak in every report and never looks like a sure one.
- **DEC-12 (owner)** A measuring run costs the owner's quota. Runs use the owner's Claude subscription, one experiment at a time, each announced with its estimated calls before it starts. Because: the owner's answer. So: no run is part of shaping or planning, and a paid API or another provider is a new question for the owner.
- **DEC-4 (recommended, the owner's handout)** Most walks stop at the first doubt, and one doubtful answer hides every alternative. One call answers all questions of a tree for a class; it is repeated five times with the questions shuffled; code averages the answers, scores every path and orders all leaves; a weak result is asked once more of a stronger model and then reported. Because: it removes the stop, repeats every answer, ranks every leaf and costs one call per run whatever the depth of the tree. So: the imported walk is the baseline, and the mode with one call per question is kept, because answers given together may be made to fit each other and only a project's set can tell. (`inputs/algorithm-options.md`)
- **DEC-10 (recommended, differs from the handout)** A confidence written by the model is generated text, and the handout's middle word "unclear" would turn the old stop into an even split at the first question. The model writes no number: it gives a one-line reason with the assumption it made, and one of four words, "yes", "probably yes", "probably no", "no". Because: the stops sat at the first questions, and a published study found that offering "unknown" itself makes a model abstain. So: doubt shows as "probably" and as disagreement between runs; every score is computed in code. (`inputs/algorithm-options.md`, check 4)
- **DEC-13 (recommended)** The handout assumes yes or no questions; of the five trees only D3 is binary, D3 has ways out of the framework, and OntoClean has no tree. On a question with several options the model gives a word for each and code makes them add up to 1; a way out is scored like a leaf and noted when it scores higher than the best category; each OntoClean tag is one separate choice. Because: one rule must serve all five. So: a premise that makes a question answerable off the main path is added as a derived field, and the text of a copied question is not changed. (`inputs/algorithm-options.md`, checks 1 and 2)
- **DEC-14 (recommended, differs from the handout)** A product along a path falls with its length, and the answers on one path depend on each other, so the product is not a probability and a fixed gap between two products means nothing across trees. The product only orders the leaves; the band (firm, leaning, weak) comes from the value at the question where the best and the second path part, the weakest step on the best path, and the share of runs that agree on the leaf. Because: these three do not depend on depth. So: the scale values, the number of runs and the band limits are settings recorded with each run, starting guesses that a project sets from its own gold set; until then every report says the bands are not calibrated. (`inputs/algorithm-options.md`, checks 3 and 5)
- **DEC-15 (recommended)** The model's usual reason for doubt is a definition that does not say, and no scoring fixes that. An optional first step describes the class once, each statement marked as stated in the model or assumed. Because: it is the only measure that answers that cause, and it serves all frameworks for one call. So: it is switched by a setting and a project keeps it only if it scores better on its set; it is the first thing cut if the work outgrows the appetite.
- **DEC-16 (recommended)** The handout counts on 10,000 concepts and a paid batch service; the owner agreed to subscription runs, one at a time. The tool runs on the subscription at any size, several calls at once inside one experiment, as the run of 19 December did. Estimates, for sizes chosen as examples: 200 classes over five frameworks are 5,000 calls, one and a half to seven hours; 10,000 concepts under one framework are 50,000 calls, 14 hours to 3 days. Because: a large input is feasible in time; whether the subscription's usage limits carry it is not known. So: the number of calls at once is a setting, a run resumes from its recorded answers and can be limited to chosen frameworks and classes; a paid service stays a question for the owner. (`inputs/algorithm-options.md`, *Cost*)
- **DEC-5 (recommended)** The classifier is a package with dependencies, and skillery ships plain scripts. A package inside the skill, run with `uv`. Because: it ships with the plugin under one version and adds nothing to the user's project. So: the lint and the own-code gate must accept it. (`inputs/structure.md`)
- **DEC-6 (owner)** skillery is public under GPL-3.0. A framework is imported only when its licence allows it, with its source and credit beside it. Because: one of the six, BFO, has no licence in its repository (read again on 2026-12-29). So: the other five ship and BFO stays out. The owner, on the request to its authors (2026-12-29): "Do not ask for now"; no request is made, and no task or stage waits for one. (`inputs/survey.md`, *Licences*)
- **DEC-7 (recommended)** The data of a project's experiments stay with the project. One folder beside the model holds the gold set and, per run, the record, the answers, the results and the reports. Because: the files alone must be enough. So: the tool writes them, and skillery holds no project's results. (`inputs/experiment-data.md`)
- **DEC-8 (owner)** The seed named LangSmith; the owner meant the service Meaningfy uses. Langfuse, as an optional upload set up per project, and no LangSmith. Because: Meaningfy traces with Langfuse and skillery already uploads there. So: the files in the project are the record and nothing depends on a server.
- **DEC-9 (recommended)** The owner left the bundle question to the planner. `meaningfy-architecture` is split into architecture and modelling in a separate EPIC, released in the coming major version. Because: it breaks installs and agent names, and this EPIC adds a capability. So: this EPIC changes no bundle boundary. (`inputs/structure.md`)

## No-gos

- No class, definition, report or cached answer of a private model in this repository, and no
  figure of one: neither its size, nor the counts, calls, time or cost of a run on it (DD-121).
- No gold set and no accuracy figure in this repository.
- No ending on "cannot tell", and no weak answer shown as a sure one.
- No number written by the model in any score.
- No model run outside the owner's consent: the owner's subscription, one experiment at a time, announced.
- No paid API, batch service or other provider.
- No request to the BFO authors, and no BFO file.
- No framework file imported before its licence is confirmed, and no changed text in a copied tree.
- No change to a bundle's boundary, and no renamed agent or skill.
- No change in the source repository; its adoption of the imported tool is its own change.
- No server as the record of an experiment.
- No edit of a model by the tool: it proposes a best category, the modeller decides.
- Not built here: a classification per sense of a concept, learning from earlier decisions, a
  choice of leaf before the tree, a panel of models, a local open model, decision models, a
  plain-language version of D3.

## Risks

- **RISK-1** A forced answer is wrong and reads well. Likely; serious for the model built on it. Mitigate: the band, the assumption beside every result, the honest-doubt measure, and reports that say when the bands are not calibrated.
- **RISK-2** No project builds a gold set, so nothing is ever calibrated. Likely. Mitigate: a set of 30 and a worksheet the tool draws; accept the rest, and say it in every report.
- **RISK-3** Answers given in one call fit each other and the scores look firmer than they are. Unknown. Mitigate: the mode with one call per question, compared on a project's set.
- **RISK-4** The subscription's model changes under its alias, or its limits cut a run, and two runs are no longer comparable. Likely over months. Mitigate: the record holds the model as reported and every setting; an interrupted run resumes from its recorded answers.
- **RISK-5** BFO has no licence and no request is made for now. Certain. Accept: the tool ships without BFO.
- **RISK-6** A premise changes what a copied question means. Possible. Mitigate: the premise is a field of its own, written from the path; the copied text stays equal to its source.
- **RISK-7** The package inside a skill fails the lint or the own-code gate. Possible. Mitigate: the PLAN settles the form first, on the two existing packages in skills.
- **RISK-8** Content of a private model reaches this public repository through a fixture or an example. Unlikely, severe. Mitigate: fixtures are invented, and the review of every stage checks it.

---

## What Changes

Pointers taken up by the PLAN (`design.md`, `tasks.md`).

- A new skill for the classification method, with the engine, the five frameworks, the scoring, the
  gold set format and the run record.
- `skills/conceptual-modelling`: one step that points to it.
- `agents/conceptual-modeller.md`: loads the new skill.
- `bundles.yaml`, `facets.yaml`, `dependencies.yaml`, the docs pages and the changelog, as the
  repository asks for a new skill.

## Capabilities

### New Capabilities

- `concept-classification`: classifying the classes of a model under the shipped frameworks, with a
  best category, a band, a runner-up and an assumption for each; the method for the modeller.
- `classification-experiments`: the gold set of a project, the record of each run, the scoring and
  the comparison of runs, kept in the project; the optional upload to Langfuse.

### Modified Capabilities

None as a spec delta. The use case UC-W20 gains the skill in its `served_by`; its spec is generated
from the use case.

## Impact

- `meaningfy-architecture` gains a skill; no install breaks.
- A project that classifies needs `uv` and the `claude` command with a subscription; without `claude`, a
  person writes the answers in a file.
- The source repository, `meaningfy-ws/vaultsmith-meaningfy-tenant`, can replace its copy of the tool.

## Reconciliation

As delivered, 2026-12-29.

| Promised | Delivered | PR |
|---|---|---|
| EPIC and PLAN | shaped, gated, approved by the owner | #1175 |
| Import of the generic parts, D3 first | as planned | #1178 |
| Run record, gold set format, worksheet, scoring, comparison | as planned; no gold set, by DEC-3; runs of the old tool are not converted | #1181 |
| Best category, band, runner-up and assumption | as planned, with the known limit of DD-43 | #1182 |
| UFO/OntoUML, REA, gist and OntoClean | as planned; own derivations that no expert has checked; no BFO (DEC-6). Known limit DD-66: four frameworks cannot show that nothing fits, so such a result may read firmer than it is | #1185 |
| Real answers through `claude`, announced, capped, resumable; second look; class description | as planned; the second look and the description were not tried on a real model | #1186 |
| Method for the modeller, the agent, the docs, the upload | as planned; no upload to a real Langfuse was made, and the agent's offer to classify was not checked in a session | #1187 |
| Success measure in this repository | met on the invented model (`evidence/acceptance-report.md`, section 5) | #1188 |
| Demo: the owner runs it on a model of their choice | in part: one real run, made by the coordinator with the owner's approval, under D3 only, on an older version of a model; its record was not kept in the project | #1188 |
| Demo: with a gold set, a run is compared with the baseline | not run: no project has a gold set, and the owner ended the work without one (DD-115) | #1188 |
| Measures in a project | none taken yet; accuracy is unknown | #1188 |
