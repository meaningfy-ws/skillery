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

## Not in this stage

No skill, agent or rule changes. Not proven: `omitClaudeMd` on plugin agents; the start-up lever
runs (plugins per project, connectors off, path-scoped rule); the cause of the cold cache re-writes.
Out of scope until the owner answers: the global instruction file, connector settings,
`project-setup` templates, agent frontmatter.

## Next

Re-measure in a week against the baseline; then decide which lever becomes an EPIC.
