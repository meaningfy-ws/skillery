> Derives from: `context-economy` ([`proposal.md`](proposal.md)), evidence only, no PLAN. Deferred
> 2026-12-16 (merged into `scenario-runner`); this file holds only the open todos (R-0012).

## Open todos

- [ ] T-1 Re-measure the token anatomy against the 2026-12-14 baseline with `evidence/token_anatomy.py` (no model spend; due about 2026-12-21).
- [ ] T-2 The owner chooses which lever, if any, becomes an EPIC (session length and compact window in `project-setup`'s templates; what subagents inherit; start-up load).
- [ ] T-3 The `omitClaudeMd` verification on a shipped agent (`agent-contract` task 4.1, skipped under X-12, its D-19): two runs of one prompt on `plan-attacker`, with and without the key; needs the owner's yes to the spend; on a pass, the four read-only agents set the key in a SMALL EPIC.
- [ ] T-4 Not proven yet (proposal): a path-scoped rule's cost once loaded; whether the 100,000 compact window lowers the compaction share.
