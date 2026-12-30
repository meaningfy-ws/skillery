# Clarity gate checklist

The full gate for an EPIC or a PLAN (`design.md` and `tasks.md`). Tick 14 items, score 6 criteria, read the score.

## The Clarity Gate

### Foundation (7)

1. **Actionable**: every section dictates an implementation detail; no "fast" or "scalable".
2. **Current**: nothing outdated, no superseded decision still listed.
3. **Single source**: each decision is written once.
4. **Decision, not wish**: no "might", "ideally", "eventually".
5. **Prompt-ready**: every section fits an agent's brief.
6. **No future state**: the text describes the current decision only.
7. **No fluff, and readable**: the independent reader can say what each decision solves and chooses and what each task does without guessing. Quote each sentence you had to read twice.

### Document architecture (7)

8. **Type identified**: each document is strategic (EPIC), implementation (PLAN) or reference.
9. **Traps placed**: what not to do sits in its decision or its task's *Keep* line, in the PLAN only.
10. **Test cases placed**: in the PLAN and the scenarios only; the EPIC points to them; a manual check not written as a `@manual` Gherkin feature is a gap. Each `## Invariants` row addresses all six write-path kinds (create, update, replace, delete, bulk or import, internal) and names a test per path; a path that cannot break it is written `none`, with no reason. Each row also names its *Kind* (`state` or `history`) and its *Home*; a row without both fails the same way. A row that does not, or one still proposed, fails the gate whatever its score, and no accepted-gap `DEC-` waives it.
11. **Error handling placed**: the error matrix is in the PLAN only; the EPIC points to it.
12. **References**: every reference names a file or a defined id, never "see elsewhere" or a slug anchor; a task in `tasks.md` citing no `D-n` or `DEC-n` is a gap.
13. **No duplication**: the EPIC points to the PLAN, never copies it.
14. **Necessary**: every section and row traces to a seed, a `DEC-`, a scenario or a failure case; an untraced one is a gap naming it; so is a missing `need:` (`inputs/qa.md`) or `Reuses:` line, or, with a `components.csv`, a touched component or interface (`architecture`, *Rows*) with no row or row writer under *Records touched*.

## Rows by appetite

Each error-matrix row and worked example names this change's risk. No row
count is required; an empty table passes with a one-line reason. The byte budget of
proposal, design and tasks (`assets/change-budgets.json`) is a strong recommendation:
if over it, say why in the decisions log.

The error row says the failure, how it is detected, the response and the fallback.

## Rubric

| Criterion | Weight | 10/10 means |
|-----------|--------|-------------|
| Actionability | 0.25 | every section has a specific implementation consequence |
| Specificity | 0.20 | every number and threshold is explicit; no "etc" |
| Consistency | 0.15 | one source of truth; no duplicates across documents |
| Structure | 0.15 | tables over prose; a predictable format |
| Disambiguation | 0.15 | traps and edge cases are explicit; roles, states and cases are mutually exclusive and complete |
| Reference clarity | 0.10 | every reference resolves to a file or a defined id |

Score = the weighted sum.

## Reading the score

| Score | Reading | Action |
|-------|---------|--------|
| 9 or more | pass, unless item 10's invariants clause fails | proceed |
| 8.8 to under 9 | the owner may accept it, except a failed invariants clause of item 10; the gate never does | record the owner's word |
| 7 to under 8.8 | 3 to 5 ambiguities | revise, then check each listed gap |
| under 7 | not ready | return to the PLAN, then the same |

## Failure recovery

| Weak criterion | Fix |
|----------------|-----|
| Actionability | add the implementation consequence |
| Specificity | replace "handle", "fast", "etc" with a number or an action |
| Consistency | keep one source, point to it elsewhere |
| Structure | turn prose into a table |
| Disambiguation or reference clarity | add the missing rows; give vague references a file or an id |
