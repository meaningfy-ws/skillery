> Derives from: EPIC "Rename a skill's Quick Start heading to Example" (`evidence/baseline/epic-2.md`, DEC-1)

## 1. Rename the heading (one stage)

- [ ] 1.1 Run the anchor grep; it returns nothing, or the hit goes to the developer before 1.2.
  Layer: docs. Depends on: none. Carries `design.md#decisions` D-1; satisfies G-3.
- [ ] 1.2 In `skills/clarity-gate/SKILL.md`, replace the line `## Quick Start` with `## Example`
  using the edit tool. Layer: skill text. Depends on: 1.1. Carries DEC-1 and `design.md#decisions`
  D-3; satisfies G-1.
- [ ] 1.3 Check the diff: one file, one insertion, one deletion, the pair matching the worked
  example in `design.md#algorithm--approach`; `## Example` appears once and `## Quick Start` zero
  times in the file. Depends on: 1.2. Satisfies G-2.
- [ ] 1.4 Run `make lint`, then `make validate`; both green. Depends on: 1.3.
- [ ] 1.5 Write the PR body naming the template departure (`design.md#risks--trade-offs` RISK-1).
  Depends on: 1.4. Commit and merge are the developer's.

No test is moved or rewritten.

## Roadmap

- [ ] 1.1 · [ ] 1.2 · [ ] 1.3 · [ ] 1.4 · [ ] 1.5

## Verification

The diff check of 1.3 and a green `make validate`.
