# context-economy: evidence stage

**Parked:** 2026-12-16. Merged into [`scenario-runner`](../archive/2026-12-17-scenario-runner/proposal.md) by the owner (`scenario-runner` DEC-21 to DEC-29). Resumes when the owner chooses a lever or says yes to the `omitClaudeMd` verification, each as its own SMALL EPIC. What moved and what stays: `evidence/decisions-log.md`.

**Parents:** none
**Starts after:** none

## Why

Token use across sessions was measured for 10–14 Dec 2026: about 301M input-equivalent tokens in
five days. Main threads carried 77 %, and Opus main threads 75 %. Re-reading the growing context
cost about 43 % and re-reading the fixed start-up prefix about 21 %. The median session starts at
about 51k tokens before the first prompt.

## Appetite

None: an evidence stage, with no PLAN. Its measurements are the first baseline of `scenario-runner`
(roadmap: [`docs/development/roadmap.md`](../../../docs/development/roadmap.md)).

## Open

- [ ] T-1 Re-measure the token anatomy against the 2026-12-14 baseline with
  `evidence/token_anatomy.py` (no model spend; due about 2026-12-21).
- [ ] T-2 The owner chooses which lever, if any, becomes an EPIC (session length and compact window
  in `project-setup`'s templates; what subagents inherit; start-up load).
- [ ] T-3 The `omitClaudeMd` verification on a shipped agent (`agent-contract` task 4.1, skipped
  under X-12, `agent-contract` D-19): two runs of one prompt on `plan-attacker`, with and without
  the key; needs the owner's yes to the spend; on a pass, the four read-only agents set the key in
  a SMALL EPIC.
- [ ] T-4 Not proven yet: a path-scoped rule's cost once loaded; whether the 100,000 compact window
  lowers the compaction share.

## Not in this stage

- No skill, agent or rule changes.
- Out of scope until the owner answers: the global instruction file, connector settings,
  `project-setup` templates, agent frontmatter.

---

## What Changes

- `inputs/seed.md`: the question set (Q1–Q4) and the recommendations.
- `evidence/token-anatomy-2026-12-14.md`: the measured anatomy, plus experiment 4
  (`omitClaudeMd` on an inline subagent saves about 11.3k tokens at start).
- `evidence/token_anatomy.py`: the script that produced the figures.
- `evidence/start-up-levers-2026-12-14.md`: start-up cost per lever, 67.1k → 46.4k (-31 %):
  connectors off -10.4k, plugins off -3.0k, no always-loaded instruction block -7.3k, and a
  path-scoped rule costs nothing at start.
- `evidence/cold-rewrites-2026-12-14.md`: the cold cache re-writes, idle gaps about 47 %,
  compaction about 30 %, new content about 22 %.
- Not proven: `omitClaudeMd` on shipped agents; a path-scoped rule's cost once loaded; whether the
  compact window of 100000 lowers the compaction share.

## Impact

None on the catalogue. The owner's applied settings and their method:
[`docs/environment/token-setup.md`](../../../docs/environment/token-setup.md); the record is
`evidence/decisions-log.md`.
