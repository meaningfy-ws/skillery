# Plan shapes

The skeletons of the shaped files. Shaped files hold what is true now; history goes to the log.

## Skeletons

- **Work shape** (`proposal.md`): `## Why` then `## Appetite` first, so the bet can be judged from
  the first 15 lines; parents on one line (`Parents: <ids>`). `## What Changes` and `## Impact` are
  pointer lists, because OpenSpec requires both.
- **DEC** (`**DEC-n** <decision>. Because: <reason>. So: <what the builder does>.`): add `Not:
  <alternative>` only when a reviewer would propose it, and its cost.
- **D-n** (`design.md`): `### D-n <title>`, then the decision, because, so. An invariant's write
  path that cannot break it is `none`.
- **Task**: `- [ ] n.m <verb phrase> · D-n · DEC-n · small <lines>`, then `Files:` (at most 3),
  `Steps:` (test first; numbered when there is more than one, each starting with a verb), `Keep:`
  (what must not change) and `Done when:`. Cite short ids, never a slug anchor.
- **Log line** (`evidence/decisions-log.md`, under `## Shaping and planning` or
  `## Delivery decisions`): `<date> · <id> · <what changed> · <why>`; a delivery `D-n` ends with its
  undo.
- **Another change's id**: its name in backticks, then the id (`` `orca-binding` DEC-9 ``).
- **Parked EPIC**: keep `proposal.md`, `inputs/`, `evidence/` and `specs/`; delete `design.md` and
  `tasks.md`; write under the title `**Parked:** <date>. Resumes when <condition>.`; the rest of a
  deferral note goes to the log. Re-derive the PLAN on resume; git keeps the gated one.

## Kinds

| Kind | The PLAN states going in | Done when | Runs it |
|---|---|---|---|
| `architecture` | `architecture`, *The architecture shape* | `architecture`, *The architecture shape* | `system-architect` |
| `modelling` | `conceptual-modelling`, *The modelling shape* | `conceptual-modelling`, *The modelling shape* | `conceptual-modeller` |
| `development` | the use case ids and scenarios, the model version and contracts used, the invariants and the error matrix | the gates pass, each scenario traces to a test, the acceptance demo is accepted | `epic-planner`, then the delivery team |
| `general` | what it reads, under *Records touched*, or none | the check the author writes under *Demo*, one someone can run or observe | the agent whose activity fits, or the main session |

One kind per shape: work that needs a decision, a model change and code is three shapes linked by `Starts after:`.

## Five writing rules

1. Define a coined term at its first use.
2. State a rule positively and name the exception.
3. Put three or more parallel items in a list or a table. State the choice alone in the first sentence.
   Put three or more reasons, criteria or cases in a list under it.
4. Order every entry problem, decision, consequence.
5. Name the thing. Shorten a folder path if you must, never a single file. Beside a test or probe id,
   say what it proves.

Other writing rules: `technical-writing`, `writing-antipatterns`.
