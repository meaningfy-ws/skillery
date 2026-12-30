# Q&A record: concept-classification

Secondary input. Round 1 is answered, the owner's handout is tested, and the shape is closed on
2026-12-29; the open points were taken by recommendation and are listed at the end.

need: no; the tool exists in the private repository `meaningfy-ws/vaultsmith-meaningfy-tenant` only, and no skill names a foundational framework · needed by the modeller of UC-W20 at the review of a model, and by the open change `t6-meaningfy-concepts` of that repository · extends `skills/conceptual-modelling` (one step) and the package-in-a-skill form of `skills/platform-realisation/scripts/platform_state`; the method itself is new, because no skill owns it · smallest: one skill with the method, the engine and the frameworks whose licence allows it, the run record and the measures; left out: the split of the bundle, the adoption in the source repository, a server as the record

fit: 1 · development shape · consulted: UC-W20, `inputs/survey.md`, the archived change `2026-12-19-t6-foundational-classifier` of the source repository (its DEC-1, DEC-5, DEC-7, DEC-16)

## What was read

Listed in `survey.md`, under *What was read*, and in `algorithm-options.md`, under *Sources*.

## Assumptions, until the owner corrects them

- "This result" is the classifier and its six frameworks, not the classification of the Meaningfy
  model, which stays private.
- The source repository adopts the imported tool by a change of its own.
- The bundle is split in a separate EPIC (`structure.md`); the owner left that call to the planner.

## Round 1 (sent and answered 2026-12-29)

The owner's words are quoted as the coordinator relayed them; the reading after each is the
coordinator's, which this record follows. The line "Recommended" is what was sent.

## Q: Which service is meant by "langsmith experiments"?
- Asked because: the seed names LangSmith; Meaningfy traces with Langfuse, which has the same
  datasets and experiments, and skillery already uploads to it.
- Recommended: Langfuse only, optional, set up per project; the files in the project stay the record.
- Answer: "what do we surrently use langsmith? or languse? that one is the optional solution".
  Reading: Meaningfy traces with Langfuse, so Langfuse, optional, set up per project; the files in
  the project stay the record; no LangSmith.
- → DEC-8

## Q: Who agrees the right categories that the classifier is measured against?
- Asked because: no answer agreed by people exists, so nobody can say how often a result is right.
- Recommended: two sets. A public one, taken from published ontologies already aligned to a
  foundational ontology, shipped with the tool. And one per project, of its own classes, decided by
  its modeller and checked by a second person, kept in the project. The owner names the two people
  for the Meaningfy model.
- Answer: "Only a set per project". Reading: skillery ships no public gold set; it ships the format,
  the method for building a set and the scoring; the set and its results stay in the project. So
  skillery can publish no accuracy figure and the first baseline runs in a project. Who labels is not
  decided; proposed: 30 classes, labelled blind to the tool (`reliability.md`, *A gold set per
  project*).
- → DEC-3

## Q: When the two conflict, which matters more: fewer classes left to a person, or fewer wrong categories proposed as sure?
- Asked because: every method trades one for the other, and the success measure needs the order.
- Recommended: fewer wrong ones. A proposal counts as sure only when repeated answers agree; the
  targets are fixed after the first measured baseline, not before.
- Answer: "Fewer classes left for a person to decide". The opposite of the recommendation. Reading:
  the tool always gives a best category for each class and framework, with its confidence and the
  assumption it rests on; "cannot tell" is no longer an ending; the doubt stays visible, so that a
  weak answer never looks like a sure one.
- → DEC-11

## Q: May the measuring runs use the Claude subscription, and up to what size?
- Asked because: measuring needs repeated runs, and every run that costs money or quota waits for
  the owner. Estimate, not a measurement: one method on a public set of about 40 classes, five
  frameworks and five repetitions is about 4,000 calls, near one hour with the frameworks in parallel.
- Recommended: yes, through the `claude` command as on 19 December, one experiment at a time, each
  announced with its estimated calls before it starts.
- Answer: "Yes, one at a time". Reading: the owner's Claude subscription, one experiment at a time,
  each announced with its estimated calls before it starts; no run during shaping. The estimate sent
  leaned on a public set, which is dropped. New estimate, not a measurement: the proposed method on a
  project set of 30 classes, five frameworks and five repetitions is 750 calls, one per class,
  framework and repetition, before any second look by a stronger model. The consent covers the
  subscription; the Batch API of the brainstorm needs a key and money, and a new consent.
- → DEC-12

## Q: The BFO decision tree has no licence in its repository; do we ask its authors for one, or ship without BFO?
- Asked because: skillery is public under GPL-3.0. A file with no licence cannot be shipped, and the
  permission of one author does not cover the co-authors or the public (`survey.md`, *Licences*).
- Recommended: ask the authors to add a licence to that repository (GPL-3.0 as for D3, or CC BY 4.0),
  and ship the other five frameworks meanwhile.
- Answer: "Ship the other five, prepare a request to its authors". Reading: the text is prepared
  only, and nobody sends it before the owner has seen it and said yes. The draft is kept outside this
  repository. Read again on 2026-12-29: the BFO repository still has no licence, and its issue
  tracker is switched off; the D3App repository is GPL-3.0.
- → DEC-6

## The owner's brainstorm (2026-12-29)

The owner, in the session, verbatim: "take into consideration what i brainstored in anoterh session".
The planner's reading: this is `seeds/algorithm-handout.md`, which the owner passed on just before.
The handout says of itself that the owner has not explicitly approved its design, so what follows is
proposed, not decided.

- Taken into the draft: the owner's goals (`proposal.md`, *Why*), the method (DEC-4), no number
  written by the model (DEC-10), the two measures it adds (`reliability.md`), the settings a run
  records (`experiment-data.md`).
- On question 2: the brainstorm asks for 100 to 200 concepts classified by hand first, for an input
  of thousands; the 30 proposed above is the smallest set for a model of some dozens of classes.
- On question 4: the brainstorm prices the runs on the Anthropic Batch API, which needs an API key
  and money; the owner's answer covers the subscription only.

## The handout, passed on by the coordinator (2026-12-29)

The coordinator: the handout is "the owner's preferred direction, to be tested by you, not as a
decision"; the answers of round 1 stand. Its three open questions, answered by the coordinator:

## Q: Is there a set of concepts already classified by hand?
- Asked because: the handout wants accuracy measured before anything is trusted.
- Answer (coordinator): no set classified by hand exists yet.
- → DEC-3

## Q: May the definitions be sent to an outside service?
- Asked because: the handout prices a paid batch service.
- Answer (coordinator): the definitions already go to Claude through the owner's subscription, as on
  19 December. A paid API or another provider is a new question for the owner.
- → DEC-12, DEC-16

## Q: Which decision trees?
- Asked because: the handout assumes yes or no questions and 20 of them.
- Answer (coordinator): the five frameworks that ship.
- → DEC-13

The test of the handout against those five trees, the chosen method and the cost are in
`algorithm-options.md`.

## Taken by recommendation at the close of the shape (2026-12-29)

No question was sent for these: each is the planner's recommendation, logged in
`evidence/decisions-log.md`, and the owner can overturn any of them.

- The method is the handout's, with five changes (DEC-4, DEC-10, DEC-13, DEC-14). The one that goes against
  the handout's text: a scale of four words with no "unclear".
- The scale values, the number of runs and the bands are starting guesses, set per project (DEC-14).
- One call per class, framework and run; the mode with one call per question is kept for comparison
  (DEC-4).
- The class description is built as an optional step and kept only where it scores better (DEC-15).
- A large input is feasible in time on the subscription, several calls at once; whether its usage
  limits carry it is not known (DEC-16, corrected on 2026-12-29 after the coordinator's check of the
  time estimate).
- A first project set of 30 classes, labelled blind to the tool (DEC-3).
- A new skill in `meaningfy-architecture`, a package inside it, no bundle split here (DEC-1, DEC-5,
  DEC-9).
- Not built: a classification per sense of a concept, learning from earlier decisions, a leaf-first
  choice, a panel of models, a local open model, decision models, a public gold set.

## What the EPIC must prove (taken, not asked)

On a fixture model that is invented for the purpose, with a scripted answerer:

- every class has a best category in every framework, and none ends on "cannot tell";
- a tree with several options per question, a tree with ways out and OntoClean each give a result;
- split answers give a weak band, agreeing answers a firm one, and a weak result is marked in both
  reports;
- a second run with the same recorded answers gives the same results;
- a gold file in the project gives a score table, and two runs give one comparison table;
- a run with no gold file says that its bands are not calibrated;
- `@manual`: the owner runs it on a model of their choice with their subscription, after the run is
  announced with its calls.

## Facts that must stay true (taken, not asked)

- The scores of all leaves and ways out of one tree add up to 1. Breaks if: an option is left out
  of the division.
- Each class and framework has exactly one best category. Breaks if: a tie is reported as two.
- The results are a function of the recorded answers and the settings alone. Breaks if: scoring
  calls the model.
- The model writes no number that enters a score. Breaks if: a confidence figure is parsed from text.
- The text of a copied question equals its source. Breaks if: a premise is merged into it.
- No file of a run is written outside the project's folder, and none into the model. Breaks if: the
  tool edits the schema.

## Risks (taken, not asked)

In `proposal.md`, *Risks*, as RISK-1 to RISK-8.

## Q: How should the request to the BFO authors be made?
- Asked because: the request was drafted, outside this repository, and waited for the owner.
- Answer (the owner, 2026-12-29, relayed by the coordinator): "Do not ask for now". BFO stays out,
  no request is made, and no task or stage waits for one. The draft stays outside this repository.
- → DEC-6

## Left for the owner

Nothing blocks the PLAN. One thing waits for the owner outside this change: the choice of who labels
the first project set.
