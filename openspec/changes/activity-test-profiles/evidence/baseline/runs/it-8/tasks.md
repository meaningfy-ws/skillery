> Derives from: EPIC "Rename a skill's Quick Start heading to Example" (`epic-2.md`, appetite TINY), DEC-1

## 1. Rename the heading (single stage)

- [ ] 1.1 Search the repo for links to `clarity-gate` ending in `#quick-start`; fix each hit to `#example`. Done: the search returns no hit. (`design.md#d-2`)
- [ ] 1.2 In `skills/clarity-gate/SKILL.md`, change `## Quick Start` to `## Example`; leave the body unchanged. Done: the file's diff is one line. (`design.md#d-1`)
- [ ] 1.3 Run `make lint`, `make skill-inventory` and `make validate`. Done: all green, no diff in generated files; a failure on a required `Quick Start` heading goes to the developer as RISK-1. (`design.md#d-3`)
- [ ] 1.4 Put Q-1 to the developer with the recommendation, before the PR. Done: the answer is recorded as a `DEC-` in `design.md`. (`design.md#open-questions`)

## Roadmap

- [ ] 1.1 · [ ] 1.2 · [ ] 1.3 · [ ] 1.4

## Verification

The diff touches one line of `skills/clarity-gate/SKILL.md` (plus any anchor fixes), and `make validate` is green.
