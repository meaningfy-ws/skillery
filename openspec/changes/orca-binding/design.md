> Derives from: EPIC `orca-binding` ([`proposal.md#key-decisions`](proposal.md#key-decisions), DEC-1
> to DEC-16). Record and Orca facts F-n, assumptions A-n: [`inputs/qa.md`](inputs/qa.md). X-n:
> [`cross-cutting-decisions.md`](../archive/2026-12-15-economy-rules/inputs/cross-cutting-decisions.md).

## Context

The lead dispatches subagents and waits (`skills/epic-delivery/references/stage-loop.md`, Build);
after a merge it writes "start a fresh session: <Prompt>" (`SKILL.md`, Sessions). `handover.md`'s
`## Next` names `task n.m`, enforced by `tests/test_handover.py`. Scripts in `scripts/` are shell,
tested by pytest with a stub `gh` (`tests/test_merge_ready.py`). Orca CLI 1.4.306. GitNexus: every
touched code symbol is new (index stale, indicative); no existing symbol is edited.

## Goals / Non-Goals

**Goals:** the four outcomes of the EPIC's outline in three stages; `make validate` green at every task.
**Non-Goals:** the EPIC's no-gos; any methodology other than delivery.

## Decisions

- <a id="d-1"></a>**D-1 Spike (DEC-13).** On the developer's machine, a scratch repository holding a
  TINY gated change of two tasks, under row `O-1` (D-2). Each row verified or refuted with the
  command and Orca's version in `evidence/spike.md`:

  | Id | Check | Needed for |
  |---|---|---|
  | S-1 | A `worker-start` creates a Run (A-1) | go |
  | S-2 | A worker given a D-3 spec reports through `worker_done` in at most 40 lines | go |
  | S-3 | The lead ends its turn after `worker-start` and is woken by `worker_done` | go |
  | S-4 | `--model sonnet` is accepted (A-4) | else full ids |
  | S-5 | `gate-resolve` wakes the lead (A-2) | else D-6 drops the gate |
  | S-6 | A project automation runs on precheck exit 0, skips on exit 1; the precheck's directory (A-3) | go |
  | S-7 | The navigator's hook fires in a worker (A-6) | else RISK-6 |
  | S-8 | `orca worktree ps` or `orca terminal list` shows a live session in a named worktree (assumed, never seen) | else RISK-7 |

  Go iff S-1, S-2, S-3 and S-6 hold, recorded as a `D-n`. No-go: a logged re-shape (DEC-13).
- <a id="d-2"></a>**D-2 Approvals (DEC-11).** `inputs/approvals.md`: `| Date | Id | Scope | Models |
  Max sessions | Estimate |`, all cells by the owner. `O-1` covers task 1.1, `O-2` task 3.6. The
  lead starts the task only when the row exists, is dated today or earlier, and the run stays within
  its models and sessions; otherwise the task waits.
- <a id="d-3"></a>**D-3 Worker spec (DEC-9).** `scripts/orca/worker-spec.sh <agent-file> <brief-file>
  <out-file>` writes: line 1 `You are an Orca worker playing the agent below; report with worker_done
  in at most 40 lines.`, the agent file after its closing `---`, a line `---`, the brief. It prints
  the frontmatter `model:` value. Exit 1, writing nothing, when a file is missing or the agent has no
  frontmatter or no `model:`; exit 2 on usage. Agent file: `<skill base>/../../agents/<name>.md` (F-9); in Skillery,
  `agents/<name>.md`.
- <a id="d-4"></a>**D-4 The stage under Orca** (`references/orca-runtime.md`). Briefs and specs go
  to one `mktemp -d` folder per stage, never the worktree. Build: per task, D-3, then `orca
  orchestration worker-start --environment local --spec-file <spec> --worktree current --agent claude
  --model <S-4> --task-title "<id> <task>"` (the role's model instead where `references/team-and-briefs.md#who-plays-each-role-and-when` has
  the lead pass one), then end the turn; on `worker_done` read the report and `git diff --stat`,
  commit (DEC-8). Challenge and Check: the review set's and the checker's workers started together
  (at most 4, the orchestration guide's limit), then `git status --porcelain` must print nothing. A lost worker: `worker-show`, one `--retry-of`; a
  second loss is a stop. `worker-start` failing with `failedStage`: the stage goes on with subagents
  as today, recorded as a `D-n`. No spec carries a `/navigator` verb.
- <a id="d-5"></a>**D-5 Next stage (DEC-5, DEC-6, DEC-14 to DEC-16).** `scripts/orca/next-stage.sh --repo <abs> [--base
  develop] [--stale-hours 2] [--max-per-day <n>] [--max-live 2] [--claim [<change>] | --release
  <change> <task>]`, run from `<repo>`. `git fetch -q origin <base>`; if `gh run list --commit <head>
  --json conclusion` holds `failure` or `timed_out`, exit 1 (`base head is red`). For each
  `openspec/changes/<id>/` on `origin/<base>` in name order, `archive` skipped: the first `task
  <n>.<m>` of `## Next` in `handover.md`, kept when `tasks.md` there has `- [ ] <n>.<m>`, the change
  is eligible and not live ([D-9](#d-9)), and the claims file has no fresh line for it. A line is
  `<repo> <id> <n>.<m> <epoch-seconds>`, fresh while younger than `--stale-hours`; the precheck
  never writes. Exit 1 when today's lines reach `--max-per-day` or the fresh lines reach
  `--max-live`. First kept: print `<id> <n> <n>.<m>`, exit 0; none: exit 1. `--claim`: the same,
  limited to `<change>` when given, under `flock`, dropping that change's stale lines, then
  appending its line. `--release`: removes it under `flock`. Claims:
  `${XDG_STATE_HOME:-$HOME/.local/state}/skillery-orca/claims`. `git`, `gh`, `orca` or `flock`
  failing: exit 2. The session-end Prompt starts with `--claim <id>` (DEC-12).
- <a id="d-6"></a>**D-6 Gates (DEC-10).** A developer's question (epic-delivery, *Questions to the
  developer*) is written under *Open*, committed and pushed, then `orca orchestration gate-create
  --task <orca task> --question <q> --options <json>`, on the Orca task of that `tasks.md` task
  (`orchestration task-create` first when none exists); tasks that do not depend on it go on. Before the
  merge command `gate-list` must show no pending gate of the Run; else the session ends unmerged. S-5
  refuted: no gate, today's stop.
- <a id="d-7"></a>**D-7 Automation (DEC-5, DEC-12).** `scripts/orca/automation.sh --repo <abs> [--base
  develop]` prints, never runs: `orca automations create --name "skillery next stage <basename>"
  --trigger "*/15 * * * *" --provider claude --repo path:<abs> --base-branch origin/<base>
  --extra-agent-args="--model sonnet" --precheck "<scripts>/orca/next-stage.sh --repo <abs> --base
  <base> --max-per-day <n>" --prompt "<P>"`, `<scripts>` absolute at render time; `<n>` the `Max
  per day` of the approvals row (default 3). P: `Act as the team lead (epic-delivery); unattended
  run. Run <precheck command> --claim. If it prints nothing, end. Else use the worktree of
  feature/<id> from git worktree list (create one only when none exists), update it from
  origin/<base>, write "go" or "no-go: <reason>" (Open is none, base head green, claim yours); on
  no-go run --release and end; on go deliver stage <n> of openspec/changes/<id> from handover.md
  under references/orca-runtime.md.` Fifteen minutes (the precheck costs no model call) and Sonnet
  (guardrails §5) by recommendation; `origin/<base>`, not the local branch (attack 2).
- <a id="d-9"></a>**D-9 Eligible and live (DEC-15).** The precheck reads both; no session reports
  them. *Eligible*: the roadmap position of `<id>` is `delivering`, not `deferred` or `waiting`
  (assumed read through `tools/roadmap/cli.py`, whose output is unread; task 3.7 reads it first and
  pins the call). *Live*, any one of: (1) `gh pr list --state open --search "openspec/changes/<id>
  in:body"` is not empty; (2) the `feature/<id>` worktree (`git worktree list --porcelain`) has
  `git status --porcelain` output, however old, or a last commit younger than `--stale-hours`;
  (3) S-8: a live Orca terminal in it; (4) a claim line younger than `--stale-hours`. A dirty
  worktree is never reconciled: a person looks. S-8 refuted: drop (3), RISK-7.
- <a id="d-8"></a>**D-8 Docs.** `docs/environment/orca.md`: what is bound, install (run D-7, paste
  its output), check (`orca automations runs --id <id>`), re-render after a plugin update, release a
  claim, what is not bound (X-9, event rules F-4). `SKILL.md` and `stage-loop.md`: one pointer each.

## Algorithm / approach

Tick → precheck D-5 (no model) → exit 0 → session in the change's worktree → `--claim` → go or
no-go → stage via D-4 (workers, end turn, wake) → gates D-6 → merge → session-end line (DEC-12) →
next tick. A dead session's claim goes stale after `--stale-hours` and the next tick reclaims it.

**Example 1, a tick.** `origin/develop` holds `openspec/changes/demo/handover.md` with `## Next` "Stage
2, task 2.1" and `tasks.md` with `- [ ] 2.1`; head's runs `success`. Precheck prints `demo 2 2.1`, exit
0. The session's `--claim` prints `demo 2 2.1` and appends `/w/repo demo 2.1 1765843200`. The next tick: exit 1.

**Example 3, a stall.** Three hours on, the claim is stale, no PR names `demo`, its worktree is clean
with a three-hour-old commit, the roadmap says `delivering`: the precheck prints `demo 2 2.1`. With a
modified file in that worktree it prints nothing (D-9).

**Example 2, a spec.** `worker-spec.sh <base>/agents/implementer.md /tmp/b/2.1.md /tmp/b/2.1.spec`
prints `sonnet`; the spec is the header line, the implementer's body (Goal to Stop) and the brief.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Wait in the lead with `agent wait`, `sleep` or a `check` loop | End the turn; Orca wakes it | F-6; no idle lead |
| Use a bot rule on `github.pr_merged` | The local project automation (D-7); the live bot rule is only the interim bridge of DEC-14 | F-4: Orca Cloud, a connector, a PR post (X-9) |
| Commit or discard a dead session's dirty worktree | Treat it as live and leave it to a person | A guess destroys work (DEC-15) |
| Create a second worktree for an EPIC | Reuse the worktree of `feature/<id>` | One branch, one worktree (D-7) |
| Run two builders in the stage worktree | One at a time; read-only workers together | Shared files (rabbit-hole) |
| Trust the agent body's tool limits | Check `git status --porcelain` after read-only workers | A-5, RISK-2 |
| Put the next stage in Orca's or a bot's memory | `handover.md` on the base branch | DEC-2 |
| Re-run a lost worker more than once | One `--retry-of`, then a stop | One fixer per stage |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | At most one fresh claim per repository, change and named task | Holds: a second `--claim` prints nothing. Breaks: two leads on `demo 2.1` | create: `--claim`, also `--claim <change>` from a manual Prompt; update: none, only `--claim` appends and drops stale lines, only `--release` rewrites (test: precheck mode leaves the file unchanged); replace: a stale line dropped and rewritten by the next `--claim`; delete: `--release`; bulk: two changes ready, one claim per call; internal: two concurrent `--claim` (`flock`) | `tests/test_orca_next_stage.py`, one example per path |
| INV-2 | Nothing is printed unless a note on `origin/<base>` names an open task of an unarchived, eligible change and the base head is not red | Holds: Example 1. Breaks: a note only on the feature branch starts a stage | create: note committed on the feature branch only; update: task ticked on the base; replace: change moved to `archive/`; delete: `handover.md` removed; bulk: three changes, name order; internal: `gh` reports `failure` | `tests/test_orca_next_stage.py`, one example per path |
| INV-3 | A spec holds the header, the body without frontmatter and the brief; the printed model is the agent's | Holds: Example 2. Breaks: frontmatter in the spec | create: render; update: the agent's `model:` edited; replace: another agent, same brief; delete: agent file missing, exit 1, no out-file; bulk: none, a fourth argument is a usage error (test); internal: none, only the out-file is written (test) | `tests/test_orca_worker_spec.py`, one example per path |
| INV-4 | The rendered command is a local project automation: `--provider`, `--trigger`, `--precheck`, `--repo path:`; never `--bot`, `--on`, `--results-to`, `--pairing-code`, `--environment` | Holds: D-7. Breaks: `--results-to thread` | create: render; update: `--base`; replace: none, one template pinned whole (test); delete: none, nothing is stored; bulk: none, a second `--repo` is a usage error (test); internal: none | `tests/test_orca_automation.py`, the argv pinned per path |
| INV-5 | Nothing is printed for a live change, or past a cap | Holds: Example 3 with a modified file; two fresh claims with `--max-live 2`. Breaks: a start on a dirty worktree | create: a claim added at the cap; update: a file modified in the worktree; replace: PR closed while the worktree is dirty (still live); delete: stale line dropped, claim count falls below the cap; bulk: three stalled changes, caps allow two; internal: S-8 refuted, `orca` exit 2 (no start) | `tests/test_orca_next_stage.py`, one example per path |

## Error matrix

| Failure mode | Detected by | Handling | Fallback |
|---|---|---|---|
| Orchestration off or `worker-start` fails | `failedStage` in the receipt | Subagents as today, `D-n` | none needed |
| Worker lost or exited | escalation, `worker-show` | One `--retry-of` | Stop under *Open* |
| Read-only worker changed files | `git status --porcelain` | Stop the stage, nothing merged | Developer reverts |
| Precheck path gone after a plugin update | `skipped_precheck` in `automations runs` | Re-render (D-8) | Today's manual Prompt (DEC-12) |
| `gh` not logged in, network down | exit 2 | Run skipped | Next tick |
| Session crashed after `--claim` | note unchanged, no PR; the line goes stale after `--stale-hours` | The next tick reclaims it if nothing is live (D-5, D-9); or `--release <id> <n>` (D-8) | Manual Prompt |
| A dead session left a dirty worktree | `git status --porcelain` (D-9) | Live: nothing starts | A person commits or discards it |
| Daily or concurrent cap reached | claims file (D-5) | Exit 1, no start | Next day, or a person starts it by hand |
| The live bot rule and the automation both installed | two leads on one task | Disable the bot rule first (DEC-14, D-8) | `--claim` stops the second lead if it claims |
| Roadmap command line fails or changes its output | exit 2 or an unparsable line | Run skipped | Manual Prompt |
| Gate never resolved | `gate-list` pending | Session ends unmerged | Developer answers, starts the Prompt |
| Base head red | `gh run list` | Exit 1, no stage | The nightly issue |
| A second run, or a manual session, before or after the claim | `--claim` prints nothing | Session ends at once | none needed |
| `flock` missing (macOS) or precheck past 60 s | exit 2, `skipped_precheck` | Run skipped | Manual Prompt; a server EPIC (X-9) |
| No approval row | D-2 | Task waits | EPIC waits (RISK-5) |

## Risks / Trade-offs

- **RISK-1 Orchestration changes** (medium, rework) → spike first; D-4 fallback to subagents.
- **RISK-2 A pasted body grants all tools** (high, a reviewer edits) → the `git status` check (D-4).
- **RISK-3 Silent skips after a plugin update** (medium, delay) → D-8 check; DEC-12 fallback.
- **RISK-4 A stale claim** (low, delay) → `--release`; the claim is local and visible.
- **RISK-5 No `O-1` while the owner is away** (certain, delay) → accepted; nothing else starts first.
- **RISK-6 Navigator silent in workers** (low, a strict rule unenforced) → S-7; the lead's gates still run.
- **RISK-7 Liveness misread** (medium, two writers on one EPIC, or a missed stall) → a dirty
  worktree, an open PR and a fresh claim each count as live; S-8 refuted drops only the terminal
  check; the claim and the session's go or no-go line are the second guard.
- **RISK-8 A dead session's uncommitted work waits** (low, delay) → accepted (DEC-15); the person
  sees it in the worktree and the skipped start.

Tests moved: none.

## Open Questions

- **OQ-1** Rows `O-1`, `O-2`: models, sessions, estimate (owner, X-7).
- **OQ-2** Remote Orca Server, Codex, outward channels, Orca Cloud event rules (owner, X-9).
- **OQ-3** Re-audit 2.1, builders commit: a later EPIC (DEC-8).
- **OQ-4** The values of `Max per day`, `--max-live` and `--stale-hours` (owner, X-7; defaults 3, 2 and 2 h).
