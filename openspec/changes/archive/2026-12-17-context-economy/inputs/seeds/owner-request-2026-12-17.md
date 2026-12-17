# Seed: owner request, 2026-12-17 (verbatim, secondary)

Goal: one EPIC that lowers the tokens every session pays at start-up, measured before and after.
It merges two roadmap rows: `context-economy` becomes the main EPIC and `core-lean` is folded into it.
Record the merge as a DEC. Development is otherwise halted, and this is the only EPIC being shaped.

Facts to start from (check them, do not trust them):
- openspec/changes/context-economy/proposal.md: an evidence stage with no PLAN. Open items: T-1, re-measure
  with evidence/token_anatomy.py against the 2026-12-14 baseline (no model spend); T-2, choose the
  lever; T-3, the omitClaudeMd check (paid, needs my yes); T-4, two unproven claims. The settings I
  applied are listed in evidence/decisions-log.md.
- core-lean (roadmap row in openspec/roadmap.yaml): smaller `guardrails` and `test-strategy`, and
  where `technical-writing` belongs (CO-5, CO-6). Sources:
  openspec/changes/archive/2026-12-15-economy-rules/inputs/seeds/audit-findings-2026-12-14.md (F-9, CO-5, CO-6).
- Sizes on develop, 2026-12-17: skills/guardrails/SKILL.md 15.9 KB, skills/test-strategy/SKILL.md 10.8 KB
  plus references/ 94.5 KB (inventory.md 49 KB); the lean body target is 6 KB.

Scope, YAGNI (hard rule):
- Only what is necessary and sufficient to cut the start-up load and prove the cut.
- No new skill, agent, mod, check or workflow.
- No other skill is touched unless the measurement shows it is in the start-up load.
- Appetite at most MEDIUM. If it does not fit, cut scope; do not grow the appetite.
- T-1 runs first and sets the baseline. T-3 is out unless I say yes to the spend.

Done when: the EPIC and its PLAN are in openspec/changes/context-economy/, the clarity gate is at 9/10
or above, the roadmap row core-lean is removed and `make roadmap` has been run, `make validate` is
green, and a PR is open.

## The folded row, as it stood on develop at 5d3bd8a1

```yaml
- id: core-lean
  summary: Smaller `guardrails` and `test-strategy`; the place of `technical-writing` (CO-5, CO-6).
  starts_after: [skill-types]
  appetite: MEDIUM
```

Its findings, quoted from `archive/2026-12-15-economy-rules/inputs/seeds/audit-findings-2026-12-14.md`:

- F-9: Size: 36 skills over the 6 KB lean body target, 5 exempt from the 24 KB budget. Largest:
  `epic-planning` 14.8 KB, `guardrails` 15.0, `epic-delivery` 14.6 with 41.8 KB of references,
  `sales-pipeline-custody` 13.5, `vault-conventions` 13.2; `test-strategy` has 86.5 KB of references.
- CO-5 Partial: Core SKILL bodies total about 106 KB; `guardrails` 15.0 KB, `test-strategy` 9.8 KB
  plus 86.5 KB of references (`inventory.md` alone 49 KB).
- CO-6 Partial: `technical-writing` owns the documentation methodology inside core; justify it as
  cross-cutting or move it.
