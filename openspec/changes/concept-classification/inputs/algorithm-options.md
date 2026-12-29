# Algorithm options for the brainstorm

Secondary input, written on 2026-12-29 and revised the same day after the owner's answers and
handout. The options come first, as they were surveyed; the handout is then tested against the five
trees that ship, and one method is chosen (*The chosen method*). The owner decided that there is no
public gold set and that no class ends with a person for want of a category (`qa.md`); where an
option below says "to a person" or "the gold set", read "reported as weak" and "a project's gold set".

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
- **Tested below** against the five trees that ship.

## The handout compared with the options and the causes

The coordinator passed the handout on as the owner's preferred direction, to be tested, not as a
decision. Against the causes of `reliability.md`:

| Cause found | A | B | C | D | E | F, the handout |
|---|---|---|---|---|---|---|
| The walk stops at the first doubt | fixes | fixes | no | no | no | fixes |
| The prompt invites the model to abstain | fixes | partly | no | no | no | **keeps it**, as the middle word "unclear" |
| One answer per question, never repeated | fixes | no | no | fixes | no | fixes |
| A confidence word nobody can check | fixes, by the vote | no | no | partly | no | fixes, by a scale mapped in code |
| The doubt sits at the first question | no | fixes | partly | no | partly | no |
| The definition is silent | no | no | fixes, if the profile is not invented | no | partly | no |
| Alternatives are hidden | two branches at most | three leaves | no | no | no | all leaves ranked |
| Calls per class and framework | depth times repetitions | about the baseline | one or two per class | more | about the baseline | the repetitions only |

F is the best base: it removes the stop, repeats, ranks every leaf, and costs the fewest calls. It is
weak exactly where the evidence is strongest, at the first question, and it leaves the silent
definition alone. The chosen method is therefore F with five changes, plus C as its first tested
addition. B, D and E are not built in this EPIC.

## The handout tested against the five trees that ship

The shapes were measured on the framework files (generic material, no model content):

| Framework | Questions | With more than two options | Leaves | Questions on a path | Ways out of the framework |
|---|---|---|---|---|---|
| D3 (DOLCE) | 24 | 0 | 19 | 2 to 10 | 6 |
| UFO/OntoUML | 9 | 3 | 14 | 2 to 4 | 0 |
| gist | 9 | 8 | 32 | 2 | 0 |
| REA | 2 | 1 | 4 | 1 to 2 | 0 |
| OntoClean | no tree: four tags, with 3, 2, 3 and 2 values | | | | |

No question is reached from two places, so every question has exactly one path to it.

**1. Binary or not; OntoClean.** Only D3 is binary. The handout's "yes to no" scale does not cover
gist, where nearly every question is a choice among several. Rule: on a question with more than two
options the model gives one scale word for each option; code divides the values by their sum, so that
the options of one question add up to 1 and the product along a path still works. D3 has six options
that lead out of the framework; they are scored like leaves, the best category is always reported,
and a note says so when a way out scores higher. OntoClean fits without multiplying: each tag is one
question, and the result is the best value and its band for each of the four tags.

**2. Conditional phrasing; licence and meaning.** Every question can be phrased conditionally,
because each has exactly one path: the premise is the list of answers on that path, and code can
write it. The premise is added as a field of its own, marked `derived`; the question text is left as
it is. For D3 (GPL-3.0, copied node by node) a changed text must be marked as changed, and a
plain-language D3 would be our reading of the tree, no longer the published one: it is kept as a
second, derived version and admitted only if it scores better on a project's set. The wording of
UFO/OntoUML, REA, gist and OntoClean is already ours and may be reworded freely. One limit remains:
an answer given under a premise the class does not meet is a guess; the product scales it down, and
it is never shown as a finding.

**3. Multiplying.** Two effects. *Length:* the leaf scores of a tree add up to 1, but a long path
scores lower than a short one answered just as firmly. With 0.75 on each step, a D3 leaf two
questions deep scores 0.56, one six deep 0.18, one ten deep 0.06. The handout's fixed gap of 0.2
between the first two leaves therefore means different things at different depths: it is not used.
*Dependence:* the answers on one path are not independent (whoever answers "it lasts" will answer
the next question to fit), so the product is not a probability. It is used for one thing, the order
of the leaves. The doubt is read from three figures that do not depend on depth: the averaged value
at the question where the best and the second path part, the weakest step on the best path, and the
share of the runs whose own best leaf is the reported one.

**4. The middle word "unclear".** Here the evidence disagrees with the handout. In the run of
19 December the walks stopped mostly at the first question of D3, UFO/OntoUML and REA
(`reliability.md`, 2). With "unclear" on the scale the same doubt becomes 0.5 there: both halves of
the tree get the same weight and the best leaf is decided by a coin toss lower down, with a product
that looks like a result. And a published study found that offering "unknown" on true or false
questions is itself what makes a model abstain (Ling and colleagues, below). So the scale has four
words, "yes", "probably yes", "probably no" and "no", and no middle one. The doubt is not lost: it
shows as "probably", and as disagreement between runs, where an average near 0.5 is measured, not
stated. With each word the model states in one line the assumption it made about the class, which is
what the owner asked to see. The class description of option C matters most here: it gives the first
question something to rest on. It is the first addition to be tested.

**5. Scale values and thresholds.** 0.95, 0.75, 0.25 and 0.05, five runs, and every line between
"firm" and "weak" are starting guesses. They are settings recorded with each run. A project sets them
from its own gold set; until it has one, every report says that the bands are not calibrated.

**6. One call for all questions.** Answers given together can be made to fit each other, which
would make the scores look firmer than they are; shuffling changes the order, not this. Nothing
published settles it for this task. The method starts with one call, for the cost, and keeps the
mode the imported engine already has, one call per question, so that a project can compare the two
on its set.

## The chosen method

For each class and each framework:

1. Optional first step, once per class: describe the class (option C), each statement marked as
   stated in the model or assumed.
2. One call asks every question of the tree, each with its premise, in shuffled order. For each the
   model gives a one-line reason with its assumption and a word of the four-word scale; for a
   question with several options, a word for each option. The model writes no number.
3. The call is repeated five times. Code maps the words to values, averages them, scores every path
   and orders the leaves.
4. The result is the best category, the runner-up, a band (firm, leaning or weak) and the assumption
   at the deciding question. No result is "cannot tell".
5. A weak result is asked once more of a stronger model, in the same way; it is then reported with
   the band it has. A person reads the weak ones first; nothing waits for a person.

Where it differs from the handout, and why:

| The handout | The chosen method | Why |
|---|---|---|
| Five words, with "unclear" | Four words, no middle one; the assumption stated | Check 4: the middle word moves the old stop into the first question |
| Yes or no questions | A word for each option where there are several; ways out scored; OntoClean as four separate choices | Check 1: one tree of five is binary |
| A gap below 0.2 between the first two products | Bands from the deciding question, the weakest step and the agreement of the runs | Check 3: the product depends on depth and the steps depend on each other |
| Questions reworded in plain language | A premise added as a derived field; a reworded D3 only as a second version | Check 2: licence and meaning of a copied tree |
| Then to a person | Reported as weak, with the best category | The owner's answer 3 |
| 100 to 200 classified by hand, in general | 30 for a model of some dozens of classes; 100 to 200 for thousands; in the project only | The owner's answer 2; `reliability.md` |
| The Batch API | The `claude` command on the owner's subscription, one experiment at a time | The owner's answer 4 |
| One classification per sense of a concept | Not built: a class of a model has one definition; the modeller splits it first | Smallest sufficient |

Taken over as they stand: every question answered and every path scored; no number written by the
model; repeated runs with shuffled questions; the score read as firmness, never as the chance of
being right; a stronger model for the close calls; measure on hand-classified concepts before
trusting anything. Not built here, as the handout itself leaves them for later: a local open model
read by its token probabilities, and decision models.

## Cost

All figures are estimates; none is measured. Calls are counted as classes times frameworks times
runs, one call per class, framework and run. The sizes are chosen as examples.

| Case | Calls |
|---|---|
| 100 classes, five frameworks, five runs | 2,500 |
| the same, with the class description first | 2,600 |
| the same, with a second look at one result in five by a stronger model (an assumed share) | about 3,000 to 3,100 |
| a project set of 30 classes, five frameworks, five runs | 750 |
| for comparison, 100 classes with one call per question (48 questions over the five frameworks) | 24,000 |
| 5,000 classes, five frameworks, five runs | 125,000 |
| 10,000 classes, five frameworks, five runs | 250,000 |
| 10,000 classes, one framework, five runs (the handout's case) | 50,000 |

On the owner's subscription a run costs quota and time, not money. The time, corrected on
2026-12-29 (the first version assumed 10 seconds per call, one after another, which the record of the
earlier run contradicts):

- **Measured.** The record of the run of 19 December says that six jobs ran at once, one per
  framework, and that each job made its calls one after another. Its pace was near the lower end of
  the ranges below; its size and duration are not given here.
- **Assumed.** A new call carries every question of a tree, up to 24 answers with a reason each,
  where an old call carried one. It is longer; how much is not measured. The range taken is 5 to 30
  seconds per call inside a job: the floor rests on that run, and the ceiling is six times the floor.
- **Calls at once.** "One experiment at a time" is the owner's limit on experiments, not on the
  calls inside one. With six at once, as on 19 December, the range is 1 to 5 seconds per call overall.

| Case | Calls | Time, six calls at once |
|---|---|---|
| 100 classes, five frameworks | 2,500 | 40 minutes to three and a half hours |
| 10,000 concepts, one framework | 50,000 | 14 hours to 3 days |
| 5,000 classes, five frameworks | 125,000 | one and a half to 7 days |
| 10,000 concepts, five frameworks | 250,000 | 3 to 15 days |

So a large input is feasible in time: thousands of concepts under one framework are a run of one to
three days, which can stop and resume from its recorded answers. What is not known is whether the
subscription's usage limits carry that many calls; the run of 19 December, far smaller, met none. Only
announced runs of growing size can say. Two ways to shrink a run: one framework instead of five, and
fewer repetitions for classes whose first runs agree. A paid service stays a question for the owner.

Prices, read on 2026-12-29 on Anthropic's page
(https://platform.claude.com/docs/en/about-claude/pricing), per million tokens, input and output:
Haiku 5.5 $0.10 and $0.50 (prompts up to 100,000 tokens), Sonnet 5.6 $2 and $10, Opus 5.6 $4 and
$20; the Batch API takes 50% off both. With the handout's assumption of 2,500 tokens in and 800 out
per call, its figures hold: 50,000 calls cost about $16 on Haiku in batch and about $325 on Sonnet
in batch, and a second look at 2,000 concepts by Opus in batch about $26. By the same assumption,
2,500 calls would cost about $1.60 on Haiku at the standard price, and 250,000 calls about $81 on
Haiku in batch. Of the five frameworks only D3 is as long as the handout's 20 questions, so
these lean high. No paid run is part of this EPIC.

## The handout's three open questions

Answered by the coordinator on 2026-12-29, with this basis:

1. *Is there a set classified by hand?* No. None exists yet; a project builds its own (`reliability.md`).
2. *May the definitions go to an outside service?* They already go to Claude through the owner's
   subscription, as in the run of 19 December. A paid API or another provider would be a new
   question for the owner.
3. *Which trees?* The five frameworks that ship, measured above.

## The recommendation before the owner's answers

Kept for the record; *The chosen method* above replaces it. After the owner's brainstorm
(`seeds/algorithm-handout.md`) the first reading was: **F is the proposed method, then C.** F answers the same two causes as A, costs fewer calls, ranks every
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
