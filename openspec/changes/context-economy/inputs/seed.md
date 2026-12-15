# Seed: context economy

Owner's request, 2026-12-14: investigate token consumption anew; "how to stop context growth
re-read on every call and fixed start-up load re-read on every call". Explore phase; not yet shaped.

**Parents:** `delivery-economy` (archived 2026-12-13; its DEC-19 review-cost record),
`lead-economy` (archived 2026-12-14; the lead's model and the 100k compaction budget). Evidence:
[`../evidence/token-anatomy-2026-12-14.md`](../evidence/token-anatomy-2026-12-14.md).

## Why a new EPIC, not an extension

`delivery-economy` is archived and its levers are wall time and review yield; the review restructure
touches about 5 % of context cost. These levers are context size per call in every session, every
repository and every subagent. No active change (`role-rules`, `evidence-scope`,
`evaluate-catalogue`) owns them.

## Mechanism

Every call re-sends the whole context; the cache makes it cheaper, never free. Context cost is about
calls × context size × model price. Each lever below cuts one factor.

## Levers, ranked by measured share

1. **Session length and the context ceiling, in every repository** (growth re-read about 43 %; the
   eight largest sessions about 40 %; one reached 622k). Candidate homes: `autoCompactWindow`
   (settings, documented, minimum 100k through `CLAUDE_CODE_AUTO_COMPACT_WINDOW`) set by
   `project-setup`'s templates or user settings, so the `lead-economy` budget holds outside skillery;
   guardrails *Session hygiene* already states the habit.
2. **What every subagent inherits** (instruction files about 8k of a 20k start; implementers alone
   13.2 %). Candidate: `omitClaudeMd: true` in the frontmatter of agents whose brief is their whole
   world (implementer, code-reviewer, checker). To verify: that it applies to plugin agents
   (documented for agent files, CLI 2.1.271 and later; installed 2.1.346).
3. **Instruction files every main session loads** (8.4k). Candidates: path-scoped rules
   (`.claude/rules/*.md` with `paths:`) for the parts of AGENTS.md that apply to some paths only
   (GitNexus scope: `tools/`, `tests/`, `scripts/`); the owner's global CLAUDE.md slimmed to routing
   (owner's own file, outside the catalogue).
4. **Plugins and connectors per repository.** Measured with `claude plugin details`: sales about
   1.0k, devops 0.9k, consulting 0.35k, vault-assistant 1.4k always-on tokens; building 2.5k, core
   2.1k. Connectors about 9.5k late in each session. Settings: `enabledPlugins` false in the
   project's `.claude/settings.json`; connectors per project through `/mcp` (stored in
   `~/.claude.json`), per session through `ENABLE_CLAUDEAI_MCP_SERVERS=false`. To verify: that a
   disabled plugin's skills leave the listing.
5. **Rarely used skills out of the listing**: `disable-model-invocation: true` keeps `/name` working and
   removes the description from context. Conflicts with trigger probes for skills meant to fire on
   their own; applies only to command-style skills.
6. **Cold re-writes** (about 8 %; 255 without a gap). Diagnose per call before any rule.
7. **The measure**: `token_anatomy.py` widens DEC-19's record from reviewers to the whole delivery;
   run it before and after, on the same window length.

## Already done alongside (direct PR)

- guardrails *Subagent dispatch*: a spawn's setup cost stated (20k, 39k for `general-purpose`).

## Open questions for shaping

- Q1: ceiling everywhere through `project-setup` templates, through your user settings, or both?
- Q2: `omitClaudeMd` on which agents? (A builder then follows only its brief and the skills it loads.)
- Q3: your global CLAUDE.md: shall I draft a slimmed version for you to edit?
- Q4: appetite: MEDIUM proposed (settings and frontmatter in a few homes, one measure, no new skill).
