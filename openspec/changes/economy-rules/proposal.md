<!-- STATUS 2026-12-15: SLICED, not shaped. Created in the initiative slicing session for the token
     economy (roadmap: docs/development/roadmap.md). Shape it in a fresh session (epic-planning,
     steps 1-5) from the questions under "Open for shaping"; the PLAN follows in its own session. -->

# EPIC: economy-rules — the token-economy rules get their owners

**Starts after:** none

Coordinates with `evidence-scope` (gated, open), which adds a rule and touches `test-strategy` and
`guardrails` neighbours: both start, the second to land rebases.

Golden-thread parents: the Skillery token economy handbook and the audit findings of 2026-12-14
(`inputs/seeds/`), the re-check of that audit at `820f3c6f`/`ec3fab29`
([`inputs/reaudit-2026-12-15.md`](inputs/reaudit-2026-12-15.md)), and the archived EPICs
`stage-sessions` and `lead-economy`. The initiative's slicing record, with the owner's four decisions,
is [`inputs/slicing-qa.md`](inputs/slicing-qa.md).

## Appetite

**MEDIUM** (provisional; settled at shaping). One new capability, the economy rules and their
requirement ids, with a doc that narrates them and light touches to `guardrails` and the development
method. No skill migrates to the new rules here; later EPICs do that.

## Why

The handbook states the rules that keep the method cheap (the meta principle, R1, R2, the four skill
types, the SK/BU/CO/SY/C/LI requirements), but they live only in a document outside the repository. No skill owns them, no lint can cite them, and the next seven EPICs of the initiative
each need to cite an id. The single-source rule (`AGENTS.md`) forbids putting them in a doc.

## Solution outline

Outcome: every rule of the handbook has one owner in the catalogue, and every requirement has an id
a check can cite.

1. **Rules to `guardrails`.** The meta principle and its four rules, R1 (decide by recommendation,
   escalate only what cannot be undone) and R2 (every activity has a proponent and an opponent) land
   in `guardrails`; the three adversarial-reader conflicts with R1 (F-11) are resolved.
2. **Requirement ids in one data file in core.** SK, BU, CO, SY, C and LI requirements, and the four
   skill types with their definitions, in one machine-readable file that the lint and the docs cite.
3. **The handbook as a doc.** `docs/development/token-economy.md` keeps the why, the target shape,
   the mechanics and the reasoning, and points to the owners instead of restating them (owner
   decision, Q-2 of the slicing record).
4. **Skillery adopts it for itself.** The development method (`docs/development/README.md`, the
   Definition of Done) states the iteration contract (one session, one goal) and that a skill change
   is backed by scenario evidence once `scenario-runner` lands.

## Key decisions

- **DEC-1** The handbook lands as a doc plus rules in their owners, never verbatim (owner, slicing
  Q-2); rejected: the doc as is, which restates rules and drifts.
- **DEC-2** The dated decisions in the handbook (2026-12-14: four skill types, models yes and token
  budgets no, test-driven skill development, skills first and bots second, R1, R2) are owner
  decisions and are recorded here as given, not re-asked.

## Rabbit-holes

- Rewriting `guardrails` while adding to it: its size is `core-lean`'s, a later EPIC.
- Defining the workflow or agent schema here: that is `workflow-contract` and `agent-contract`; this
  EPIC only gives them the ids.

## No-gos

- No skill migrated to a type, no workflow field, no lint check (the next EPICs).
- No Orca, scenario or telemetry work.
- No token or money budget in any skill or agent.

## Open for shaping

- Where the requirement data file lives: a core skill's `assets/` (installed with core, readable by
  projects) or the repository root beside `facets.yaml` (Skillery only).
- Whether the four types replace `invocation` and `posture` in `facets.yaml` here or in `skill-types`.
- Which `guardrails` section holds R1 and R2 (§5 four eyes, or a new section), and whether the
  meta principle is a rule or the section's preamble.
- `session-thresholds.json` `idle_reset_minutes` is 60, above the cache lifetime (re-audit 1.2):
  change the number here, or only the §6 wording.
- How the three F-11 conflicts resolve: who confirms the reader's criteria under R1, whether a
  scheduled run keeps the reader, one role per piece or several.

---

## What Changes

- `guardrails` `SKILL.md` and `references/adversarial-reader.md`: meta principle, R1, R2; F-11.
- A requirements data file in core (location open).
- `docs/development/token-economy.md` (new); `docs/development/README.md` (iteration contract, DoD).

## Capabilities

### New Capabilities

- `economy-rules`: the meta principle, R1, R2, the four skill types and the requirement ids.

### Modified Capabilities

- `subagent-dispatch` (adversarial reader, if F-11 changes its contract).

## Impact

Core bundle (`guardrails`) and Skillery's own docs. Every later EPIC of the initiative cites the ids.
