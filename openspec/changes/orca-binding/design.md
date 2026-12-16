> Derives from: EPIC `orca-binding` ([`proposal.md#key-decisions`](proposal.md#key-decisions), DEC-1
> to DEC-25; re-shaped 2026-12-16). F-n, A-n: [`inputs/qa.md`](inputs/qa.md); re-shape:
> [`inputs/reshape-2026-12-16.md`](inputs/reshape-2026-12-16.md); attack: `evidence/clarity-gate.md`.

## Context

Delivered (`hook-driven-sessions`; [`orca-bot.md`](../../../docs/environment/orca-bot.md)): the
`skillery-lead` bot starts stages on `github.pr_merged` (stage 1 on a plan or archive merge); hooks
`stage-feed.py`, `stop-gate.py` use `check-handover.py`, the one note definition. Its `SOUL.md`
starts workers, ends its turn and guards a stale note (`gh pr list`); `epic-delivery` has no method
for that. Roadmap: `<repo>/.venv/bin/python -B -m tools.roadmap --repo <dir> --format md --out <f>`
(0.1 s), position in column 5; `delivering` needs a ticked task. Orca CLI 1.4.306.

## Goals / Non-Goals

**Goals:** the outline's four outcomes in three stages; `make validate` green at every task.
**Non-Goals:** the no-gos; other methodologies; rebuilding the delivered parts; other repositories.

## Decisions

- <a id="d-1"></a>**D-1 Spike (DEC-13).** A scratch repository with a TINY gated change of two
  tasks, under row `O-1` (D-2). Each row verified or refuted, with command and Orca version, in
  `evidence/spike.md`:

  | Id | Check | Needed for |
  |---|---|---|
  | S-1 | A `worker-start` creates a Run (A-1) | go |
  | S-2 | A worker given a D-3 spec reports through `worker_done` in at most 40 lines | go |
  | S-3 | The lead ends its turn after `worker-start` and is woken by `worker_done` | go |
  | S-4 | `--model sonnet` is accepted (A-4) | else full ids |
  | S-5 | `gate-resolve` wakes the lead (A-2) | else D-6 drops the gate |
  | S-6 | The bot automation's precheck: exit 0 runs, exit 1 skips; its directory and `PATH` (A-3) | sweep |
  | S-7 | The navigator's hook fires in a worker (A-6) | else RISK-6 |
  | S-8 | `orca worktree ps` or `orca terminal list` shows a live session in a named worktree | else RISK-7 |
  | S-9 | A bot automation takes `--trigger` and `--precheck` | sweep |

  Go iff S-1, S-2, S-3 hold, recorded as a `D-n`; S-6 or S-9 refuted cuts the sweep (DEC-25):
  tasks 3.3, 3.4, 3.5 and the sweep parts of 3.6 to 3.8 drop. No-go: a logged re-shape (DEC-13).
- <a id="d-2"></a>**D-2 Approvals (DEC-11).** `inputs/approvals.md` rows (`Date, Id, Scope, Models,
  Max sessions, Max per day, Estimate`) are the owner's. `O-1` covers 1.1, `O-2` 3.8. A task starts
  only under a row dated today or earlier and within it; otherwise it waits.
- <a id="d-3"></a>**D-3 Worker spec (DEC-9).** `scripts/orca/worker-spec.sh <agent-file> <brief-file>
  <out-file>` writes: line 1 `You are an Orca worker playing the agent below; report with worker_done
  in at most 40 lines.`, the agent file after its closing `---`, a line `---`, the brief; prints the
  frontmatter `model:`. Exit 1, writing nothing, on a missing file, frontmatter or `model:`; exit 2 on
  usage. Agent file: `<skill base>/../../agents/<name>.md` (F-9).
- <a id="d-4"></a>**D-4 The stage under Orca** (`references/orca-runtime.md`). Briefs and specs in one
  `mktemp -d` folder per stage. Build: per task, D-3, then `orca orchestration worker-start
  --environment local --spec-file <spec> --worktree current --agent claude --model <S-4> --task-title
  "<id> <task>"` (the role's model where `references/team-and-briefs.md#who-plays-each-role-and-when`
  passes one), end the turn; on `worker_done` read the report and `git diff --stat`, commit (DEC-8).
  Challenge and Check: review set and checker together (at most 4), then `git status --porcelain`
  prints nothing. A lost worker: `worker-show`, one `--retry-of`, then a stop. `failedStage`:
  subagents as today, a `D-n`. No spec carries a `/navigator` verb.
- <a id="d-5"></a>**D-5 Precheck and claim (DEC-6, DEC-16, DEC-20, DEC-21).** `scripts/orca/next-stage.py
  --repo <abs> [--base develop] [--stale-hours 2] [--max-per-day <n>] [--max-live 2] [--claim
  <change> | --release <token>]`, standard library; imports `Path(__file__).parent.parent /
  "check-handover.py"` (`section`, `check_texts`, `named_tasks`). Reads `origin` only: `git fetch -q
  origin <base>`; a head run in `failure` or `timed_out`: exit 1. A change of `origin/<base>`
  (`git ls-tree`, `archive` skipped) is a candidate when its note there has no `check_texts`
  problem, `## Open` reads `none`, and its first `named_tasks` entry is `- [ ]` in `tasks.md` there.
  Precheck: the first candidate, by name, eligible and not live (D-9): print `<id> <n> <n.m>`, exit
  0; none, or today's `starts` lines reach `--max-per-day`, or holding lines reach `--max-live`:
  exit 1. It never writes. Files in `${XDG_STATE_HOME:-$HOME/.local/state}/skillery-orca/`: `claims`,
  lines `<repo> <id> <n.m> <epoch> <token>`, a line *holding* while younger than `--stale-hours` and
  its task is still the one the note on `origin/<base>` names (a merge frees it); `starts`,
  append-only `<repo> <id> <n.m> <epoch>`. `--claim <change>`, under `fcntl.flock`: the named task,
  or with no note the first `- [ ]` of `tasks.md` (stage 1); nothing printed, exit 1, when a line of
  that change holds; else drop its non-holding lines, append to both files, print `<id> <n> <n.m>
  <token>`. No eligibility, liveness or cap check: those are the sweep's. `--release <token>`: that
  line only. Any command failing: exit 2. Every starter claims first (DEC-12, DEC-20).
- <a id="d-6"></a>**D-6 Gates (DEC-10).** A developer's question goes under *Open*, committed and
  pushed, then `orca orchestration gate-create --task <orca task> --question <q> --options <json>`
  (`task-create` first when none exists); independent tasks go on. Before the merge command
  `gate-list` shows no pending gate of the Run, else the session ends unmerged. S-5 refuted: today's stop.
- <a id="d-7"></a>**D-7 Sweep automation (DEC-19, DEC-25).** `scripts/orca/automation.sh --repo <abs>
  --workspace <id> [--base develop] [--max-per-day <n>]` prints, never runs, `orca automations create
  --bot skillery-lead --agent claude --model claude-sonnet-5-5 --runs-in new --results-to chat
  --workspace <id> --name "skillery stall sweep" --trigger "0 * * * *" --precheck "<R>" --prompt
  "<P>"`; exit 1 unless `<repo>/tools/roadmap` and `<repo>/.venv/bin/python` exist. `<R>`: `env
  PATH=<PATH at render>` and `orca-bot.md`'s newest-version resolver, ending `next-stage.py --repo
  <abs> --base <base> --max-per-day <n>` (approvals row, default 3). P: `Stall sweep, unattended. Run
  <R> --claim <id> for the change the precheck printed (run it again first); if it prints nothing,
  end. Work in the worktree of feature/<id> (SOUL.md branch rule), update it from origin/<base>, write
  "go" or "no-go: <reason>"; on no-go run --release <token> and end; on go deliver stage <n> of
  openspec/changes/<id> from handover.md under references/orca-runtime.md.` `SOUL.md` adds its guards.
- <a id="d-9"></a>**D-9 Eligible and live (DEC-15).** *Eligible*: `git archive origin/<base> openspec`
  into a `mktemp -d`, the roadmap command of Context on it; the row whose second cell holds
  `` `<id>` `` has column 5 starting `delivering`. *Live*, any one: (1) `gh pr list --state open
  --search "openspec/changes/<id> in:body"` not empty; (2) the `feature/<id>` worktree has `git status
  --porcelain` output, or a last commit younger than `--stale-hours`; (3) S-8: a live Orca terminal in
  it; (4) a holding claim; (5) the note on `origin/feature/<id>` has `## Open` other than `none` (a
  pending gate, D-6). A dirty worktree is never reconciled. S-8 refuted: drop (3).
- <a id="d-10"></a>**D-10 Starters (DEC-18 to DEC-20, DEC-25).** Install order: the claim line in the
  bot's prompt and `SOUL.md` first, the sweep second. A merge: the bot claims within minutes; the
  merged note commit keeps `feature/<id>` live for `--stale-hours`, then the claim, commits and PR do;
  the sweep starts only when none holds. A replayed event finds the sweep's claim. Stage 1 is the bot's.
- <a id="d-8"></a>**D-8 Docs (DEC-22).** `docs/environment/orca-bot.md` gains, in D-10's order, the
  claim line for the "Next stage after merge" prompt and `SOUL.md`, then the sweep (run D-7, paste),
  check (`orca automations runs --id <id>`), release, a pointer to `references/orca-runtime.md`, and a
  *Purpose* row. `SKILL.md` and `stage-loop.md`: one pointer each.

## Algorithm / approach

Merge → bot session → `--claim` → stage via D-4 → gates D-6 → merge (frees the line). Hourly:
precheck D-5 (no model) → exit 0 only for an eligible, not live candidate → sweep session →
`--claim` → go or no-go → D-4. A dead session goes stale; the next tick reclaims it.

**Example 1, a missed merge.** Orca was closed when stage 1 of `demo` merged; `origin/develop`'s
note names task 2.1, `- [ ] 2.1`, Open `none`; head green; row `delivering stage 2 of 3`; no PR,
clean worktree, last commit 3 h old. Precheck prints `demo 2 2.1`; `--claim demo` appends the line
and prints `demo 2 2.1 <token>`. Next tick: exit 1 (holding).

**Example 2, a spec.** `worker-spec.sh <base>/agents/implementer.md /tmp/b/2.1.md /tmp/b/2.1.spec`
prints `sonnet`; the spec is the header line, the implementer's body and the brief.

**Example 3, the event wins.** Stage 1 merges at 10:00; the bot claims at 10:01. At 11:00 the
precheck sees the fresh note commit and the claim: live, exit 1. Stage 2 merges at 10:40: the note
names 3.1, the 2.1 line no longer holds, and the bot's `--claim` succeeds.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Wait with `agent wait`, `sleep` or a loop | End the turn; Orca wakes it | F-6 |
| Disable the bot's merge rule or add a runtime | Keep the bot; the sweep only catches | DEC-18 |
| Parse `## Next` again | `check-handover.py`'s `named_tasks` | DEC-21 |
| Install the sweep before the bot claims | Claim line first (D-10) | Two leads |
| Commit or discard a dead session's dirty worktree | Live; a person looks | DEC-15 |
| Create a second worktree for an EPIC | Reuse `feature/<id>`'s | One branch |
| Run two builders in the stage worktree | One at a time; read-only together | Shared files |
| Trust the agent body's tool limits | `git status --porcelain` after read-only workers | A-5 |
| Keep the next stage in Orca's or a bot's memory | `handover.md` on the base | DEC-2 |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | At most one holding claim per repository and change | Holds: a second `--claim demo` prints nothing. Breaks: two leads on `demo` | create: `--claim` by bot, sweep or Prompt; update: none, the precheck leaves both files unchanged (test); replace: a non-holding line dropped and rewritten; delete: `--release <token>`, other tokens kept; bulk: two changes, one line each; internal: two concurrent `--claim` (lock) | `tests/test_orca_next_stage.py`, one example per path |
| INV-2 | Nothing is printed unless a valid note on `origin/<base>` with Open `none` names an open task of an unarchived, eligible change, and the head is not red | Holds: Example 1. Breaks: a note only on the feature branch starts a stage | create: note on the feature branch only; update: task ticked on the base; replace: change moved to `archive/`; delete: note removed or invalid; bulk: three changes, name order; internal: `gh` reports `failure` | same file, one example per path |
| INV-3 | A spec holds the header, the body without frontmatter and the brief; the model is the agent's | Holds: Example 2. Breaks: frontmatter in the spec | create: render; update: `model:` edited; replace: another agent; delete: agent missing, exit 1, no out-file; bulk: none, a fourth argument is a usage error (test); internal: none, only the out-file is written (test) | `tests/test_orca_worker_spec.py`, one per path |
| INV-4 | The command is the D-7 bot automation with `--trigger`, `--precheck`, `--results-to chat`; never `--on`, `--results-to thread`, `--pairing-code`, `--environment`; its `<R>` runs | Holds: D-7. Breaks: `--on github.pr_merged` | create: render; update: `--base`; replace: none, argv pinned whole (test); delete: none, nothing stored; bulk: none, a second `--repo` is a usage error (test); internal: `<R>` run by `sh -c` under a fake plugin layout (test) | `tests/test_orca_automation.py`, one per path |
| INV-5 | Nothing is printed for a live or ineligible change, or past a cap | Holds: Example 3. Breaks: a start on a dirty worktree | create: a claim at the cap; update: a file modified; replace: PR closed while dirty; delete: a line freed, count below the cap; bulk: three stalled changes, caps allow two; internal: S-8 refuted, `orca` exit 2 | `tests/test_orca_next_stage.py`, one per path |

## Error matrix

| Failure mode | Detected by | Handling | Fallback |
|---|---|---|---|
| `worker-start` fails | `failedStage` | Subagents, `D-n` | none needed |
| Worker lost | `worker-show` | One `--retry-of` | Stop under *Open* |
| Read-only worker changed files | `git status --porcelain` | Stage stops unmerged | Developer reverts |
| No plugin version installed | resolver exits 0, prints nothing | Run skipped | Manual Prompt (DEC-12) |
| `gh`, `git`, `orca` or `PATH` fails | exit 2, `skipped_precheck` | Run skipped | `automations runs` shows it (D-8) |
| Session crashed after `--claim` | line goes stale | Next tick reclaims if not live | `--release <token>` |
| Dirty worktree left | D-9 (2) | Nothing starts | A person |
| Pending gate on the feature note | D-9 (5) | Nothing starts | Developer answers |
| Cap reached | `starts`, `claims` | Exit 1 | Next day, or by hand |
| Sweep installed before the claim line | replayed event, two leads | Page order (D-10) | The second lead's `--claim` fails once it claims |
| Merge while Orca closed | no event | Sweep after `--stale-hours` | Manual Prompt |
| Plan or archive merge missed | not `delivering` | Sweep starts nothing | Manual stage 1 Prompt |
| Roadmap command fails or row missing | exit 2 | Run skipped | Manual Prompt |
| Base head red | `gh run list` | Exit 1 | The nightly issue |
| A second session after the claim | `--claim` prints nothing | Ends at once | none needed |
| Precheck past 60 s | `skipped_precheck` | Run skipped | Manual Prompt |
| No approval row | D-2 | Task waits | RISK-5 |

## Risks / Trade-offs

- **RISK-1 Orchestration changes** (medium, rework) → spike first; D-4 fallback to subagents.
- **RISK-2 A pasted body grants all tools** (high) → the `git status` check (D-4).
- **RISK-3 Bot automations take no schedule** (medium) → S-6, S-9; the sweep is cut (DEC-25).
- **RISK-4 A stale claim** (low, delay) → `--release <token>`; local and visible.
- **RISK-5 No `O-1` while the owner is away** (certain, delay) → accepted.
- **RISK-6 Navigator silent in workers** (low) → S-7; the lead's gates still run.
- **RISK-7 Liveness misread** (medium) → five live signs; the claim and the go line are the guard.
- **RISK-8 A dead session's work waits** (low) → accepted (DEC-15).

Tests moved: none.

## Open Questions

- **OQ-1** Rows `O-1`, `O-2` (owner, X-7). **OQ-2** X-9 items (owner). **OQ-3** Re-audit 2.1 (DEC-8).
- **OQ-4** `Max per day`, `--max-live`, `--stale-hours` (defaults 3, 2, 2 h) and the hourly tick.
