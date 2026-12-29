# Algorithm options for the brainstorm

Secondary input, written on 2026-12-29. These options are material for the brainstorm with the owner,
who announced further ideas on the algorithm. One is recommended; the choice stays open.

"Baseline" is the tool as it is: a top-down walk, one answer per question, a stop at the first
`cannot_tell`. Costs are in model calls per class and framework, against a baseline of about four to
seven. They are estimates until a run measures them.

## The options

### A. Walk to the end, vote, and report the doubt

The walk never stops. At each question the model must choose the most plausible option and state the
assumption it made about the class; "the definition does not say" becomes a recorded assumption, not
an exit. Each question is asked several times and the majority is taken; the share of the vote is the
confidence, and the model's own confidence word is dropped. A split vote sends the walk down both
branches, to a bounded depth. The result is always one or two leaf candidates, each with the path,
the vote and the assumptions.

- **Fixes:** the stop at the first doubt, the invitation to abstain, the single answer, the unusable
  confidence scale.
- **Does not fix:** a question that does not fit the class, a definition that is truly silent.
- **Cost:** the baseline times the number of repetitions (three to five).
- **Evidence:** in the run of 19 December nearly every uncertain result is a stopped walk, and a
  forced answer reaches a leaf for most of them (`reliability.md`, 1 and 7). Self-consistency and the
  abstention study below. Whether the forced leaves are right is unknown.

### B. Choose a leaf first, then check it with the tree

One call shows the model all leaf categories of the framework with their definitions and examples and
asks for the three best, ranked, each with a reason. The tree is then used as a check: for each
candidate, the questions on the path from the root to that leaf are asked, and every answer must lead
towards it. A candidate whose path holds is confirmed; candidates that fail, or two that both hold, go
to a person.

- **Fixes:** the fragile root question (a leaf description is concrete where the root question is
  metaphysical), the missing category definitions, the error that spreads down a top-down walk.
- **Does not fix:** the single answer, unless combined with repetition.
- **Cost:** one call plus the length of one to three paths: close to the baseline.
- **Evidence:** the stops cluster at the root questions (`reliability.md`, 2). One study of
  hierarchical classification found a flat choice slightly better than top-down steps. No published
  comparison exists for foundational ontologies.

### C. Describe the class first, then classify

Before any framework is asked, one step writes an ontological profile of the class: what one instance
is, an example, whether it lasts or happens, what it depends on, how two instances are told apart.
The profile is drawn from the definition, the slots, the parents' definitions, the sibling classes
and the module's description. Every statement is marked as stated in the model or assumed. The
frameworks are then asked with the profile as context. The assumed statements are listed for the
modeller: they are the missing parts of the definition.

- **Fixes:** vague definitions and too little context, which is what the model names as its reason in
  most stops (`reliability.md`, 4). The profile is made once and serves all frameworks.
- **Does not fix:** the stop rule; an invented profile gives a confident wrong category.
- **Cost:** one or two calls per class, shared by all frameworks, plus the modeller's review.
- **Evidence:** the model's stated reasons. The published trees were improved the same way, by
  rewording questions and adding examples, with higher confidence of the users and no accuracy
  figure. Finding 5 warns that length alone is not the lever.

### D. Small model first, then a larger one, then a person

The small model answers with repetition. Classes whose votes agree are done. The others go to a
larger model, or to a panel of two different models; what they do not settle goes to a person.
Results are also compared across frameworks through published alignments (a class placed among the
things that last in one framework and among the things that happen in another is flagged).

- **Fixes:** the limit of the small model, if it is one; the cost of using a large model everywhere.
- **Does not fix:** anything in the prompt or the walk, on its own.
- **Cost:** the baseline with repetition, plus large-model calls for the disputed share.
- **Evidence:** none in the run of 19 December: no second model answered. One study found a stronger
  model far better at OntoClean labels; one found a panel of smaller judges closer to people than one
  large judge, on a different task.

### E. Learn from the decisions already taken

Every category a person confirms is kept in the project. A new class is classified with the nearest
decided classes as examples, and the confirmed category of its parent limits the choice: the
framework's own rules exclude what a subclass cannot be.

- **Fixes:** disagreement with the project's own decisions; it gets better as decisions accumulate.
- **Does not fix:** the first run, when nothing is decided.
- **Cost:** about the baseline, plus the time of the person who decides.
- **Evidence:** a rule-based tool for UFO propagates known categories through a taxonomy and excludes
  impossible ones; classifiers trained on labelled definitions do well on their own data and much
  worse on another ontology.

### F. Answer every question once, score every path (the handout)

Added on 2026-12-29 from `seeds/algorithm-handout.md`, which the owner passed on; untested, and not
explicitly approved by the owner. One call per class answers all the questions of a tree, each
worded so that it makes sense off the main path. The model gives a reason and one of five words from
"yes" to "no"; code maps the word to a value that is never 0 or 1. The call is repeated five times
with the questions shuffled, and the values are averaged. Code multiplies the values along every
path, which ranks all leaves. A small gap between the first two sends the class to a stronger model,
then to a person.

- **Fixes:** the stop at the first doubt and the single answer, as A does; the unusable confidence
  word, by a fixed scale mapped in code; and it ranks every alternative, where A follows at most two.
- **Does not fix:** a definition that is silent. The handout says it itself: the score shows how
  firmly the model answers, not how likely it is right.
- **Cost:** five calls per class and framework, whatever the depth of the tree: below A.
- **Evidence:** the same findings as A (`reliability.md`, 1 and 7). Two things are untested: whether
  answers given in one call influence each other, and whether a model answers a conditional question
  about a branch it would not take.
- **What this survey adds to it:**
  - Its three open questions have answers here: no hand-classified set exists (`reliability.md`); the
    tool already sends only labels, definitions, slots and parent names to an API (`survey.md`); the
    trees are those of `survey.md`: D3 has 24 questions, BFO 20, UFO/OntoUML 9, gist 9 and REA 2.
  - Only D3 is binary throughout. BFO, UFO/OntoUML and REA have some questions with more than two
    options and gist has almost only such questions, so the score must cover a choice among several
    options, not only yes and no. OntoClean has no tree.
  - Rewording a question of a `copied` tree makes it our reading: its status becomes `derived` and it
    is a new version of the framework (`survey.md`, *Licences*).
  - On this model the doubt sits at the root question. If the root stays near "unclear", every leaf
    score is flat, and most classes would go to the stronger model. Only a run can say.

## Recommendation

Revised on 2026-12-29 after the owner's brainstorm (`seeds/algorithm-handout.md`): **F is the
proposed method, then C.** F answers the same two causes as A, costs fewer calls, ranks every
alternative and meets the owner's goals (thousands of concepts, the cheapest reliable way, all paths
covered, one score for any length of tree). A and the tool as imported become the runs F is compared
with on the gold set. Three points of the brainstorm are taken over as they stand:

- no confidence number written by the model (the owner's objection): words on a fixed scale, mapped
  and combined in code;
- 100 to 200 concepts classified by hand before anything is trusted, with accuracy measured per
  question and a check that low scores mark the wrong answers;
- a concept with several senses is classified once per sense.

Kept for a later comparison on the labelled set, as the brainstorm says: a local open model read by
its yes and no token probabilities, for definitions that may not leave the machine, and decision
models that compute a score per option.

The paragraph below is the recommendation of the first survey, kept for the record.

**A first, as the measured baseline, then C.** A removes the two mechanisms the evidence shows (the
stop and the invitation to abstain) at the lowest design risk, and its vote gives the first usable
confidence. C addresses the reason the model itself gives. B, D and E are each admitted only when
they beat A on the gold set. None of this can be claimed before the measures of `reliability.md`
exist: the first deliverable is the gold set and the run record, not a new algorithm.

## Sources

Read on 2026-12-29 by a research helper of this session, on the public web; nothing from the private
repository was sent. The depth of each reading is stated. The planner checked the title, authors and
abstract of the abstention study itself; its figures are the helper's reading.

| Source | Read | What it gives |
|---|---|---|
| Keet, Khan, Ghidini, "Ontology authoring with FORZA", CIKM 2013, https://doi.org/10.1145/2505515.2505539; the D3App repository, https://github.com/mkeet/D3App | abstract; README and the start of the tree file | The DOLCE decision tree. No accuracy figure was read |
| Emeruem, Keet, Khan, Wang, "BFO Classifier", FOUST at JOWO 2022, https://ceur-ws.org/Vol-3249/paper3-FOUST.pdf | design and evaluation | One ontologist re-aligned two ontologies with the tree; same class as the original for 4 of 16 and 5 of 17 entity trees. No gold standard, no agreement figure |
| Bernabé, Keet, Khan, Mahlaza, "A method to improve alignments between domain and foundational ontologies", FOIS 2023, https://pubs.cs.uct.ac.za/1678/1/FAIA-377-FAIA231123.pdf | method, evaluation, discussion | The seven mistake types; reworded questions with examples. No accuracy or agreement figure |
| Stevens, Lord, Malone, Matentzoglu, "Measuring expert performance at manually classifying domain entities under upper ontology classes", Journal of Web Semantics 2019, https://arxiv.org/pdf/1810.05093 | method and results | Eight experts, 46 entities: 51% agreement with the authors, 69% with the majority, Fleiss' kappa 0.52 |
| Lopes and colleagues, classification into DOLCE and BFO classes from definitions, https://ceur-ws.org/Vol-3346/wtdo1.pdf, https://ceur-ws.org/Vol-3882/llm-2.pdf, https://scitepress.org/Papers/2024/125576/125576.pdf | results sections | Trained classifiers reach 0.8 to 0.9 F1 on their own data; a term with its definition beats the definition alone |
| Sousa and colleagues, BERT models for DOLCE classes, 2024, https://ceur-ws.org/Vol-3637/paper32.pdf | evaluation | 0.87 in cross-validation, 0.41 to 0.45 on another ontology |
| Barcelos and colleagues, "Inferring ontological categories of OWL classes using foundational rules", FOIS 2023, https://nemo.inf.ufes.br/wp-content/papercite-data/pdf/inferring_ontological_categories_of_owl_classes_using_foundational_rules_2023.pdf | tool and evaluation | Rules of gUFO propagate and exclude categories in a taxonomy; no language model |
| Zhao, Vetter, Aryan, "Using large language models for OntoClean-based ontology refinement", 2024, https://arxiv.org/pdf/2403.15864 | full text | A stronger model erred about 4% on identity and rigidity, a weaker one 60 to 70% on identity and unity |
| Wang and colleagues, "Self-consistency improves chain of thought reasoning", 2022, https://arxiv.org/pdf/2203.11171 | results | A majority over sampled answers raises accuracy; the share of agreement follows accuracy |
| Tian and colleagues, "Just ask for calibration", 2023, https://arxiv.org/pdf/2305.14975 | method and results | Stated confidence can be calibrated on some models and not on others |
| Ling and colleagues, "LLM abstention can be a prompt artifact, in addition to genuine uncertainty", EMNLP 2026, https://aclanthology.org/2026.emnlp-main.549/ | introduction, method, main table | Adding an "unknown" option to true or false questions cut accuracy sharply and produced a majority of abstentions on one set; multiple-choice sets changed little |
| Aravindan, Kejriwal, "Second guess", 2026, https://arxiv.org/pdf/2605.25394 | main text | Asking twice, with and without "I don't know", detects unstable answers and adds abstentions |
| Vallejo Vera, Driggers, language models as annotators, 2024, https://arxiv.org/pdf/2408.15895 | setup and reliability | Agreement of one model with itself above 0.8 alpha, with people at best 0.56: stability is not correctness |
| Verga and colleagues, "Replacing judges with juries", 2024, https://arxiv.org/pdf/2404.18796 | introduction, method, key tables | A panel of smaller judges agreed with people more than one large judge |
| Yoshimura, Kashima, hierarchical classification with black-box language models, 2025, https://arxiv.org/pdf/2508.04219 | method and results | A flat choice of leaf was slightly better than top-down steps on one data set |

Not read: the body of the FORZA paper; the 2023 journal paper of Lopes and colleagues; work on
predicting OntoUML stereotypes with language models; anything specific to gist.

## Gaps in the published work

Nothing read measures a language model walking the D3 or the BFO tree, compares a tree with a flat
choice for foundational categories, controls for the quality of the definition, or measures
abstention on this task. The experiments of this EPIC would be first measurements, not replications.
