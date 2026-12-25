# Clarity gate checklist

The full gate for an EPIC or a PLAN (`design.md` and `tasks.md`). Tick 14 items, score 6 criteria, read the score.

## The Clarity Gate

### Foundation (7)

1. **Actionable**: every section dictates an implementation detail; no "fast" or "scalable".
2. **Current**: nothing outdated, no superseded decision still listed.
3. **Single source**: each decision is written once.
4. **Decision, not wish**: no "might", "ideally", "eventually".
5. **Prompt-ready**: every section is fit to put in an agent's brief.
6. **No future state**: the text describes the current decision only.
7. **No fluff, and readable**: the independent reader can say what each decision chooses and what each task does without guessing. Quote each sentence that had to be read twice.

### Document architecture (7)

8. **Type identified**: each document is strategic (EPIC), implementation (PLAN) or reference.
9. **Anti-patterns placed**: in the PLAN only; the EPIC points to them.
10. **Test cases placed**: in the PLAN and the scenarios only; the EPIC points to them; a manual check not written as a `@manual` Gherkin feature is a gap. Each `## Invariants` row addresses all six write-path kinds (create, update, replace, delete, bulk or import, internal) and names a test per path; a path that cannot break the invariant is written `none`, with no reason. Each row also names its *Kind* (`state` or `history`) and its *Home*; a row without both fails the same way. A row that does not, or one still proposed, fails the gate whatever its score, and no accepted-gap `DEC-` waives it.
11. **Error handling placed**: the error matrix is in the PLAN only; the EPIC points to it.
12. **References**: every reference names a file or a defined id, never "see elsewhere" and never a slug anchor; a task in `tasks.md` citing no `D-n` or `DEC-n` is a gap.
13. **No duplication**: the EPIC points to the PLAN, it does not copy it.
14. **Necessary**: every section and row traces to a seed, a `DEC-`, a scenario or a failure case; an untraced one is a gap naming it.

## Rows by appetite

Each anti-pattern row, error-matrix row and worked example names this change's risk. No row
count is required; an empty table passes with a one-line reason. The byte budgets of
the change (proposal, design and tasks together) are in `assets/change-budgets.json`; `make lint`
fails a change that exceeds its budget by more than 20%.

The anti-pattern row says what not to do, what to do instead and why. The error row says the
failure, how it is detected, the response and the fallback.

## Rubric

| Criterion | Weight | 10/10 means |
|-----------|--------|-------------|
| Actionability | 0.25 | every section has a specific implementation consequence |
| Specificity | 0.20 | every number and threshold is explicit; no "etc" |
| Consistency | 0.15 | one source of truth; no duplicates across documents |
| Structure | 0.15 | tables over prose; a predictable format |
| Disambiguation | 0.15 | anti-patterns and edge cases are explicit; roles, states and cases are mutually exclusive and complete |
| Reference clarity | 0.10 | every reference resolves to a file or a defined id |

Score = the weighted sum, out of 10.

## Reading the score

| Score | Reading | Action |
|-------|---------|--------|
| 9 or more | pass, unless item 10's invariants clause fails | proceed |
| 8.8 to under 9 | the owner may accept a score from 8.8 as good enough, except a failed invariants clause of item 10; the gate never does on its own | record the owner's word |
| 7 to under 8.8 | 3 to 5 ambiguities | revise, then check each listed gap |
| under 7 | not ready | return to the PLAN, then the same |

## Failure recovery

| Weak criterion | Fix |
|----------------|-----|
| Actionability | add the implementation consequence to each section |
| Specificity | replace "handle", "fast", "etc" with a number or an action |
| Consistency | keep one source, point to it elsewhere |
| Structure | turn prose into a table |
| Disambiguation or reference clarity | add the missing rows; replace vague references with a file or an id |
