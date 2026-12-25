# Seed: the owner's decision to split own-code-repository-tools

Secondary input, kept as evidence. The owner's decision of 2026-12-25, as the coordinator relayed it
to the planner of this EPIC, verbatim:

> The owner's decision, 2026-12-25, after a blind review of the four own-code EPICs
> (/var/tmp/own-code-epics-review.md; read sections 3, 5, 6 and 7): own-code-repository-tools held
> three outcomes that share no file, and is split with all three outcomes kept:
> - own-code-repository-tools keeps the cleaning of tools/ and builds the type check for tools/ only
>   (its planner re-shapes it now, beside you);
> - own-code-tests: the 135 existing test files leave the Ruff list (stages 7 and 8 of the old PLAN);
> - own-code-scenario-count: the feature scenarios are counted and sorted into code scenarios and
>   agent scenarios, then the BDD decision goes to the owner (stage 9 of the old PLAN; decision
>   DEC-7, option C, of own-code-gate).

The coordinator's rules for the shape, verbatim:

> - Problem first (rule P-0019), the senior-developer questions (P-0020, with the Extends and Reuses
>   lines), YAGNI: the smallest shape that reaches your one outcome; an honest appetite for the task
>   count. Nothing about types in your EPIC.
> - Starts after: name the EPIC yours starts after, archived, or none, as the method says (EPICs
>   depend on EPICs, never on stages). The review says what the files require.
> - Only what the old material leaves undecided for your outcome goes to the owner.
> - PLAN: design.md and tasks.md [...] The first delivery task confirms your assumptions about
>   own-code-gate against what is delivered and stops if one fails.
> - Do not decide the closing round: write it to inputs/closing-round.md with options and your
>   recommendation.

The review is `own-code-epics-review.md` beside this file. The old PLAN and its answered rounds are
read from commit 076e2187 (`openspec/changes/own-code-repository-tools/`), not copied.
