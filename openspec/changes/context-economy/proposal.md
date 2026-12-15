# context-economy: evidence stage

## Why

Token use across sessions was measured for 10–14 Dec 2026: about 301M input-equivalent tokens in
five days. Main threads carried 77 %, and Opus main threads 75 %. Re-reading the growing context
cost about 43 % and re-reading the fixed start-up prefix about 21 %. The median session starts at
about 51k tokens before the first prompt.

## What this stage holds

- `inputs/seed.md`: the question set (Q1–Q4) and the recommendations.
- `evidence/token-anatomy-2026-12-14.md`: the measured anatomy, plus experiment 4
  (`omitClaudeMd` on an inline subagent saves about 11.3k tokens at start).
- `evidence/token_anatomy.py`: the script that produced the figures.
- `evidence/start-up-levers-2026-12-14.md`: start-up cost per lever, 67.1k → 46.4k (-31 %):
  connectors off -10.4k, plugins off -3.0k, no always-loaded instruction block -7.3k, and a
  path-scoped rule costs nothing at start.

## Not in this stage

No skill, agent or rule changes. Not proven: `omitClaudeMd` on shipped agents; a path-scoped rule's
cost once loaded; whether the compact window of 100000 lowers the compaction share. The cold cache
re-writes are diagnosed in `evidence/cold-rewrites-2026-12-14.md`: idle gaps about 47 %,
compaction about 30 %, new content about 22 %.
Out of scope until the owner answers: the global instruction file, connector settings,
`project-setup` templates, agent frontmatter.

## Applied by the owner, 14 Dec 2026

- Compact window 250000 → 100000; session model `sonnet`.
- Global `CLAUDE.md` 1,749 → 362 words, with commit and spine rules in a path-scoped rule. First call
  56,291 → 53,062 tokens (−5.7 %). The scoped rule loads on touching an `openspec/` file.
- Connectors off in the project-local settings: first call 53,062 → 47,017 tokens (−6,045, −11.4 %).
- `omitClaudeMd` on a scratch plugin subagent: first call 9,506 → 3,651 tokens (−5,855). One run each.
- Setup and measurement method: [`docs/environment/token-setup.md`](../../../docs/environment/token-setup.md).

## Next

Open: which skillery agents get `omitClaudeMd` (an agent change: failure case, Gherkin scenario,
`make bundles`), decided per agent. Moved on 2026-12-15 to the EPIC `agent-contract`; this
change's measurements are the first baseline of `scenario-runner` (roadmap:
[`docs/development/roadmap.md`](../../../docs/development/roadmap.md)).
Re-measure in a week against the baseline; then decide which lever becomes an EPIC.
