# Start-up probe: invariants after stage 3 (INV-1 to INV-3)

Stage 4 (tasks 4.1 and 4.2) adds the four probe totals, the two differences, M-3 and *Not proven* below.

## INV-1 to INV-3 against `5d3bd8a1` (task 3.22)

Command: a Python script run from the worktree root with the repository's venv (`.venv/bin/python`),
not committed (D-6). It reads every `skills/*/SKILL.md` and `agents/*.md`, takes `git show
5d3bd8a1:<file>` as the base, and checks:

- INV-1: the set of files equals the base's; each `name` and `disable-model-invocation` equals the base's.
- INV-2: each model-invocable skill and each agent has a description of 1 to 250 characters (YAML-parsed),
  and has `Not for` where the base's has it.
- INV-3: each model-invocable skill has a probe in `tests/trigger_probes.yaml`; `vault-planning` has a near-miss.

Output after `make bundles` and `make skill-inventory`:

```
INV-1 file set equal: True 77
INV-2 checked 71 listed descriptions
INV-3 skills 53 with probe 53 with near-miss 37
vault-planning near-miss: True
differences: 0
```

Before the edits the same INV-2 count listed 62 files over 250 characters (44 skills, 18 agents).

Notes:

- 71 listed = 53 model-invocable skills + 18 agents; 6 skills set `disable-model-invocation` and keep their
  descriptions. The 44 skills edited are the ones over 250 characters.
- D-4 says each of the 44 edited skills has a positive and 43 a near-miss. At `5d3bd8a1` 30 of the 44
  have a near-miss; the 14 without are `contract-practice`, `corpus-repository`,
  `infrastructure-operations`, `sales-operations`, `sales-qualification`, `service-reliability`,
  `skill-orchestration`, `spec-stewardship`, `stack-operations`, `systematic-debugging`,
  `test-driven-development`, `vault-planning` (added in 3.9), `vault-resume`,
  `verification-before-completion`. The other 13 were without one at stage 3 (D-7 in
  `decisions-log.md`); the owner approved them and commit `f42c88d8` adds them, in the stage 4 PR.

## Task 4.1: the four probes (2026-12-17)

Commands (D-5; `<P>` is `/tmp/ce-probe-P.json`, outside the repository, every `meaningfy-*` and
`vault-assistant` plugin `false`, connectors key `false`). Each ran once, in one sitting, from its folder:

```
git worktree add --detach /tmp/ce-probe-a 5d3bd8a1     # S-before
git worktree add --detach /tmp/ce-probe-b f42c88d8     # S-after (stage 4 branch head)
claude -p "Reply with the single word ok" --model haiku --output-format json \
  --plugin-dir <folder>/bundles --settings <P>         # S-before in a, S-after in b
cd ~/.orca/bots/skillery-lead
claude -p "Reply with the single word ok" --model haiku --output-format json --setting-sources user   # B-before
claude -p "Reply with the single word ok" --model haiku --output-format json --setting-sources user \
  --settings '{"env":{"ENABLE_CLAUDEAI_MCP_SERVERS":"false"}}'                                         # B-after
```

Total = `input + cache_creation + cache_read`:

| Variant | Total (tokens) |
|---|---|
| S-before | 30,335 |
| S-after | 28,552 |
| B-before | 36,206 |
| B-after | 36,206 |

| Target | Difference | Result |
|---|---|---|
| M-1: S-after at least 2,000 below S-before | 1,783 below | **Missed**, as measured |
| M-2: B-after at least 6,000 below B-before | 0 | **Missed**, as measured |

Error-matrix checks (transcripts in `~/.claude/projects`):

- `--plugin-dir` loaded the bundles in both S runs: `meaningfy-core:rulebook` once in each `skill_listing`;
  both listings have 97 lines. Pass.
- The two S runs differ only in the `skill_listing` (35,594 vs 35,537 characters), `instructions`
  (14,752 vs 9,939) and `session_context` (1,063 vs 1,033, the folder and commit text). Pass.
- B-before holds `mcp_instructions_delta` (901 characters), so connectors were on: M-2 is not skipped.
- B-after also holds `mcp_instructions_delta`, and its attachments equal B-before's byte for byte
  (deferred tools 7,563, agents 11,122). One extra call (the key as a shell variable,
  `ENABLE_CLAUDEAI_MCP_SERVERS=false claude ...`) gave the same 36,206. Five calls of the eight spent.

Reading: the saving is `AGENTS.md` (4.8k characters fewer in `instructions`) plus 57 characters in the
skill listing. Only 57 characters left the listing although 44 descriptions were cut, so most cut text
did not reach it (cause not examined); L-3 shows almost nothing in the skill listing. The agent listing
(5,038 characters in both) holds no Meaningfy agent in these runs, so L-3's agent half is not measured.
In this probe the key did nothing, unlike the −10,448 and −6.4k of 2026-12-14; the cause is not found
(the harness, the `-p` mode or `--setting-sources user` are candidates).

## Task 4.2: the bot's file and M-3

- INV-4: `~/.orca/bots/skillery-lead/.claude/settings.json` still carries
  `env.ENABLE_CLAUDEAI_MCP_SERVERS = "false"`; with that key removed it equals
  `settings.json.bak-20261217-ce` as JSON. Holds.
- M-3 (`python3 -I token_anatomy.py 2026-12-17 rows.json`; bot main sessions whose first call is on
  2026-12-18 or later): **n = 0**, no median. Provisional under n = 10. Today's 65 bot main sessions
  (2026-12-17) are before the counting day and are not counted. Re-run
  `token_anatomy.py` after 2026-12-18 and record the median.

## Not proven

- M-2: that the connectors key lowers the bot's start-up. The probe shows 0 and does not isolate why; the
  bot's real sessions (M-3) are the test, and none exist yet.
- L-3's agent half: no Meaningfy agent reached the agent listing in the S runs.
- Tokens per character: one run per variant, Haiku, cache state differs (the totals are cache-agnostic).
- A cut description still fires: no paid trigger eval (RISK-1).
- `session_context` differs by 30 characters between the S runs; its content was not compared.

