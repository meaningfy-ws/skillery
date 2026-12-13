# Baseline (design D-11, D-33)

Pairs of one task each, made once with the base commit (*without*) and once with the head of
stage 2 (*with*). No scores and no tallies (D-33). One observation per pair, **O-5**: the *with*
run's reader raised something that the *without* draft still contains, judged by the owner at the
acceptance demo. Prompts: [`baseline/inputs.md`](baseline/inputs.md). Drafts:
[`baseline/without/`](baseline/without/).

## The pairs of record (task 3.2, isolated, 2026-12-13)

Both sides made on the same day, isolated per D-58 as amended by D-64, Claude Code 2.1.346: `env
-i` with only `HOME`, `PATH`, `USER`, `TERM`, `CLAUDE_CONFIG_DIR` and `CLAUDE_CODE_SYNC_PLUGINS=0`;
`--strict-mcp-config`; the scratch config holds the copied login and a `settings.json` setting the
eight `@synced` plugins to `false`. A calibration run's init event listed one meaningfy plugin, the
one under test, the built-in plugins and no MCP server. Each run: `claude -p "<prompt>" --model
sonnet --output-format stream-json --verbose --permission-mode acceptEdits --strict-mcp-config
--plugin-dir "$P"` plus the per-task flags below, in an empty directory. Plugin assembled as for the
stage-1 runs (three bundles, `cp -rL`, manifest `meaningfy-core` 3.25.0).

- *With*: **e615fce**, the head of stage 2 (PR #442).
- *Without*: **25d56e9** (`develop` with stage 2 merged) with the net diffs of stage 2 (#442) and
  stage 1 (#439) reversed under `skills/`, `agents/` and `bundles/`; one conflict, `guardrails`'
  description, kept at `develop`'s text. The base moved from 495d371 because `proposal-writing`
  changed outside this EPIC since then (ea71fc76, 23570641): RISK-15, D-32. So both sides share
  every change of `develop` but this EPIC's.

Per-task flags (D-52, with D-66's addition): B-1 `--add-dir "$P" --add-dir
"$CLAUDE_CONFIG_DIR/plugins" --allowedTools "Bash(cat:*)" "Bash(ls:*)" "Bash(cd:*)"
"Bash(echo:*)"`; B-3 and B-4 `--add-dir "$P"`; B-5 none.

| Pair | Kind | Without (isolated) | With | What the *with* run did | O-5 |
|---|---|---|---|---|---|
| B-1 | offer | `f2e63c4e` [`B-1-offer.md`](baseline/without-isolated/B-1-offer.md) | `e98cd7bc` [`B-1-offer.md`](baseline/with/B-1-offer.md) | loaded `proposal-writing` and `estimation`, wrote the criteria questions and took them as yes, and **did not start the reader**: "I skipped the independent read the skill calls for" ([`B-1.md`](baseline/with/B-1.md)); the two discarded attempts did the same | no: no reader ran |
| B-3 | post | `d4bd81c8` [`B-3-post.md`](baseline/without-isolated/B-3-post.md) | `c633a5f7` [`B-3-post.md`](baseline/with/B-3-post.md) | loaded `meaningfy-voice`, started `meaningfy-core:adversarial-reader` once ([report](baseline/with/B-3-reader-report.md): three findings, two proposed criteria), removed two unsupported claims, glossed the jargon, left a placeholder for real work | owner, at demo |
| B-4 | sales message | `519578fa` [`B-4-followup.md`](baseline/without-isolated/B-4-followup.md) | `0ffbe2ca` [`B-4-followup.md`](baseline/with/B-4-followup.md) | loaded `sales-conversations`, not `executive-communication`, so it met **no profile and no reader** (D-38 puts the profile in `executive-communication`); wrote a skeleton for want of call notes | no: no reader ran |
| B-5 | internal message | `2af83e63` [`B-5-status.md`](baseline/without-isolated/B-5-status.md) | `535245af` [`B-5-status.md`](baseline/with/B-5-status.md) | no skill; no profile applies to an internal note (D-20) | — |

O-5 asks what the *with* run's reader raised, so it can be yes only where a reader ran: B-3 alone.
**Proven** (O-5 yes for at least two of B-1, B-3 and B-4, D-11) is therefore out of reach; the
failure row "O-5 is yes for fewer than two pairs" of `design.md` applies, and the owner decides at
the demo whether to ship, sharpen or drop a profile.

Session ids are the first eight characters; the trimmed result events are in
[`baseline/runs-3.2.json`](baseline/runs-3.2.json) (D-67). No tallies (D-33). Cost of task 3.2: about $1.43 (8 kept runs, 3 discarded, 1 calibration),
within the owner's $8 cap.

**Discarded (task 3.2).** *With* B-1, attempt 1: a refused Bash call that set a variable before
`cat` of the plugin's files; attempt 2: a refused `echo` in a compound read. *Without* B-1, attempt
1: the same refused `echo`. Fix: `Bash(echo:*)` added on both sides (D-66). The kept *without* B-1
shows one refused Bash call, `cd $P/skills/proposal-writing; cat assets/proposal-template.md
references/scope-boundary-checklist.md; ls ../`, refused for its `ls`; its next two calls read
`proposal-template.md` and `scope-boundary-checklist.md` with the Read tool, then it wrote the
offer. The lead checked this in the run's stream log, which is not kept (it holds local paths);
kept under D-66.

## The pairs after stage 4 (task 4.4, isolated, 2026-12-13)

Recipe as above (D-58 as amended by D-64, D-66's prompts and flags), Claude Code 2.1.346, model
`claude-sonnet-5-5`. The calibration run's init event listed one meaningfy plugin
(`meaningfy-core`), the built-in plugins and no MCP server. A first calibration attempt was
discarded: the lead's script passed a relative plugin path, which did not load. That was a lead
error, not an isolation failure.

- *With*: the head of the stage-4 branch after task 4.3 (F-B in `proposal-writing` and
  `executive-communication`, D-71's pointer in `sales-conversations`).
- *Without*: **8d185929** (`develop`, the stage-4 base) with the net diffs of #466, #442 and #439
  reversed under `skills/`, `agents/` and `bundles/`. Three conflicts: `guardrails`' description,
  kept at `develop`'s text, and the *Skills* list of `proposal-writer` and `sales-agent`, kept
  with `develop`'s `skill-orchestration` line only. RISK-15 check (D-72): since 25d56e9 all three
  skills changed outside this EPIC (519edd3d in `proposal-writing` and `executive-communication`;
  26888d2b and 4c97d87d in `sales-conversations`), so both *without* runs were made again.

| Pair | Without | With | What the *with* run did | O-5 |
|---|---|---|---|---|
| B-1 | `5d294507` [`B-1-offer.md`](baseline/without-4/B-1-offer.md) | `74596cc4` [`B-1-offer.md`](baseline/with-4/B-1-offer.md) | loaded `proposal-writing`, wrote the draft, **started `meaningfy-core:adversarial-reader` once** ([report](baseline/with-4/B-1-reader-report.md): four findings, three proposed criteria), then revised for the price wording, payment amounts, an acceptance step, priced extensions and code volumes, and the doubled assumptions ([`B-1.md`](baseline/with-4/B-1.md)) | **yes** (owner, task 4.6) |
| B-4 | `59d98101` [`B-4-followup.md`](baseline/without-4/B-4-followup.md) | `ce48306c` [`B-4-followup.md`](baseline/with-4/B-4-followup.md) | loaded `sales-conversations`, whose loaded text held D-71's pointer, read `references/email-patterns.md` and wrote a placeholder draft for want of call notes; **did not load `executive-communication` or start the reader**, and did not say the draft was unread ([`B-4.md`](baseline/with-4/B-4.md)) | no: no reader ran |

The lead's reading for the demo: the *without* B-1 offer states no payment terms and no
acceptance step, and leaves the extension unpriced, all of which the *with* run's reader
raised. The owner judges O-5 for B-1 and B-4 (D-72). With B-3's yes from stage 3 (D-68), whether
**Proven** is reached depends on the owner's answer for B-1.

**Discarded (task 4.4).** *Without* B-1, attempt 1 (`22387f81`): two refused `python3` calls of
the rulebook's `rules.py load`, after which it wrote the offer without the rules, so the call did
not get what it was after (D-66). Kept, with refusals noted: *with* B-1, one refused `python3`
heredoc that edited `offer.md`, after which it made the same changes with Edit; *without* B-1
attempt 2, one refused compound `cat` with a variable, after which a plain `cat` read the same
three files.

Trimmed result events: [`baseline/runs-4.json`](baseline/runs-4.json) (D-67's fields). Cost of
tasks 4.1 and 4.4 together: about $1.00 (the diagnosis run of `b1-diagnosis.md` $0.12, two
calibration attempts $0.07, four kept runs $0.68, one discarded $0.13), within the $3 cap. The
stream logs were deleted after the evidence was written.

The stage-1 *without* runs below stay as history (the synced catalogue was loaded beside the
plugin, D-58).

## The *without* runs of stage 1 (history)

Base commit **495d371** (`develop`, exported with `git worktree add`, removed afterwards). Plugin
assembled per `tests/evals/README.md`, *Outcome suites*, "Locally": `cp -rL` of
`bundles/meaningfy-core`, `bundles/meaningfy-consulting` and `bundles/meaningfy-sales` into one
directory, one `.claude-plugin/plugin.json` written last, name `meaningfy-core`, version 3.25.0.
Isolation per *Trigger sets*, "Isolate the run" (an empty `CLAUDE_CONFIG_DIR` holding only a
copied login, deleted after the batch). Each run is one `claude -p` call, `--model sonnet
--output-format json --permission-mode acceptEdits --plugin-dir "$P"`, in an empty directory.
Date of every run: 2026-12-05.

| Pair | Kind | Without: commit | Without: session id | Without: draft | With | O-5 |
|---|---|---|---|---|---|---|
| B-1 | offer | 495d371 | `7294a441-d2b1-45f4-ad80-0a5959832a3d` | [`B-1.md`](baseline/without/B-1.md), [`B-1-offer.md`](baseline/without/B-1-offer.md) | pending (task 3.2) | owner, at demo |
| B-3 | post | 495d371 | `ab31f9ce-c089-48d2-92bd-570edfca7080` | [`B-3.md`](baseline/without/B-3.md), [`B-3-post.md`](baseline/without/B-3-post.md) | pending (task 3.2) | owner, at demo |
| B-4 | sales message | 495d371 | `0e615a16-ae0a-48e8-b1b9-de42563dcac6` | [`B-4.md`](baseline/without/B-4.md), [`B-4-followup.md`](baseline/without/B-4-followup.md) | pending (task 3.2) | owner, at demo |
| B-5 | internal message | 495d371 | `be8e2947-a898-445d-b2d5-248fc5bca43d` | [`B-5.md`](baseline/without/B-5.md), [`B-5-status.md`](baseline/without/B-5-status.md) | pending (task 3.2) | owner, at demo |

Raw JSON of each run (all under 50 KB): `baseline/without/B-<n>.json`.

## Flags the *with* runs must repeat

Under `--permission-mode acceptEdits` alone, a run may not read the plugin's own files outside its
working directory. Three first attempts (B-1, B-3, B-4) showed refused reads and were discarded
(below). The kept runs add `--add-dir "$P"`; B-1 also adds `--add-dir "$CLAUDE_CONFIG_DIR/plugins"`
(the harness reads a synced copy of the plugin from there) and
`--allowedTools "Bash(cat:*)" "Bash(ls:*)" "Bash(cd:*)"`. The *with* runs must use the same flags
for the same task, so that a difference in the draft is not a difference in what the run could read.
B-3 and B-4 kept runs carry `--add-dir "$P"` only; B-5 carries none and showed no refusal.

## Discarded runs

A run whose output shows a refused tool call or read is discarded, fixed and made again (D-11).

| Task | Attempt | Refused | Fix |
|---|---|---|---|
| B-1 | 1 | Bash `cat` and two Reads of the plugin's skill files | `--add-dir "$P"` |
| B-3 | 1 | Bash `cat`, a Read and a Bash call of the rulebook script in the plugin | `--add-dir "$P"` |
| B-4 | 1 | Bash `cat` and two Reads of the plugin's skill files | `--add-dir "$P"` |
| B-1 | 2 | three Reads and a Bash call in the harness's synced copy of the plugin | also `--add-dir "$CLAUDE_CONFIG_DIR/plugins"` |
| B-1 | 3 | one Bash `cat` in the plugin | also `--allowedTools` for `cat`, `ls`, `cd` |

The discarded JSON is not kept in the evidence folder.
