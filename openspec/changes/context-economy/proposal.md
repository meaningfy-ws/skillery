<!-- STATUS 2026-12-16: DEFERRED by owner decision: merged into scenario-runner (its DEC-21,
     DEC-22). Evidence only, no PLAN. Its measurements are that EPIC's reference; the re-measure, the
     lever choice and the omitClaudeMd verification stay here. The logged note below says more. -->

# context-economy: evidence stage

> **DEFERRED 2026-12-16 by owner decision: merged into
> [`scenario-runner`](../scenario-runner/proposal.md)** (its DEC-21 to DEC-29, by recommendation,
> to validate). The owner asked for one main EPIC for the measurement group.
>
> - **Moved there.** The 47,017-token first call is the runner's reference (its DEC-12); the spike
>   read it on 2026-12-15 (`start_tokens` 21,054 in a scratch home, `../scenario-runner/evidence/spike.md`).
> - **Stays here.** The evidence files and `token_anatomy.py`; the requirement in `specs/`; the
>   re-measure "in a week" (due about 2026-12-21) and the choice of which lever becomes an EPIC.
> - **Corrected while merging.** "Next" says the `omitClaudeMd` question moved to `agent-contract`.
>   That EPIC (archived 2026-12-15) shipped the key and its lint only: its verification run (task 4.1)
>   was blocked by the spend freeze (X-12) and its adoption on the four read-only agents skipped (its
>   D-19). The verification is a model run under approval and has no owner now; it stays here as a
>   todo, not in the main EPIC (an agent change; R-0022).
> - **What resumes it.** The owner's choice of a lever, or the owner's yes to the `omitClaudeMd`
>   verification; either becomes its own SMALL EPIC that cites these files.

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
