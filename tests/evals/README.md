# Evals: how to run them

Two kinds of eval, both started by a person and never in CI on push, pull request or release. Every
run that uses a model is approved first, with its estimate (the `catalogue-evaluation` spec; until
it is archived, the `restructure-and-evaluate-catalogue` change's design, D-5 and D-12). The record
route for both kinds is `claude plugin eval`, as `evaluate-catalogue` design D-2 fixes it. `<model id>` below is
the pinned id of the run `catalogue-eval` in [`role-inventory.json`](../../skills/guardrails/assets/role-inventory.json).
That model changed on 2026-12-30: an earlier record names the one it ran on, and is no "before" for a new run.

| Kind | Measures | Lives in | Tool |
|---|---|---|---|
| Trigger set | whether a skill's description fires on the right requests and stays quiet on near-misses | `tests/evals/triggers/<skill>.json` | [`tools/trigger_cases.py`](../../tools/trigger_cases.py), then `claude plugin eval` |
| Outcome suite | whether a skill or agent, once fired, produces the right result | `tests/evals/<bundle>/<case>/` (`prompt.md` + `graders/`) | `claude plugin eval` |

## Spend

Every run that uses a model is charged to one dated row of the running change's `inputs/approvals.md`,
a seven-column ledger (date, id, scope, models, runs, cap, ceiling) with one ledger per running change
(`scenario-runner` DEC-25). The owner writes the row before the run; the scenario runner refuses without it
([`tests/scenarios/README.md`](../scenarios/README.md), *The approval row*).

## Trigger sets

A set is a JSON list of `{"query": "...", "should_trigger": true|false}`: 10 queries that should
fire the skill and 10 near-misses that belong to a neighbour. Seed it from the skill's probes in
[`../trigger_probes.yaml`](../trigger_probes.yaml). Fix the set before the first run; do
not change it between "before" and "after". In file order, every second query of each kind is held
out: whoever drafts a new description sees the other ten and their results, and only the count of
misses among the held-out ten (design D-9).

**The record run (design D-2, D-3).** The converter writes a temporary plugin that holds only the
skill under test, one case per query; `--description` writes a candidate into the copy (the "after").
Then run it, with the cost ceiling set to what is left of the owner's dated approval in the change's
`inputs/approvals.md`:

```bash
python -m tools.trigger_cases skills/<skill> tests/evals/triggers/<skill>.json <scratch>/<skill>-plugin [--description "<candidate>"]
claude plugin eval <scratch>/<skill>-plugin --trust-plugin --no-publish \
  --model <model id> --judge-model <model id> --runs 3 --ablation none \
  --concurrency 1 --max-cost-usd <remaining approval> --json <scratch>/<batch>-<side>.json
```

Pin the full model id, not the alias, so before and after cannot drift; omit `--no-publish`
and the report goes to claude.ai. **Pass:** at least 90% of the should-trigger queries fire at a rate
of 0.5 or more, at most 10% of the near-misses do, and the result is not worse than before. Read the
cost and the CLI version from the `--json` file; before and after must share set, model id, CLI
version and runs. For the baseline of a skill against no skill use `--ablation with-without`; there
the `Skill` grader is only an indicator and the `llm` grader scores.

**Superseded on 2026-12-14: the `run_eval.py` route.** The text below is how the trigger sets were
run before `evaluate-catalogue` (record model `sonnet`; `haiku` for drafts). It stays so that the
records of `generic-task-test-profiles` and `orchestrate-external-skills`, which cite it, still
resolve. Do not use it for a new record.

**Isolate the run.** `run_eval.py` writes a temporary command into the nearest `.claude/commands/`
and counts only that name. Where the skillery plugin is installed, the real skill fires under its own
name and scores as a miss. So:

```bash
SCRATCH=/tmp/skillery-trigger && rm -rf "$SCRATCH" && mkdir -p "$SCRATCH/.claude"   # outside $HOME
export CLAUDE_CONFIG_DIR="$SCRATCH/config" && mkdir -p "$CLAUDE_CONFIG_DIR"         # no plugins
cp ~/.claude/.credentials.json "$CLAUDE_CONFIG_DIR/"   # or set ANTHROPIC_API_KEY instead
cd "$SCRATCH"
python <skill-creator>/scripts/run_eval.py \
  --eval-set <repo>/evals/triggers/<skill>.json --skill-path <repo>/skills/<skill> \
  --runs-per-query 3 --model sonnet [--description "<candidate>"]
rm -f "$CLAUDE_CONFIG_DIR/.credentials.json"           # remove the copied login afterwards
```

Run `run_eval.py` with `--num-workers 1`, or give each worker its own folder: every worker writes its
own temporary command, and with several in one folder the model picks another worker's copy and the
query scores as a miss (orchestrate-external-skills D-49).

`<skill-creator>` is the installed copy read on 2026-10-26
(`~/.claude/plugins/marketplaces/claude-plugins-official/plugins/skill-creator/skills/skill-creator`).
Run "before" without `--description` and "after" with the candidate. The record model is `sonnet` on
both sides; `haiku` is only for iterating drafts. **Pass:** at least 90% of the should-trigger queries
fire at a rate of 0.5 or more, at most 10% of the near-misses do, and the result is not worse than
before.

**Cost cap.** `run_eval.py` has no cost ceiling and runs queries in parallel. Before a batch, run one
calibration query per model (`claude -p "<query>" --model sonnet --output-format json`, read
`total_cost_usd`); the approved amount ÷ that unit cost is the maximum number of runs, drafts
included.

*End of the superseded `run_eval.py` text.*

### Trigger sets on the real skills, scored in Langfuse

This is a cross-check, not the record route: the record run above tests one skill alone. To test
the descriptions as they ship,
competing with everything else installed (for example before and after adding external skills),
run each query against the real skills with [`tools/trigger_run.py`](../../tools/trigger_run.py)
and send the results to Langfuse with [`tools/trigger_upload.py`](../../tools/trigger_upload.py).
First used in orchestrate-external-skills stage 4 (D-49), at about 0.07 USD a run with `sonnet`.

1. **One scratch home per side**, outside `$HOME`, with `.claude`, `xdg` and `work` folders. With
   `HOME`, `CLAUDE_CONFIG_DIR=<home>/.claude` and `XDG_CONFIG_HOME=<home>/xdg` set to it: copy the
   login (`~/.claude/.credentials.json`) into `<home>/.claude`, `claude plugin marketplace add
   <repo>` and `claude plugin install <bundle>@meaningfy-skillery` for each bundle under test; on
   the "after" side, also install what is being added (for external skills, the commands in
   `skill-orchestration`'s `assets/install.md`). The plugin cache is a copy: set the home up again
   after editing a skill.
2. **Turn off what the account syncs:** in `<home>/.claude/settings.json`, set every
   `<name>@synced` plugin that `claude plugin list` shows to `false` under `enabledPlugins`. The
   runner also passes `CLAUDE_CODE_SYNC_PLUGINS=0`, `ENABLE_CLAUDEAI_MCP_SERVERS=false`,
   `--strict-mcp-config` and an `env -i`-style environment, so no shell variable (such as
   `MEANINGFY_VAULT`) leaks in. Check one run's `init` event: no MCP server, no plugin beyond yours.
3. **Pilot, then the batch.** Run two or three queries per side and read the cost, then the sets:

   ```bash
   python -m tools.trigger_run <home-before> before before.jsonl 1 2 6 <skill> <skill>:3 ...
   python -m tools.trigger_run <home-after> full after.jsonl 1 2 6 <skill> ...
   python -m tools.trigger_upload skillery-trigger-sets "<change> <stage>" before.jsonl after.jsonl
   ```

   The arguments are runs per query, the turn limit (two lets a run load `rulebook` first) and the
   workers; `<skill>:3` takes the first three queries of a set. A query fires when a `Skill` call
   names the set's skill. The upload needs `LANGFUSE_BASE_URL`, `LANGFUSE_PUBLIC_KEY` and
   `LANGFUSE_SECRET_KEY`, and makes the experiments "`<prefix>` before" and "`<prefix>` after"
   over the dataset, with the scores `fired` and `correct`; compare them under **Experiments**.
4. **Remove the copied login** from every scratch home afterwards.

With one run per query a rate is 0 or 1, so the pass rule reads "fires" for "fires at 0.5 or more";
say so in the record, since one run is noisier than three.

## Outcome suites

A case is `tests/evals/<bundle>/<case>/prompt.md` (frontmatter: `max_turns`, `allowed_tools`; body: the
request as a user would type it) plus `graders/`: one `llm` grader for the outcome and one
`tool_used` grader for the skill or agent firing. See the
[`claude plugin eval` docs](https://code.claude.com/docs/en/plugin-evals).

**Locally.** `bundles/<bundle>` has no plugin manifest, so assemble a temporary plugin:

```bash
P=$(mktemp -d)/plugin && mkdir -p "$P/.claude-plugin"
cp -rL bundles/<bundle>/. "$P/"           # add the skills of every bundle it requires: (building → architecture)
printf '{"name":"<bundle>","version":"%s"}\n' "$(cat VERSION)" > "$P/.claude-plugin/plugin.json"
cp -r tests/evals/<bundle> "$P/evals"
claude plugin eval "$P" --trust-plugin --no-publish --model <model id> \
  --judge-model <model id> --runs 3 --ablation none --concurrency 1 \
  --max-cost-usd <approved amount> --json <scratch>/<batch>-<side>.json \
  [--case <glob>] [--scaffold] [--allow-tools Write Edit Bash]
```

Use `--scaffold` for cases that seed a scratch vault (`case.yaml` `scaffold_script`), and
`--allow-tools` for agent cases that write (`implementer`).

**In CI, on demand.** Actions → `plugin-eval` → Run workflow, on the branch to test (the form
starts at `main`), with the bundle, case glob, runs, cost ceiling, model and ablation. It needs the `ANTHROPIC_API_KEY` repository secret.

## Recording results

Each batch writes `openspec/changes/<change>/inputs/evidence/<batch>.md` with the ten-column header:
`| Item | Posture | Change | Eval | Model | Runs | Before | After | Cost | Verdict |`. A change without an
EPIC puts the table in the pull request description.
