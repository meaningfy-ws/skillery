# Acceptance report: concept-classification

Written on 2026-12-29 for the owner. **Everything that can be proven in this repository passes. How
often the tool is right is not known, and two checks need a person.**

## 1. In short

A modeller needs to know what kind of thing each class of a model is: an object, an event, a role.
The new skill `concept-classification` asks the questions of five published frameworks about each
class. It always names a best category, and a *band* (firm, leaning or weak) for how steady the answers
were. Only one framework, D3 (the DOLCE decision diagram), was tried with a real model. No release has
the skill yet.

| You asked for | You got | Not shown |
|---|---|---|
| The tool imported | Five frameworks; the sixth, BFO, has no licence | |
| A robust, reliable method | Five answers per class; same answers, same results | **No accuracy figure stands behind "reliable"** |
| Data of past and future experiments, per project | A folder per run; score, compare, optional upload to Langfuse, the tracing service | Old runs are not converted |
| Fewer classes left for a person | 0 of 8 invented classes without a category; 3 in the old method | A weak result still needs a person |

## 2. What was done

- Plan, approved by you: [#1175](https://github.com/meaningfy-ws/skillery/pull/1175)
- Stage 1, the old method on D3: [#1178](https://github.com/meaningfy-ws/skillery/pull/1178)
- Stage 2, run record, scoring, comparison: [#1181](https://github.com/meaningfy-ws/skillery/pull/1181)
- Stage 3, the new method: [#1182](https://github.com/meaningfy-ws/skillery/pull/1182)
- Stage 4, UFO/OntoUML, REA, gist, OntoClean: [#1185](https://github.com/meaningfy-ws/skillery/pull/1185)
- Stage 5, real answers through `claude`: [#1186](https://github.com/meaningfy-ws/skillery/pull/1186)
- Stage 6, guide for modellers, upload: [#1187](https://github.com/meaningfy-ws/skillery/pull/1187)

## 3. How it was done

The method is your handout's, with three main changes: no word "unclear", which invites abstaining; the
band, not a gap of 0.2; your subscription, not the paid batch service. Not done: a result per sense of a
concept, and 100 to 200 concepts classified by hand. All 44 tasks of the plan are done, two small
fixes from the first real run and one from a review included.

## 4. Decisions to vet

You approved the plan. Points 2 to 5 were decided in delivery; accepting each is recommended.

1. **Figures of a private model are public; you may want to change this before accepting.** Its counts,
   without names, are in `proposal.md` (lines 16, 17, 105), `inputs/reliability.md` (9, 10),
   `inputs/seeds/owner-seed.md` (15, 16) and `inputs/algorithm-options.md` (239, 243, 263). The decisions
   log (DD-111) publishes the figures of the first real run, against the proposal's No-go; `SKILL.md`
   (132) and the text of #1187 repeat one. You decide: remove them, or widen the No-go by one clause.
   Recommended: remove both. Lines 16 and 17 would read "On the first real model it left most classes
   undecided under most frameworks"; lines 76 and 115 need new wording. The git history keeps them.
2. **Short paths are favoured** (DD-43): a category one question away can beat one six questions away,
   against the answers. Such a result is always weak. Testing another rule needs hand labels.
3. **Four frameworks cannot say "nothing fits"** (DD-66): all but D3 always name something, and it may
   read leaning or firm. The skill warns of it.
4. **Those four are our own derivations**, checked by no expert (DD-56 to DD-59, DD-67, DD-68). Have an
   ontologist read them before you rely on them.
5. **A run with one repetition can read firm** (DD-51), so keep the default of five. **`upload` sends class
   names, labels and results without asking** (DD-103); the connection variables were set in the shell of
   this demo, so it would have sent. The skill tells the agent to ask you first.

The rest of the 120 are routine or yours: `evidence/decisions-log.md`.

## 5. Demo and assessment

Run on 8 invented classes with answers written by hand. No model was called.

| Criterion | Seen | Result |
|---|---|---|
| Every class has a best category with a band in each of the five frameworks; none ends on "cannot tell" | 8 of 8 in each; for OntoClean, a value and a band for each of 4 tags | pass |
| The same recorded answers give the same results | Five runs worked out again, files identical | pass |
| A gold file (a person's labels; here invented) gives a score table; two runs give one comparison table | Both written | pass |
| Without consent a real run is only announced; without its connection variables the upload stops | "Nothing was asked"; exit code 2 | pass |
| The 19 automated scenarios | Traced to tests; 714 passed, 0 failed | pass |
| Full check (`make validate`) on each stage | Green, as the pull requests record | pass |
| Full check on this report's commit | The lead runs it before the merge | not run |
| Manual scenario: the modeller is pointed to the classification | The agent's text says so; no session checked | needs a person |
| Manual scenario and proposal's demo: the owner runs the classifier on a model of their choice | Covered in part, below | needs a person |
| Demo, second half: with a gold set, a run is compared with the baseline | No project has a gold set | not run |
| Project measures: 1. classes with no category; 2. share weak; 3. share right; 4. whether the wrong ones are weak; 5. agreement and calls per class | No recorded run in a project | not run |

**The first real run** was made with your approval, under D3. Every class got a category. The band
showed how steady the answers were, not whether a definition was clear, and at least one result was
probably wrong. The record was not kept in the project, so the second manual scenario is covered only
in part.

**To check the manual scenarios**, from the repository root:

1. Start `claude --plugin-dir bundles/meaningfy-architecture`; ask the agent `conceptual-modeller` to
   validate `skills/concept-classification/assets/examples/model.yaml`. It should offer to classify, and
   name the skill.
2. When your model is refactored, run the last command below on it, without `--out` and with a few
   `--class <name>`; read the announcement, then add `--yes`. Look for a category and a band per class, and the record in `classification/runs/` beside
   the model.

**To try the tool** without a model call:

```
T=$(mktemp -d); F=tests/fixtures/concept_classification
C="uv run skills/concept-classification/scripts/classify.py"
$C run $F/model --framework d3 --answers $F/answers-d3-tree.yaml --out $T/new
$C run $F/model --framework d3 --mode walk --answers $F/answers-d3-walk.yaml --out $T/old
$C compare $T/old $T/new --gold $F/gold.yaml --out $T/table.md
$C run $F/model --framework d3 --answerer claude --out $T/real
```

Read `$T/new/report.md` and `$T/table.md`; the shares "right" rest on invented labels.

## 6. Measurements

None in a project yet. Measure 1 should come to none; the proposal sets no targets for 2 to 5.

## 7. Left open

- **No accuracy figure.** By your decision of 2026-12-29 the work ends without the 30 classes labelled by
  hand (DD-115), so nobody knows how often the tool is right.
- **The bands are not calibrated**, and the real run gives no evidence that a band catches a wrong result.
- **Only D3 was tried with a real model.** The other four frameworks, the second look at weak results and
  the option `--describe` were not.
- The limits in points 2 to 4 of section 4 stay.
- No upload to a real Langfuse was made. Windows and macOS were not tried.
- A new real run waits until you have refactored your model.
- [Issue 1177](https://github.com/meaningfy-ws/skillery/issues/1177): 12 small findings left, with reasons.
- After an accept: the decision on documentation, the archive, the clean-up of the branch.

## 8. Your answer

Reply `accept concept-classification` or `reject concept-classification: <what is wrong>`.

The lead recommends: `accept concept-classification`, as a tool that proposes while a person decides.
Please also say whether to remove the counts and the figures of the real run (section 4, point 1).
