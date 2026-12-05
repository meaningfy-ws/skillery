# Baseline (design D-11, D-33)

Pairs of one task each, made once with the base commit (*without*) and once with the head of
stage 2 (*with*). No scores and no tallies (D-33). One observation per pair, **O-5**: the *with*
run's reader raised something that the *without* draft still contains, judged by the owner at the
acceptance demo. Prompts: [`baseline/inputs.md`](baseline/inputs.md). Drafts:
[`baseline/without/`](baseline/without/).

## The *without* runs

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
