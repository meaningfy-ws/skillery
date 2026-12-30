# Concept classification through a Y/N decision tree: proposed approach

Status: proposal, 2026-12-29. Nothing here has been built or tested, and the owner has not explicitly
approved the design. It was written without seeing the `feature/concept-classification` branch or its
EPIC. Where it conflicts with what the owner says, the owner's word wins.

## Goal

- Input: thousands of concepts, each a label and a definition.
- Natural-language Y/N questions choose between the branches of an upper-ontology decision tree,
  like the one for DOLCE classes.
- Wanted: the cheapest, easiest solution with the most reliable outcome, covering all alternative
  paths, with some sort of score that can be computed across 6, 10 or 20 questions per concept.

## Approach

1. **The tree lives in code.** The LLM only answers questions. It never picks the final class.
2. **One call per concept answers all questions.** Phrase each conditionally, so it makes sense off
   the main path: "Assuming this happens in time, does it have a natural end point?"
3. **Words, not numbers.** For each question the model gives a one-line reason, then picks from a
   fixed scale. Code maps it to a value. The values are a starting guess, to be tuned:

   | yes | probably yes | unclear | probably no | no |
   |---|---|---|---|---|
   | 0.95 | 0.75 | 0.5 | 0.25 | 0.05 |

   None is 0 or 1, so a single answer cannot wipe out a path.
4. **Run 5 times, average per question.** Shuffle the question order each time.
5. **Score every path in code.** Multiply along the path, using `1 - score` for a "no" branch. With
   binary branches the leaf scores sum to 1, which gives a full ranking of alternatives.
6. **Escalate close calls.** If the gap between the top two is small (say under 0.2), send the concept
   and both paths to a stronger model, then to a person if still unclear.

```python
def leaves(node, score, p=1.0, path=()):
    """score: question id -> average answer, 0..1. Returns every leaf."""
    if node.is_leaf:
        return [(p, node.name, path)]
    y = score[node.id]
    return sorted(
        leaves(node.yes, score, p * y, path + ((node.id, "Y", y),))
        + leaves(node.no, score, p * (1 - y), path + ((node.id, "N", 1 - y),)),
        key=lambda leaf: leaf[0], reverse=True)
```

Illustrative output for "signing of a contract" (invented numbers):

| Rank | Class | Score | Deciding question |
|---|---|---|---|
| 1 | Achievement | 0.72 | |
| 2 | Accomplishment | 0.18 | Is it instantaneous? (0.8 Y) |

Keep the path and the reasons: they show which question a classification hinges on.

## Writing the questions

Use plain language with examples, not ontology jargon:

| Weak | Better |
|---|---|
| Is it a perdurant? | Does it happen or unfold over time, like a meeting? |
| Is it a quality? | Is it a describable feature of something else, like weight or colour? |
| Is it a social object? | Would it stop existing if people stopped recognising it? |

A close call can also mean the concept has several senses: "contract" may be the document, the
agreement or the signing event. Classify each sense separately.

## Cost estimate

10,000 concepts, 20 questions, Anthropic Batch API:

| Step | Cost |
|---|---|
| Claude Haiku 5.5, 5 runs each | ~$16 |
| Claude Opus 5.6 recheck, if 20% are close calls | ~$26 |
| **Total** | **~$42** |

The same 5 runs on Claude Sonnet 5.6 would cost about $325.

Assumed: 2,500 input and 800 output tokens per call. Thinking tokens would be extra. Prices read on
2026-12-29 from https://platform.claude.com/docs/en/about-claude/pricing

## What the score means, and validation

- The score measures how firmly and consistently the model answers, **not** the probability of being
  right. All 5 runs can agree on the same mistake.
- Errors compound: at 95% accuracy per question, with independent errors, 6 questions give about 74%
  correct leaves.
- Classify 100 to 200 concepts by hand first. Measure accuracy per question, and whether low scores
  really flag the wrong answers. Comparing Haiku and Opus on 200 concepts costs about $13.
- If results are poor: reword the weak questions first, then try a stronger model.
- Answers in one call may influence each other. If so, split the questions into separate calls.

## Alternatives considered

- **LLM writes a numeric confidence:** rejected. The owner objected that it is unreliable; it is
  generated text, not a measurement.
- **Jev-style decision models:** they compute a score per option, and small open ones run locally. No
  evidence was found on how they handle abstract concepts, and a computed score still needs
  calibrating. Worth a later comparison on the labelled set.
- **Local open LLM with Yes/No token probabilities:** also gives a computed score. Consider it if
  definitions may not leave the machine.

## Open questions for the owner

1. Is there a hand-classified set already?
2. May the definitions be sent to an external API?
3. Which decision tree exactly, and how many questions does it have?
