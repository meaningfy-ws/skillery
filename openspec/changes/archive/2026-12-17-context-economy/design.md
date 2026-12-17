> Derives from: EPIC `context-economy` (`proposal.md`), DEC-1 to DEC-9.

## Context

Baseline (DEC-2): bot main 64.5k, skillery main 34.9k, skillery subagent 17.2k. The base commit
is `5d3bd8a1` (develop when this PLAN was made): every "before" in this PLAN reads that commit, never
a merge-base, because each stage merges into develop before stage 4.

| Lever | Characters removed, estimated | Reaches |
|---|---|---|
| L-1 bot connectors off (DEC-3) | about 47k | every bot session |
| L-2 `AGENTS.md` cut (DEC-4) | about 4.7k (9,661 → 5,000 or fewer) | every skillery session and subagent |
| L-3 descriptions (DEC-5) | about 4.2k (skills 2.0k, agents 2.2k) | every session loading a Meaningfy bundle, after a release |

Characters are not tokens. The 2026-12-14 listing gave about 3 characters per token, an
assumption here: the probes (D-5) measure tokens.

## Goals / Non-Goals

**Goals** (inputs, baseline, and what may not be used to reach them):

- **M-1** S-after is at least 2,000 tokens below S-before (D-5). Estimate: 8.9k characters, about
  2.9k tokens. Not by: removing, renaming or hiding a skill or agent; a different plugin set, model or
  folder layout between the runs; dropping a mandate from `AGENTS.md`; editing a skill body.
- **M-2** B-after is at least 6,000 tokens below B-before. The same key measured −10,448 (scratch)
  and −6.4k (this repository) on 2026-12-14. Not by: touching Orca's prompt, `SOUL.md` or the bot's
  plugins.
- **M-3** The median first-call total of bot main sessions whose first call is on a day after
  task 1.1's day (the rows file's `day`), with n. Recorded, not gated. Provisional under n = 10.

**Non-Goals:** the proposal's No-gos; a release; any edit outside L-1 to L-3 to improve a figure.

## Decisions

### D-1 The bot setting
Back up `~/.orca/bots/skillery-lead/.claude/settings.json` to `settings.json.bak-<YYYYMMDD>-ce`, then
add `"ENABLE_CLAUDEAI_MCP_SERVERS": "false"` to `env`. Because: DEC-3; its own suffix spares the owner's
`.bak-20261217`. So: valid JSON, and the diff against the backup is that one key (INV-4). Undo: copy the
backup back. Safe to retry.

### D-2 The `AGENTS.md` cut
Each section keeps its mandates (MUST, never, always, every) and its links, one line each, and drops
explanation its linked doc already holds. Text whose explanation is in no linked doc stays. Nothing
moves into a doc. The GitNexus block (from `GitNexus scope in this repo` to the end) stays byte for
byte. Because: DEC-4. So: `wc -c AGENTS.md` ≤ 5,000 and INV-5 holds. If 5,000 needs a mandate dropped,
the builder stops at the smallest size that keeps them all and logs a D-n: the target bends, the
mandates do not.

### D-3 The description cut
In 250 characters or fewer, keep in order: what it does (one clause); at most three quoted trigger
phrases, preferring those its probes in `tests/trigger_probes.yaml` paraphrase; its `Not for … (owner)`
clause, or the sentence naming a neighbour ("The day's plan is vault-daily."). Drop further synonyms,
lists of uses and restated boundaries. British English, no em dash. An agent keeps what
`docs/development/agent-template.md` requires: the persona phrase first, one job, `Use when …`, its
`Not for …`, and `Not for delegation` for a lead or scheduled agent. Because: DEC-5. So: only the
`description:` line changes, its YAML quoting stays valid.

Worked example (`test-strategy`, 299): keep "decide which check answers which question", the
triggers "how do we know this succeeded or failed" and "verification versus validation", and "Not how
to write a test (test-driven-development)"; drop "which checks does this need before I publish it" and
"(code, docs, an offer, a contract)".

### D-4 Trigger probes
The 44 skills keep their probes: each has a positive, 43 a near-miss. Task 3.9 adds a probe for
`vault-planning` with `near_miss_of: vault-daily`. Agents have no probe file. Because: *Proven triggers* in
[`AGENTS.md`](../../../AGENTS.md#skills-and-agents-development-method).

### D-5 The probe
All four runs use `claude -p "Reply with the single word ok" --model haiku --output-format json`, in one
sitting. Total = `input_tokens + cache_creation_input_tokens + cache_read_input_tokens` of `.usage`.

| Variant | Folder | Extra flags |
|---|---|---|
| S-before | `$TMPDIR/ce-probe-a`, a detached worktree at `5d3bd8a1` | `--plugin-dir <folder>/bundles --settings <P>` |
| S-after | `$TMPDIR/ce-probe-b`, a detached worktree at the stage 4 branch head | `--plugin-dir <folder>/bundles --settings <P>` |
| B-before | `~/.orca/bots/skillery-lead` | `--setting-sources user` |
| B-after | `~/.orca/bots/skillery-lead` | `--setting-sources user --settings '{"env":{"ENABLE_CLAUDEAI_MCP_SERVERS":"false"}}'` |

The two S folders have paths of equal length, so the system prompt differs in nothing but the cut.
`<P>` is a settings file outside the repository: every installed `meaningfy-*` and `vault-assistant`
plugin `false` under `enabledPlugins` (ids from `~/.claude/settings.json`), and the connectors key
`false` under `env`. `--setting-sources user` keeps the bot's project hooks from running, so the B pair
measures the key alone; M-3 covers the file. Spend: four Haiku calls, at most eight with re-runs
(DEC-7). So: `evidence/start-up-probe-<date>.md` holds the four totals, both differences, the commands
(paths shortened to `~`) and *Not proven*. The worktrees are removed after.

### D-6 No committed tooling
The INV comparisons and the probes are commands run in a task, quoted in the evidence. No script,
test or check is committed (DEC-9, No-gos).

## Algorithm / approach

L-1, then L-2 (riskiest), then L-3, then the probes: the stages of `tasks.md`.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Hide a skill or drop an agent | Cut wording only | M-1; INV-1 |
| Take "before" from a merge-base | `5d3bd8a1` | After stages 1 to 3 merge, the merge-base already holds the cut |
| Move `AGENTS.md` text to a new doc or a path-scoped rule | Drop what a linked doc holds | DEC-4; a loaded rule's cost is unproven (T-4) |
| Edit more after a missed target | Record the figure; the owner decides | Agents reach the number, not the aim |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | Each skill's `name` and `disable-model-invocation`, and each agent's `name`, equal those at `5d3bd8a1`; no `skills/*/SKILL.md` or `agents/*.md` is added or removed | holds: a shorter description, same name; breaks: the flag flipped, a listed skill vanishes | create: none, no task adds one; update: 3.1 to 3.21; replace: none; delete: none, no task removes one; bulk or import: `make bundles`, `make skill-inventory` in 3.22, generated from the same files; internal: none | one property over all paths: 3.22's command comparing both trees' frontmatter; `tests/test_skill_inventory.py` |
| INV-2 | Each listed skill's and each agent's description has 1 to 250 characters, and has `Not for` where the base's has it | holds: 249 with `Not for`; breaks: 251, or the clause dropped | create: none; update: 3.1 to 3.21; replace: none; delete: none; bulk or import: 3.22, generated copies; internal: none | 3.22's command |
| INV-3 | Each listed skill has a positive and a near-miss probe | holds: after 3.9; breaks: a probe deleted | create: 3.9; update: none, no probe edited; replace: none; delete: none, no task removes one; bulk or import: none; internal: none | 3.22's command |
| INV-4 | The bot's `settings.json` is its backup plus `env.ENABLE_CLAUDEAI_MCP_SERVERS = "false"` | holds: after 1.1; breaks: hooks lost, or Orca rewrites the file without the key | create: none; update: 1.1; replace: none; delete: none; bulk or import: none; internal: Orca rewriting the file | a JSON comparison with the backup in 1.1 and in 4.2 |
| INV-5 | `AGENTS.md` keeps every link of the base file and its GitNexus block byte for byte | holds: a section as one linked line; breaks: a link dropped | create: none; update: 2.1; replace: none; delete: none; bulk or import: none; internal: `npx gitnexus analyze` without `--skip-agents-md` | 2.1's comparison with `git show 5d3bd8a1:AGENTS.md` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| `--plugin-dir` loads no bundle, or a skill twice | The probe transcript's `skill_listing`: no `meaningfy-core:` line, or one twice | Fix `<P>`, re-run once within the cap; still wrong: report, close M-1 on characters, marked unproven |
| The two S runs differ in more than the cut | Their first-turn attachments differ outside `AGENTS.md` and the listings | Re-run the pair once; else report, M-1 unproven |
| B-before already has connectors off | No `mcp_instructions_delta` in its transcript | The user settings carry the key: note it, keep D-1, skip M-2 |
| M-1 or M-2 missed | The difference is below target | Record as measured; no extra edit; the owner decides at the demo |
| `make validate` red after 2.1 | The gate | Restore the sentence the check reads; D-2's stop rule |
| A description edit breaks YAML or a quoting test | `make lint`, `make validate` | Fix the quoting or keep the quoted words |
| Orca drops the key from the bot file | INV-4 in 4.2 | Re-apply D-1, log a D-n; M-3 counts from the re-apply's next day |
| A cut description stops firing | A `skillery-feedback` report after the release | Restore that description in a direct PR (RISK-1) |
| Conflict on `roadmap.yaml` or `CHANGELOG.md` | git | The second branch to land rebases |

## Risks / Trade-offs

- **RISK-1** Cut descriptions fire less. Likely low, impact medium; unproven without a paid trigger eval
  (No-gos). The owner chose the lever knowing this (`inputs/qa.md`). Mitigation: D-3. Accepted.
- **RISK-2** Descriptions grow back (caps stay at 320, DEC-9). Likely medium, impact low. Accepted.
- **RISK-3** Installed users get L-3 only after a release the owner approves. Certain, impact low; the
  probe measures it before. Accepted.
- **RISK-4** Orca rewrites the bot file and drops the key. Likelihood unknown, impact medium (64.5k
  again). INV-4 checks at 4.2. Accepted.
- **RISK-5** The `AGENTS.md` cut drops guidance an agent relied on. Likely low, impact medium.
  Mitigation: D-2 and its stop rule.

## Open Questions

None. T-3 and T-4 are out (DEC-8; `evidence/decisions-log.md`, 2026-12-17).
