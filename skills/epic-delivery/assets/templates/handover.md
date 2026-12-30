# Hand-over: <change-id>, after <stage>

<!-- Five headings, and "Held until" when needed. Point, never copy: decisions stay in the log.
     Saved as openspec/changes/<change-id>/handover.md, the last commit of the stage's PR. -->

## Done
<Stage n>, PR #<n> (merged by the merge command after this note).
Merged PRs of this EPIC: #<n>, #<n> (the epic-end set lists the files they share).

## Decided since the PLAN
<D-n ids only, or "none"> (evidence/decisions-log.md, Delivery decisions).

## Open
<Only what blocks the next stage, or "none"; after-the-fact checks stay in tasks.md. A next stage that
only waits for another change is no Open line: add a section "Held until" after this one, with one line
"- <other-change-id> archived (DEC-n)" each. This stage merges; the hold ends once that change is archived.>

## Next
<Stage n>, task <n.m>. Read first: <tasks.md §n, design.md D-n, specs/...>.

## Prompt
<On <branch>: Start on the model of <role lead|role planner|run hard-call> (guardrails §5). The prompt that resumes this
EPIC in a fresh session if this one ends, e.g.: Act as the team lead. Deliver stage <n> of openspec/changes/<change-id>
from handover.md.>
