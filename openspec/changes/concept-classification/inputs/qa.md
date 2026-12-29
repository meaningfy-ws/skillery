# Q&A record: concept-classification

Secondary input. The shape is open: round 1 is sent and not answered, and the owner's further ideas on
the algorithm are awaited.

need: no; the tool exists in the private repository `meaningfy-ws/vaultsmith-meaningfy-tenant` only, and no skill names a foundational framework · needed by the modeller of UC-W20 at the review of a model, and by the open change `t6-meaningfy-concepts` of that repository · extends `skills/conceptual-modelling` (one step) and the package-in-a-skill form of `skills/platform-realisation/scripts/platform_state`; the method itself is new, because no skill owns it · smallest: one skill with the method, the engine and the frameworks whose licence allows it, the run record and the measures; left out: the split of the bundle, the adoption in the source repository, a server as the record

fit: 1 · development shape · consulted: UC-W20, `inputs/survey.md`, the archived change `2026-12-19-t6-foundational-classifier` of the source repository (its DEC-1, DEC-5, DEC-7, DEC-16)

## What was read

Listed in `survey.md`, under *What was read*, and in `algorithm-options.md`, under *Sources*.

## Assumptions, until the owner corrects them

- "This result" is the classifier and its six frameworks, not the classification of the Meaningfy
  model, which stays private.
- "langsmith" means Langfuse (question 1).
- The source repository adopts the imported tool by a change of its own.
- The bundle is split in a separate EPIC (`structure.md`); the owner left that call to the planner.

## Round 1 (sent 2026-12-29, not answered)

## Q: Which service is meant by "langsmith experiments"?
- Asked because: the seed names LangSmith; Meaningfy traces with Langfuse, which has the same
  datasets and experiments, and skillery already uploads to it.
- Recommended: Langfuse only, optional, set up per project; the files in the project stay the record.
- Answer: open

## Q: Who agrees the right categories that the classifier is measured against?
- Asked because: no answer agreed by people exists, so nobody can say how often a result is right.
- Recommended: two sets. A public one, taken from published ontologies already aligned to a
  foundational ontology, shipped with the tool. And one per project, of its own classes, decided by
  its modeller and checked by a second person, kept in the project. The owner names the two people
  for the Meaningfy model.
- Answer: open

## Q: When the two conflict, which matters more: fewer classes left to a person, or fewer wrong categories proposed as sure?
- Asked because: every method trades one for the other, and the success measure needs the order.
- Recommended: fewer wrong ones. A proposal counts as sure only when repeated answers agree; the
  targets are fixed after the first measured baseline, not before.
- Answer: open

## Q: May the measuring runs use the Claude subscription, and up to what size?
- Asked because: measuring needs repeated runs, and every run that costs money or quota waits for
  the owner. Estimate, not a measurement: one method on a public set of about 40 classes, five
  frameworks and five repetitions is about 4,000 calls, near one hour with the frameworks in parallel.
- Recommended: yes, through the `claude` command as on 19 December, one experiment at a time, each
  announced with its estimated calls before it starts.
- Answer: open

## Q: The BFO decision tree has no licence in its repository; do we ask its authors for one, or ship without BFO?
- Asked because: skillery is public under GPL-3.0. A file with no licence cannot be shipped, and the
  permission of one author does not cover the co-authors or the public (`survey.md`, *Licences*).
- Recommended: ask the authors to add a licence to that repository (GPL-3.0 as for D3, or CC BY 4.0),
  and ship the other five frameworks meanwhile.
- Answer: open

## The owner's brainstorm (2026-12-29)

The owner, in the session, verbatim: "take into consideration what i brainstored in anoterh session".
The planner's reading: this is `seeds/algorithm-handout.md`, which the owner passed on just before.
The handout says of itself that the owner has not explicitly approved its design, so what follows is
proposed, not decided.

- Taken into the draft: the owner's goals (`proposal.md`, *Why*), the method (DEC-4), no number
  written by the model (DEC-10), the two measures it adds (`reliability.md`), the settings a run
  records (`experiment-data.md`).
- Question 2 above, partly answered: the brainstorm asks for 100 to 200 concepts classified by hand
  first. Who classifies and who checks stays open.
- Question 4 above, changed by it: the brainstorm prices the runs on the Anthropic Batch API, which
  needs an API key and money, where the run of 19 December used the subscription. Its own estimate,
  with its stated assumptions: about 13 dollars to compare two models on 200 concepts. The owner's
  consent and the choice between key and subscription stay open.
- Its three open questions are answered in `algorithm-options.md`, option F.

## Not yet asked

The test-scenario interview, the invariants and the risk question belong to the round after the
owner's ideas on the algorithm: they depend on the method chosen.
