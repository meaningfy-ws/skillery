# Plan shapes

The skeletons of the shaped files. Shaped files hold what is true now; history goes to the log.

## Skeletons

- **Work shape** (`proposal.md`): `## Why` first, then `## Appetite`, so the bet can be judged from
  the first 15 lines; parents on one line (`Parents: <ids>`); then key decisions, rabbit-holes and
  no-gos. `## What Changes` and `## Impact` are pointer lists, because OpenSpec requires both
  headings.
- **DEC** (`**DEC-n** <decision>. Because: <reason>. So: <what the builder does>.`): add `Not:
  <alternative>` only when a reviewer would propose it, and its cost.
- **D-n** (`design.md`): `### D-n <title>`, then the decision, because, so. An invariant's write
  path that cannot break it is `none`.
- **Task**: `- [ ] n.m <verb phrase> · D-n · DEC-n · small <lines>`, then `Files:` (at most 3),
  `Steps:` (test first), `Keep:` (what must not change) and `Done when:`. Cite short ids, never a
  slug anchor.
- **Log line** (`evidence/decisions-log.md`, under `## Shaping and planning` or
  `## Delivery decisions`): `<date> · <id> · <what changed> · <why>`; a delivery `D-n` ends with its
  undo.
- **Another change's id**: its name in backticks, then the id (`` `orca-binding` DEC-9 ``).
- **Parked EPIC**: keep `proposal.md`, `inputs/`, `evidence/` and `specs/`; delete `design.md` and
  `tasks.md`; write under the title `**Parked:** <date>. Resumes when <condition>.`; the rest of a
  deferral note goes to the log. Re-derive the PLAN on resume; git keeps the gated one.

## Four writing rules

1. Define a coined term at its first use.
2. State a rule positively and name the exception.
3. Put three or more parallel items in a list or a table.
4. Order every entry problem, decision, consequence.

Other writing rules: `technical-writing`, `writing-antipatterns`.
