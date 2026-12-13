# Catch: shaping (stage 2)

## Sizes

Measured with `_prose_size` in `tools/repo_lint/lint.py` (SKILL.md body without frontmatter, then
bytes of every file under `references/`). Budget 24,576 per skill.

| | SKILL.md body | references total |
|---|---|---|
| before (c3ce11f) | 12,125 | 6,036 |
| after tasks 2.5 and 2.6 | 12,652 | 7,807 |

D-58's 13,012 is the file size with frontmatter; the body is 12,125.

## CK-1 template headings

`skills/project-setup/assets/openspec-schema/meaningfy/templates/design.md`, `## ` headings.

| Before (c3ce11f) | After |
|---|---|
| Context | Context |
| Goals / Non-Goals | Goals / Non-Goals |
| Decisions | Decisions |
| Algorithm / approach | Algorithm / approach |
| | **Invariants** (new) |
| Error matrix | Error matrix |
| Risks / Trade-offs | Risks / Trade-offs |
| Open Questions | Open Questions |

Only `## Invariants` is added, immediately before `## Error matrix`. The error-matrix comment is unchanged (D-49).
`tests/test_bundle_gen.py`: 85 passed in 1.86s.

## Catch

F-shaping-1 (#143) → CHK-149: worked example 1 in `skills/epic-planning/references/invariants.md`; the gate fails the first table and passes the second (IT-10 before/after in `evidence/baseline-shaping.md`).
