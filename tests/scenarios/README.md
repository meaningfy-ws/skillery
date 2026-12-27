# Scenarios

A scenario is a real model session run against a skill or agent: the runner starts `claude -p` in
a scratch home with the covered bundles installed, scores the result and records what it cost.
It answers "does the skill still work end to end", which a trigger probe cannot.

Scenarios cost money, so they run **locally and never in CI**. No workflow calls the runner, and
the runner refuses when `CI` is set. No model runs without the owner's dated approval row (below).

This page describes what the code does today. The decisions are in
`openspec/changes/archive/2026-12-17-scenario-runner/design.md` (D-1 to D-7).

## Layout

```text
tests/scenarios/
  policy.yaml                      margin, runs, score_tolerance, max_reruns
  <bundle>/<skill>/<scenario-id>/
    scenario.yaml                  what to run
    limits.yaml                    which models and how many sessions
    expected.md                    what a good result looks like (for the human)
    score                          executable that scores the work folder
    input/                         the starting files, copied into the session's work folder
```

Example: `tests/scenarios/meaningfy-building/epic-planning/shape-lint-size/`.

| File | Content |
|---|---|
| `scenario.yaml` | `id`, `entry`, `covers`, `bundles`, `prompt`, `allowed_tools`, `max_turns`; optional `timeout_s` (default 1800) |
| `limits.yaml` | `roles` (role to full model id; `lead` is the main session, any other role is an agent type), `max_sessions`, `max_workers`, `max_review_runs`. Any other key fails |
| `score` | Run in the work folder; prints `score: <0..1>` and optionally `decisions: <n>`. No such line, or a non-zero exit, makes the run `invalid` |
| `policy.yaml` | `margin: 0.15`, `runs: 3`, `score_tolerance: 0`, `max_reruns: 2` |

Rules the loader enforces (`tools/scenarios/layout.py`): all five files exist, `input` is a
folder, `score` is executable, models are full ids (`claude-...`, not an alias), the limits are
non-negative integers, and `allowed_tools` never holds a bare `Bash`: scope it, for example
`Bash(git *)`. `covers` lists skills and agents, each by its bare name.

## Commands

`tools/scenario_run.py` has five commands. Only `run` starts a model session:

| Command | What it does |
|---|---|
| `run` | Runs a scenario under an approval row and records each run |
| `compare` | Gives the verdict of the latest runs against the baseline |
| `accept` | Writes the baseline from an allowed verdict ("The baseline", below) |
| `affected` | Lists the scenarios whose covered content differs from their baseline |
| `upload` | Sends a scenario's final records to Langfuse as one experiment |

```
python tools/scenario_run.py run --change <change-id> --approval <row-id> --scenario <folder> \
    [--runs N] [--login <file>] [--keep <folder>]
```

| Flag | Meaning |
|------|---------|
| `--change` | The change id; it fixes the approvals and evidence files (below) |
| `--approval` | The id of the approval row the runs are charged to, e.g. `A-1` |
| `--scenario` | The scenario folder, e.g. `tests/scenarios/<bundle>/<skill>/<name>` |
| `--runs` | How many runs this call makes (default 1); the estimate covers all of them |
| `--login` | The login file to copy (default `~/.claude/.credentials.json`); refused inside the repository |
| `--keep` | A folder outside the repository that keeps each run's work and transcript, without the login |

It takes the lock, sweeps old scratch homes, checks the approval, and then, for each run:
writes a `started` line, builds the home, runs the session, scores it, reads the session digest,
measures, appends the record and removes the home. Exit codes: `0` all runs `ok`; `1` a run
ended in a status other than `ok`; `2` refused (nothing ran, or the login is missing or expired).
A run whose session reports no cost (killed, timed out) is charged its cap. An authentication
error stops the remaining runs of the call.

There is no option for the two files below. `--change` alone fixes the two files the run touches, both under
`openspec/changes/<change-id>/`:

| File | Role |
|---|---|
| `inputs/approvals.md` | read: the owner's approval rows |
| `evidence/scenario-runs.jsonl` | written: append-only run records |

The evidence file is held under an exclusive lock for the whole call; a second call is refused.

## The approval row

The runner starts a model session only when `inputs/approvals.md` holds a row that covers it.
The owner writes the row, with a date, before the run. The table has seven columns:

```text
| Date       | Id  | Scope             | Models                | Runs | Cap USD | Ceiling USD |
|------------|-----|-------------------|-----------------------|------|---------|-------------|
| 2026-12-15 | A-1 | shape-lint-size   | claude-opus-5-5       | 3    | 4.00    | 12.00       |
```

| Column | Meaning |
|---|---|
| `Date` | ISO date. A future date refuses |
| `Id` | The approval id the run is charged to |
| `Scope` | Scenario ids, comma separated. `*` refuses |
| `Models` | Model ids allowed, comma separated. `*` refuses |
| `Runs` | Total runs the row allows, counted from the `started` lines |
| `Cap USD` | The most one run may spend |
| `Ceiling USD` | The most the row may spend in total |

The run refuses (`REFUSED <reason>`, exit 2, nothing appended) when `CI` is set; the row is
absent, malformed or future-dated; its scope or models do not list the request; `Runs` would be
exceeded; or spent plus estimate exceeds the ceiling. The estimate is `runs` times `Cap`, also when
the scenario has a baseline. Each session gets a cap of
`min(ceiling - spent, Cap)`, passed to `claude` as `--max-budget-usd`.

Spent per approval is the final `cost_usd` of each run, plus the full `cap` of each `started`
line with no final record. A run that was killed is charged its whole cap: pessimistic on purpose.

## Login handling

A session needs the owner's login, which is a secret. `tools/scenarios/home.py` keeps it
contained:

- The session runs in a fresh scratch home (`skillery-scenario-*` in the temporary folder). The
  home is refused if it would sit inside the repository, and so is a login path inside it.
- The login is copied only to `<home>/.claude/.credentials.json`, mode `0600`. It is never read
  into a message or logged.
- `.claude/settings.json` in the home denies the session's `Read`, `Edit`, `Write`, `Grep` and
  `Glob` under `<home>/.claude/`.
- A missing login, or one past its `expiresAt`, refuses: log in with `claude` again.
- The login and the home are removed in `finally`, and the next start also sweeps any home a
  killed run left behind.
- After the run, every transcript is scanned for the copied token. A hit makes the run `invalid`
  and blocks upload.
- External commands take an argument list, never a shell, and their output is not echoed.

## What a verdict covers

Each final record carries a `status`:

| Status | Meaning |
|---|---|
| `ok` | The session finished and `score` printed a score |
| `error` | The session's result was an error. One that names authentication stops the batch |
| `infra` | No result event: the process was killed, timed out or crashed |
| `stopped` | The budget was reached |
| `invalid` | `score` crashed or printed no score, there is no transcript, or the login token was found in one |

The record also holds `score`, `decisions`, the measured `sessions`, `workers`, `review_runs`,
`models`, `tokens` per phase and stage, `marks`, `start_tokens`, `cost_usd`, the approval id, and
the `covers_hash` and `bundle_version` the run saw.

A result is evidence about **one version of the covered skills and the scenario folder**. The
`covers_hash` is a sha256 over the sorted relative paths and bytes of each `skills/<name>/` (or
`agents/<name>.md`) listed in `covers`, and of the scenario folder without its `baseline.json`. It never
reads `bundles/`.
A skill the session loads but `covers` does not list is not hashed, so list every skill the
scenario is meant to test. A record is also one session on one model set: it does not speak for
other models, other prompts or a later edit of a covered file.

## The baseline

A scenario's `baseline.json` holds the medians of its latest `ok` runs (`runs` in `policy.yaml`
says how many), with the models, the CLI version and the `covers_hash` they ran on. `compare`
measures newer runs against it. Only `accept` writes the file, and only from a `PASS` or
`NO-BASELINE` verdict.

`compare` answers `INCOMPARABLE` when the models or the CLI version of the runs differ from the
baseline's. `accept` then refuses, and no option forces it. To set a new baseline:

1. Under an approval row, make sure the latest `runs` runs with status `ok` are all on the same new
   models and CLI version: read `models` and `cli` in the change's `evidence/scenario-runs.jsonl`.
   Once the baseline is gone, no check notices a mix.
2. Delete the scenario's `baseline.json`. The old figures stay in git.
3. Run `compare`. It answers `NO-BASELINE` with the median score and cost. Compare these with the old
   figures yourself, and the runs with `limits.yaml`: without a baseline, no check catches a lower
   score, a higher cost or a broken limit.
4. Run `accept`, and commit the new `baseline.json`.

```
python tools/scenario_run.py compare --change <change-id> --scenario <folder>
python tools/scenario_run.py accept --change <change-id> --scenario <folder>
```
