# Reliability: why most results were uncertain, and how to measure

Secondary input, written on 2026-12-29. No model was run. The findings come from the reports of the
run of 19 December and from its answer cache, unpacked in a temporary folder outside both
repositories and read by a one-off script that is not committed.

**Limit of this page.** The source repository is private. This page states each finding in words. The
counts behind them were reported to the owner in the session and belong in the source repository,
not here. The only counts used are those the owner's side allowed: of 70 classes, the uncertain
results were gist 18, REA 42, DOLCE/D3 48, BFO 60 and UFO/OntoUML 62.

## What the evidence shows

Each line is a measurement on the existing reports.

1. **An uncertain result is almost always a stopped walk.** In every framework, all uncertain results
   but one are a walk that ended on a `cannot_tell` answer. A walk that reached a leaf with one
   low-confidence step is the rare case. "Uncertain" therefore means "no category proposed", not
   "a category proposed with doubt".
2. **The stop is at the first question in three trees.** In D3, UFO/OntoUML and REA the large majority
   of the stops are at the root question; in UFO/OntoUML nearly all the others are at the second.
   gist stops at its root too, but far less often.
3. **BFO is different.** Its walks pass the first two questions and stop at the third or fourth, where
   the tree asks about matter and about boundaries in space. The classes are not physical things, and
   the path the model took offers them only spatial categories.
4. **The model says the definition is silent.** In the large majority of the stops, the reason given
   is that the definition does not state what the question asks. This is a keyword reading of the
   reasons, so it is approximate.
5. **Longer definitions did no better.** The definitions are short. Within this model, the length of
   a definition and the number of its slots show no relation with the number of frameworks that
   classified the class.
6. **Doubt is in the class and in the framework.** Most classes were classified by a minority of the
   five tree frameworks, some by none, and very few by most of them.
7. **A forced answer usually reaches a leaf.** The hand-made list of leaf candidates replayed the
   cache down every option of the doubtful question. In four of the five trees, most stopped classes
   then reach a leaf; in BFO fewer do. Whether those leaves are right is not known.
8. **The stated confidence is not usable as it is.** A `cannot_tell` answer comes with `low`, `medium`
   and sometimes `high` confidence: the scale was read as "how sure am I that I cannot tell".

## The causes, separated

| Cause | What the evidence shows | What is only a guess |
|---|---|---|
| The walk stops at the first doubt | Shown (1, 2, 7): it turns one doubtful answer into no result | |
| The prompt invites abstention | Shown in the code: the system prompt says to choose `cannot_tell` when the context does not decide, and `cannot_tell` is offered at every question. Published work reports that an explicit "unknown" option alone raises abstention on yes or no questions | How much of the stops it explains here: no run without the option exists |
| The wording of the questions | Shown for the place of the stops (2, 3): the root questions of D3 and UFO/OntoUML ask for a metaphysical commitment, and the BFO path has no home for a non-physical class | Whether a reworded question would be answered: not tried |
| Vague definitions | Shown as the model's stated reason (4) | That better definitions would cure it: finding 5 speaks against length as the lever. What a definition must say (what an instance is, whether it lasts or happens, what it depends on) is the likely lever, untested |
| Too little context | Shown in the code: no category definition, no parent definition, no sibling, no example reaches the model | That more context changes the answers: not tried |
| No repeated answers | Shown in the code: one answer per question. The tool's own demo says a second run gives different answers | How much the answers vary: never measured |
| The small model | Nothing in the run | Wholly a guess: no other model answered the same questions. One published study of OntoClean labels found the size of the model to matter far more than added definitions |

The order of the first three rows is the order of confidence: the stop rule and the abstention prompt
are mechanisms seen in the code and in every report; the rest needs an experiment.

## How "robust and reliable" can be measured

No measure exists today. Five are proposed; each needs runs that wait for the owner's consent.

| Measure | What it answers | What it needs |
|---|---|---|
| **Agreement with a gold set** | How often is a proposed category right? Scored at the leaf and at the branch, so that a near miss counts for more than a wrong branch | Classes whose category people agreed; see below |
| **Accuracy per question** (from the owner's brainstorm) | Which question is answered wrongly? It shows which wording to repair first | The gold set, with the expected answer of each question on the path to the agreed leaf |
| **Does a low score mark the wrong ones** (from the owner's brainstorm) | Is the computed score worth anything? Wrong proposals must sit among the low scores and the close calls | The gold set and the scores of a run |
| **Agreement between runs** | Does the same input give the same result? Krippendorff's alpha over repeated runs, per framework | The same run repeated, for example five times |
| **Agreement with an expert** | Does it agree with a person as well as two persons agree with each other? Cohen's kappa against one expert, read beside the agreement between experts | An expert's independent answers on the same classes |
| **The share left for a person** | How much work remains? The share of classes with no proposal, and the share proposed with doubt | Any run |
| **Cost per class** | Is it affordable? Calls, tokens, seconds and money per class and framework | The run record |

Coverage and correctness are read together: a method that proposes more is better only if what it
proposes is right as often. Lowering the uncertain share by forcing answers, with no gold set to
score them, is not an improvement.

### The ceiling set by people

Published work measured experts on this task: eight BFO experts classifying 46 entities agreed with
the authors on about half and with the majority on about two thirds (Fleiss' kappa 0.52). A tool
cannot be asked for more agreement than experts reach among themselves. The gold set therefore
records adjudicated answers, and where two categories are both defensible it records both.

### Two gold sets

- **A public set, shipped with the tool.** Classes of published ontologies that their authors already
  aligned to a foundational ontology: the OBO ontologies for BFO, ontologies built on DOLCE, the
  OntoUML model catalogue for UFO stereotypes. It costs no expert time and lets any project compare
  methods. Its weakness: a language model may have seen those alignments in training, so its scores
  flatter the model.
- **A project set, kept with the project.** Some of the project's own classes, decided by its
  modeller and checked by a second person. It is the only fair test on the project's own definitions,
  and it costs the time of two people.

The fixture gold files of the source repository are neither: they test the engine (see `survey.md`).
