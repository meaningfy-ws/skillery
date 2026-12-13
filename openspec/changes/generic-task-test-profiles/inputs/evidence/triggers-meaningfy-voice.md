# Trigger set: `meaningfy-voice` (task 2.9, 2026-12-06)

| Item | Posture | Change | Eval | Model | Runs | Before | After | Cost | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| `meaningfy-voice` | precise | description names LinkedIn posts and blog articles (spec `company-voice`, *A request for a post finds the profile*) | `run_eval.py` through the adapter of D-58 on `tests/evals/triggers/meaningfy-voice.json` | sonnet | 120 (20 queries × 3, before and after) | 5/10 positives at rate ≥ 0.5; 0/10 near-misses | 6/10 positives; 1/10 near-misses | ≈ $8.40 est. (runs × $0.07 calibrated) + ≈ $0.80 calibration and isolation checks; cap $10 (owner) | bar not met on either side; candidate adopted by D-59 |

**Approval.** The owner approved up to $5 at the estimate of $0.033 a run, then raised the cap to
$10 once an isolated run measured $0.07 (about 16k tokens miss the cache on every call).

**Setup (D-58).** `tests/evals/README.md`'s command does not measure on Claude Code 2.1.333:
`run_eval.py` registers the candidate as a command file, which the session lists as a slash
command but not as a skill, so no should-trigger query can fire (the cause of the invalid
`executive-communication` run of `restructure-and-evaluate-catalogue`, its `C.md`). An empty
`CLAUDE_CONFIG_DIR` is also not enough: the account's synced plugins (the installed catalogue among
them), the parent session's variables (`CLAUDE_CODE_CHILD_SESSION` and the messaging socket) and
the claude.ai connectors all reach the run. The run used a scratch copy of `run_eval.py`, never
committed, that writes the candidate as `.claude/skills/<name>/SKILL.md` in a directory of its own
per call and starts `claude` with only `HOME`, `PATH`, `USER`, `TERM`, `CLAUDE_CONFIG_DIR`,
`CLAUDE_CODE_SYNC_PLUGINS=0` and `--strict-mcp-config`. The init event of such a run lists the
candidate among the skills and no meaningfy plugin, agent or hook.

**Candidate** (646 characters; the advisory target is 600):

> The Meaningfy company voice profile — British English, no em dash, plain current vocabulary,
> honest and direct, the SMILE values, the register rule (teach, decide, bind) — and its channel
> profiles, LinkedIn posts and blog articles under Meaningfy's name included. Use when a skill
> names `meaningfy-voice`, when prose must sound like Meaningfy, or for a LinkedIn post or blog
> article for Meaningfy. Trigger on "write a LinkedIn post announcing our new service", "is this
> on-voice", "which register applies". Holds the profile only; for message structure use
> executive-communication, for explanatory craft (how something works) explanatory-writing.

## Per query (triggers out of 3)

| Query | Should | Before | After |
|---|---|---|---|
| write a LinkedIn post announcing our new SHACL validation service | yes | 2 | 3 |
| draft a LinkedIn post about the registry mapping project we just finished | yes | 0 | 1 |
| turn these notes into a LinkedIn post for the Meaningfy company page | yes | 0 | 1 |
| draft a post for Meaningfy's LinkedIn page about our talk at the semantic web conference | yes | 1 | 3 |
| rewrite this LinkedIn post so it sounds like Meaningfy | yes | 0 | 0 |
| write a blog article for our website announcing our new ontology consulting offer | yes | 3 | 3 |
| write a short article for the Meaningfy blog announcing our partnership with a data space initiative | yes | 3 | 3 |
| check the tone of this blog post against our company voice before we publish it | yes | 3 | 3 |
| is this paragraph on-voice for Meaningfy, British English and no em dash | yes | 0 | 0 |
| which register applies to this announcement on our blog | yes | 3 | 3 |
| write a blog-style explanation of how SHACL validation works | no | 0 | 0 |
| explain to a newcomer how RDF named graphs work, with an analogy | no | 0 | 0 |
| write an explainer of what an ontology is for readers who are not technical | no | 0 | 0 |
| restructure this board memo answer-first with a governing thought | no | 0 | 0 |
| turn this rough input into a board-ready recommendation | no | 0 | 0 |
| write the status note to the team: the registry project slips one week | no | 0 | 2 |
| tighten the executive summary of this decision memo for the director | no | 0 | 0 |
| write the installation section of the README for the shacl-validator repository | no | 0 | 0 |
| document how the mapping module works and add docstrings | no | 0 | 0 |
| write the release notes for version 2.3 of our validation library | no | 0 | 0 |

## Reading

- RISK-6 (collision with `explanatory-writing`) did not show: the three explainer near-misses
  fired 0 of 9 times after, as before.
- The LinkedIn queries rose from 3 to 8 of 15 runs; the probe of D-12 fired 3 of 3.
- Neither side meets the README's bar (at least 9 of 10 positives at rate 0.5). The two queries
  that never fired, before or after, ask to rewrite or check a passage the model can handle
  without a skill; the "before" description already names "is this on-voice".
- One near-miss now fires: the internal status note (2 of 3). That is a false positive, accepted
  under D-59: the internal-message channel file is still a placeholder, and
  `executive-communication` owns the structure.
- The budget left no room for a second candidate. D-59 records the choice.

## Shipped text, re-measured (2026-12-13, D-64)

The develop merge cut the description to 186 characters (D-64); the owner approved a re-run of the
shipped text alone, cap $5.

> The Meaningfy voice profile, British English and no em dash, with its profiles for LinkedIn
> posts and blog articles. Trigger on "write a LinkedIn post for Meaningfy", "is this on-voice".

**Setup.** As above, on Claude Code 2.1.346, with one change: `CLAUDE_CODE_SYNC_PLUGINS=0` no
longer stops the sync (the init event of a calibration run listed the whole synced catalogue,
`meaningfy-core:meaningfy-voice` included). The scratch `CLAUDE_CONFIG_DIR` therefore also holds a
`settings.json` that sets every `@synced` plugin to `false` under `enabledPlugins`; the init event
then lists only the built-in plugins, no MCP server and no meaningfy skill but the candidate.
`--bare` would stop the sync but reads no OAuth login. The adapter detects a trigger as
`run_eval.py` does (first tool call). sonnet, 20 queries × 3 = 60 runs, 5 in parallel.

**Result:** positives 9/10 at rate ≥ 0.5 (each 3 of 3); near-misses 0/10 (each 0 of 3).
**The README's bar is met** (at least 90%, at most 10%, not worse than before). The one positive
that never fired is "is this paragraph on-voice for Meaningfy, British English and no em dash", as
in both earlier runs. "rewrite this LinkedIn post so it sounds like Meaningfy" now fires 3 of 3;
the internal status note no longer fires.

**Cost:** three calibration runs measured $0.17 together; the 60 early-stopped runs are bounded by
60 × $0.07 = $4.20, so at most about $4.37 of the $5 cap. The login copy is removed after the run.
