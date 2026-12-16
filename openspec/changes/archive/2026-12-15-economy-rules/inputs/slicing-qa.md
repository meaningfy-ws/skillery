# Slicing record: the token-economy initiative (2026-12-15)

Secondary input, never groomed. The initiative-to-backlog session of `epic-planning` ("The shaping
session") over the two seeds in `seeds/` and the re-check `reaudit-2026-12-15.md`.

## Input set

- `seeds/token-economy-handbook-2026-12-14.md`: principles, target shape, requirements, decisions
  dated 2026-12-14.
- `seeds/audit-findings-2026-12-14.md`: the audit at `3d708af`, change list in six groups.
- `reaudit-2026-12-15.md`: groups 1 and 2 mostly done by `stage-sessions`; groups 3 to 6 open.
- Open changes that overlap: `context-economy` (evidence), `evaluate-catalogue` (ungated eval PLAN),
  `evidence-scope` (gated), `commercial-portfolio` (deferred, unrelated).
- Facts that move boundaries: the workflow schema is a TypeScript type in navigator
  (`mods/navigator/lib/workflow.ts`), while CO-2 wants it in core; the lint is one 2,131-line file
  with no requirement ids or JSON output; a Langfuse route exists (`tools/trigger_run.py`).

## Q-1: Which EPICs form the MVP?

- Asked because: 16 EPICs were sliced; the order is fixed by dependencies, the cut is the owner's.
- Answer: EPICs 1 to 7 plus 16, Orca (`economy-rules`, `lint-contract`, `scenario-runner`,
  `skill-types`, `workflow-contract`, `agent-contract`, `dependency-lint`, `orca-binding`).
- Recommended was 1 to 7 (the handbook's "skills first, bots second"); the owner added Orca.

## Q-2: How does the handbook land?

- Asked because: it holds rules, and `AGENTS.md` forbids docs that restate skill rules.
- Answer: a doc for the why and the mechanics, rules in their owners. → `economy-rules` DEC-1

## Q-3: Where does the roadmap live?

- Asked because: `epic-planning` step 6 puts the order in each proposal's `Starts after:`, never in
  a separate plan file.
- Answer: order in the proposals; `docs/development/roadmap.md` is a thin view that lists and links,
  with no decisions of its own.

## Q-4: What happens to `evaluate-catalogue`?

- Asked because: its runner and spend rules overlap the new `scenario-runner`.
- Answer: `scenario-runner` builds the runner and absorbs the spend rules; `evaluate-catalogue` is
  re-shaped as a logged event to run its description batch on that runner, starting after it.

## Decided in the session by recommendation (R-0027)

- Proposals are written only for the eight MVP EPICs, each SLICED, not shaped; the post-MVP EPICs
  stay as rows of the roadmap until their turn, so no proposal goes stale.
- Each EPIC is shaped, then planned, in its own fresh session (`epic-planning`, "after slicing ... the
  reset is mandatory"); PLANs are derived just in time, while the EPIC before is in delivery.
- Re-audit leftovers of groups 1 and 2 are placed: 1.2 → `economy-rules`; 1.4, 2.8, F-4, F-6 →
  `agent-contract`; 2.10 → `workflow-contract`; 2.1 (builders commit) → `orca-binding`; 2.9 →
  `core-lean`; 1.3 doc, 2.6 wording, the CHANGELOG highlight, the leftover `stage-sessions` folder
  and the six trigger probes → direct PRs.
- `context-economy`'s open `omitClaudeMd` question moves to `agent-contract`; its measurements are
  `scenario-runner`'s first baseline.
