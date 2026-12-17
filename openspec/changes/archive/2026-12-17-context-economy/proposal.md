# EPIC: context-economy, a smaller start-up load, measured before and after

**Parents:** `delivery-economy` DEC-19, `lead-economy` (archived); `economy-rules` audit F-9, CO-5, CO-6 (through `core-lean`, DEC-1)
**Starts after:** none

## Why

Every call re-sends the start-up prefix, so each token in it is paid on every call of every session.
T-1 re-measured it on 2026-12-17 from transcripts, without model spend: bot sessions start at a
median of 64.5k tokens, interactive skillery sessions at 34.9k, and skillery subagents at 17.2k
(`evidence/token-anatomy-2026-12-17.md`). The owner's settings of 2026-12-14 cut the interactive
start from 50.1k. The bot never got those settings: claude.ai connectors put about 47k characters in
its start-up, and no bot session has used them. The catalogue's own share is `AGENTS.md` (9.7k
characters, also in every subagent) and descriptions longer than they need to be.

## Appetite

MEDIUM: three levers, each a settings line or a wording cut in existing files, plus one measured
before-and-after pair. No new capability.

## Solution outline

Three cuts: the bot's connectors off (DEC-3), `AGENTS.md` shortened (DEC-4), descriptions at 250
characters (DEC-5). Same-day paid probes measure them; transcripts confirm the bot's figure (DEC-7).

## Key decisions

- **DEC-1** `core-lean` is folded into this EPIC and its roadmap row removed; `context-economy` is
  the one EPIC. Because: the owner asked for one EPIC for the start-up load. So: the row goes, and
  F-9, CO-5 and CO-6 are answered by DEC-6.
- **DEC-2** The baseline is T-1: bot main 64.5k, skillery main 34.9k, skillery subagent 17.2k
  (medians of the first-call total since 2026-12-15). Because: it is the state after the owner's
  settings, from 594 sessions, at no spend. So: every claimed cut cites it or the same-day probe.
- **DEC-3** Connectors off in the bot home: `ENABLE_CLAUDEAI_MCP_SERVERS=false` under `env` in
  `~/.orca/bots/skillery-lead/.claude/settings.json`. Delivery applies it after a dated backup;
  `docs/environment/orca-bot.md` records it. Because: about 47k characters of connector names and
  instructions, no use in 279 bot transcripts, owner's yes of 2026-12-17. So: one key added, nothing
  else in the file changes; the undo restores the backup.
- **DEC-4** `AGENTS.md` at 5,000 characters or fewer: each mandate and route stays as one line, and
  the explanation moves to the doc the line already links. Because: it loads in every skillery
  session and every subagent (9.7k characters). So: no new doc file; the GitNexus block stays as is.
- **DEC-5** Every listed skill's description and every agent's description is at 250 characters or
  fewer: 44 skills and 18 agents today. The 6 procedures (`disable-model-invocation: true`) are left
  alone. Because: the owner chose this lever; procedures are never listed, so cutting them saves
  nothing. So: names, types and the set of skills and agents do not change; the cut keeps the trigger
  phrases and the `Not for` boundary.
- **DEC-6** The bodies of `guardrails` and `test-strategy` (CO-5) and the place of `technical-writing`
  (CO-6) are not in the start-up load: no body loads at start, and since 2026-12-15 neither skill was
  started in any of 204 interactive sessions. Because: the owner's rule touches a skill only when the
  measurement puts it in the start-up load. So: the bodies are not touched; their descriptions fall
  under DEC-5 like any other.
- **DEC-7** The proof is a paid probe: `claude -p "Reply with the single word ok" --model haiku`, one
  first call per variant, four variants, at most eight calls in all. The bot's figure is confirmed from
  transcripts, with the session count stated. Because: owner's yes of 2026-12-17; the probe gives the
  figure at once and the transcripts need sessions. So: the EPIC closes on the probe figures.
- **DEC-8** The `omitClaudeMd` verification (T-3) stays out. Because: the owner gave no yes to its
  spend. So: no agent frontmatter key changes.
- **DEC-9** No check changes: `description_caps` keeps 320 and 200 characters and the sum 19,000.
  Because: no new check, and a lower cap guards a future edit, not this cut. So: regrowth is
  accepted (RISK-2).

## Rabbit-holes

- Installed users see the shorter descriptions only after a release, which the owner approves
  separately. The probe loads the branch's `bundles/` with `--plugin-dir`, so the cut is measured
  without a release.
- Orca's bot prompt (about 45k characters) is Orca's, not the catalogue's. It stays out.
- Whether a cut description still fires is unproven without a paid trigger eval (RISK-1). The owner
  chose the lever knowing this.

## No-gos

- No new skill, agent, mod, check, workflow or doc file.
- No skill body, reference or bundle placement changes (DEC-6).
- No change to the owner's global instruction files, plugins or connector settings outside the bot
  home, or `project-setup`'s templates.
- No `omitClaudeMd` (DEC-8), no release, no trigger eval.

---

## What Changes

- `~/.orca/bots/skillery-lead/.claude/settings.json`: one `env` key (local, outside the repository).
- `docs/environment/orca-bot.md`, `docs/environment/token-setup.md`: the bot's setting and the new figures.
- `AGENTS.md`: cut to 5,000 characters or fewer.
- `skills/*/SKILL.md` (44) and `agents/*.md` (18): the `description` line only; regenerated `bundles/`
  and `docs/skill-inventory.md`.
- `evidence/start-up-probe-<date>.md`: the before-and-after figures.

## Capabilities

### New Capabilities
- `context-economy-evidence`: token-cost claims cite a recorded measurement; a start-up cut ships
  with its before-and-after pair.

### Modified Capabilities

## As delivered

All four stages merged (PRs #676, #677, #678, #681). Not got, with the reason: M-1 missed by 217 tokens
(1,783 against 2,000; only 57 characters left the skill listing), M-2 missed (0 against 6,000; the key
had no effect under the probe's flags, cause not found), M-3 provisional at n = 0. The owner accepted
the misses as measured (`evidence/decisions-log.md`, D-8). The spec delta is true of the code.

## Impact

- Every session that loads a Meaningfy bundle, after the next release; every skillery session and
  subagent; every bot session.
- `openspec/roadmap.yaml`: `core-lean` removed, `context-economy` active.
