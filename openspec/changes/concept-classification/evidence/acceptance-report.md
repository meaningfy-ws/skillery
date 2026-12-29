# Acceptance report: concept-classification

Written on 2026-12-29 for the owner. **Everything that can be proven in this repository passes. How
often the tool is right is not known, and two checks need a person.**

## 1. In short

A modeller needs to know what kind of thing each class of a model is: an object, an event, a role.
The new skill `concept-classification` puts the questions of five published frameworks to each class.
It always names a best category and a *band* (firm, leaning or weak) that says how steady the answers
were. It is on the development branch, in no release yet.

| You asked for | You got | Evidence, and what is not shown |
|---|---|---|
| The tool imported | One skill with five frameworks; the sixth, BFO, has no licence and stays out | The demo ran all five |
| A robust and reliable method | Five answers per class, every path scored in code, doubt shown | The same answers give the same results. **No accuracy figure stands behind "reliable"** |
| Data of past and future experiments, per project | A folder per run beside the model; commands to score and compare; an optional upload to Langfuse, the tracing service | Shown on invented data. No command converts runs of the old tool |
| Fewer classes left for a person | No class without a category | Invented data: 3 of 8 without one in the old method, 0 of 8 in the new. A weak result still needs a person |

## 2. What was done

| Stage | Result | Pull request |
|---|---|---|
| Plan | The plan you approved | [#1175](https://github.com/meaningfy-ws/skillery/pull/1175) |
| 1 | The old method, with the framework D3 (the DOLCE decision diagram) | [#1178](https://github.com/meaningfy-ws/skillery/pull/1178) |
| 2 | The record of a run, scoring, comparison | [#1181](https://github.com/meaningfy-ws/skillery/pull/1181) |
| 3 | The new method: best category, band, runner-up | [#1182](https://github.com/meaningfy-ws/skillery/pull/1182) |
| 4 | UFO/OntoUML, REA, gist and OntoClean | [#1185](https://github.com/meaningfy-ws/skillery/pull/1185) |
| 5 | Real answers through the `claude` command | [#1186](https://github.com/meaningfy-ws/skillery/pull/1186) |
| 6 | The guide for modellers, the upload | [#1187](https://github.com/meaningfy-ws/skillery/pull/1187) |

## 3. How it was done

**Against your handout.** Kept: the tree in code, one call for all questions, five shuffled runs, every
path scored. Changed: no word "unclear", which invites the model to abstain; the band replaces the gap
of 0.2, which means nothing across trees of different depth; runs use your subscription, not the paid
batch service. Not done: one result per sense of a concept, and 100 to 200 concepts classified by hand.

**Against the plan.** All 44 tasks are done. Added after the first real run: the report names the
weakest step, a reply that repeats itself is accepted, and scale values in the wrong order are refused.

## 4. Decisions to vet

You approved the plan and its key decisions. Points 2 to 6 were taken in delivery.

1. **You may want to change this before accepting.** Lines 16 and 17 of `proposal.md` publish counts of a
   private model: its number of classes and the uncertain results per framework, no names. Recommended
   wording: "On the first real model it left most classes undecided under most frameworks." The counts
   are also in `inputs/reliability.md` (lines 9 and 10) and `inputs/seeds/owner-seed.md` (lines 15 and
   16), and they stay in the public git history.
2. **Short paths are favoured** (DD-43): a category one question away can beat one six questions away,
   against the answers; such a result is always weak. Recommended: accept until hand labels can test
   another rule.
3. **Four frameworks cannot say "nothing fits"** (DD-66): all but D3 always name something, and it may
   read leaning or firm. Recommended: accept; the skill warns of it.
4. **Those four are our own derivations**, checked by no expert (DD-56 to DD-59, DD-67, DD-68), so their
   questions may differ from what the authors meant. Recommended: accept, and have an ontologist read
   them before you rely on them.
5. **A run with one repetition can still read firm** (DD-51), though it shows no agreement; the report
   says so. Recommended: accept, and keep the default of five.
6. **`upload` sends at once, without asking** (DD-103): class names, labels and results go to the Langfuse
   server named in the environment, and those variables were set in the shell of this demo. Recommended:
   accept; the skill tells the agent to ask you first.

The rest are routine or were yours: all 117 are in `evidence/decisions-log.md`.

## 5. Demo and assessment

Run on an invented lending library of 8 classes with answers written by hand. No model was called.

| Criterion | Seen | Result |
|---|---|---|
| Every class has a best category with a band in each of the five frameworks | 8 of 8 in each; for OntoClean, a value and a band for each of 4 tags per class | pass |
| None ends on "cannot tell" | Neither "cannot tell" nor "no category" in any result | pass |
| The same recorded answers give the same results | Five runs worked out again, every file identical | pass |
| A gold file (a person's labels; here invented) gives a score table | Written, with the shares right, weak and without category | pass |
| Two runs give one comparison table | Old and new method side by side, with the settings that differ | pass |
| A real run is only announced without consent | "Calls: 8 classes x 1 framework x 5 runs = 40"; "Nothing was asked. Add --yes to start." | pass |
| The upload without its connection variables | Names the three variables, exit code 2, run unchanged | pass |
| The 19 automated scenarios | Each traced to its test; the 16 test files: 714 passed, 0 failed | pass |
| Full check (`make validate`) on each stage | Recorded as green in the six pull requests; not repeated here | pass |
| Full check on this report's commit | The lead runs it before the merge | not run |
| Manual scenario: the modeller is pointed to the classification | The agent's text says to offer it; no session was checked | needs a person |
| Manual scenario, and the proposal's demo: the owner runs the classifier on a model of their choice | Covered in part by the first real run, below | needs a person |
| Demo, second half: in a project with a gold set, a run is compared with the baseline | No project has a gold set | not run |
| Project measure 1: share of classes with no category, to be none | No recorded run in a project | not run |
| Project measures 2 to 5: share weak; share right; whether the wrong ones are among the weak; agreement and calls per class | The same; no targets set | not run |

**The first real run**, made with your approval: 10 classes under D3, 51 calls, 2 min 39 s, and every
class got a category. The band showed how steady the answers were, not whether a definition was clear,
and at least one result was probably wrong. It was a demo on ten classes, and its record was not kept
in the project, so it covers the second manual scenario only in part.

**To check the manual scenarios**, a few minutes each:

1. From the repository root, start `claude --plugin-dir bundles/meaningfy-architecture`. Ask the agent
   `conceptual-modeller` to review and validate `skills/concept-classification/assets/examples/model.yaml`.
   It should offer to classify the classes and name the skill.
2. When your model is refactored, run the last command below on it, without `--out` and with a few
   `--class <name>`. Read the announcement, then add `--yes`. Each class should have a category and a
   band, and the record should be in `classification/runs/` beside the model.

**To try the tool** without a model call, from the repository root:

```
T=$(mktemp -d); F=tests/fixtures/concept_classification
C="uv run skills/concept-classification/scripts/classify.py"
$C run $F/model --framework d3 --answers $F/answers-d3-tree.yaml --out $T/new
$C run $F/model --framework d3 --mode walk --answers $F/answers-d3-walk.yaml --out $T/old
$C score $T/new --gold $F/gold.yaml
$C compare $T/old $T/new --gold $F/gold.yaml --out $T/table.md
$C run $F/model --framework d3 --answerer claude --out $T/real
```

Read `$T/new/report.md` and `$T/table.md`. The shares "right" rest on invented labels and mean nothing.

## 6. Measurements

None in a project yet. The proposal sets no targets for measures 2 to 5: a project fixes them after its
first baseline run.

## 7. Left open

- **No accuracy figure.** By your decision of 2026-12-29 the work ends without the 30 classes labelled by
  hand (DD-115), so nobody knows how often the tool is right.
- **The bands are not calibrated.** Their limits are starting guesses.
- The limits in points 2 to 4 of section 4 stay.
- No upload to a real Langfuse was made. Windows and macOS were not tried.
- A new real run waits until you have finished refactoring your model.
- [Issue 1177](https://github.com/meaningfy-ws/skillery/issues/1177) lists 12 small review findings left as
  they are, each with its reason, and one idea not built: recording what a run cost.
- After an accept: the decision on documentation, the archive, the clean-up of the branch.

## 8. Your answer

Reply `accept concept-classification` or `reject concept-classification: <what is wrong>`.

The lead recommends: `accept concept-classification`, as a tool that proposes while a person decides.
Please say in the same reply whether to remove the counts (section 4, point 1).
