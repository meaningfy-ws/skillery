# Q&A record: orca-binding

Secondary, preserved, never groomed. The owner was away ("ask me nothing, I trust your decisions");
under R-0027 every question was answered by the planner's recommendation, to be validated by the
owner (`tasks.md`, Open todos, R-0012). Cross-cutting decisions X-1 to X-10
(`../../economy-rules/inputs/cross-cutting-decisions.md`) are binding and are cited, not re-asked.

## Inputs read (2026-12-15)

- `proposal.md` (SLICED, "Open for shaping"); `specs/orca-runtime/spec.md` (stub, one requirement).
- `../economy-rules/inputs/`: `seeds/token-economy-handbook-2026-12-14.md` (Role of Orca, End-to-end
  workflow, Iteration contract, R1, R2, C5, Where workflows live, Hooks), `reaudit-2026-12-15.md`
  (item 2.1 PARTIAL: the lead commits), `slicing-qa.md` (Q-1: Orca in the MVP, owner),
  `cross-cutting-decisions.md` (X-6, X-7, X-8, X-9, X-10).
- `../workflow-contract/` `proposal.md`, `design.md` (DEC-4 trigger enum, D-6 `apply` →
  `merge`, RISK-4); `../agent-contract/design.md` (D-4 Goal and Stop lines); `../scenario-runner/design.md`
  (D-2 dated approval rows, D-13 stage order without a row); `../lint-contract/design.md` (check contract).
- `docs/development/roadmap.md`; `skills/epic-delivery/` `SKILL.md` (Sessions, Authority, Unattended),
  `references/stage-loop.md`, `assets/templates/handover.md`, `scripts/merge-ready.sh`;
  `tests/test_handover.py`, `tests/test_merge_ready.py`; `openspec/specs/merge-policy/spec.md`
  ("An unattended escalation stops the stage"); `skills/guardrails/SKILL.md` §5 (lead model);
  `skills/guardrails/assets/session-thresholds.json`; `mods/navigator/lib/protect.ts` (refuses a
  `/navigator` verb sent by `orca orchestration send`); `tests/features/workflow-engine-orca-demo.feature`.
- Orca facts, only from the installed CLI 1.4.306: `orca --help`, `orca automations create --help`,
  `orca orchestration worker-start --help`, `orca orchestration gate-create --help`,
  `orca skills get orca-cli` (with `references/automations.md`, `references/bots.md`) and
  `orca skills get orchestration` (with `references/messaging-and-gates.md`). No Orca run was made.

## Orca facts verified in the CLI's own help and skill guides

| Id | Fact | Source |
|---|---|---|
| F-1 | `automations create` takes `--trigger <preset\|cron\|rrule>` or `--on "<source>.<event>"`; `--on` is **bots only** | `automations create --help` |
| F-2 | `--precheck <command>` runs **only before scheduled runs**; exit 0 continues, any other exit, error or timeout (default 60 s) skips, recorded as `skipped_precheck`; `automations run` bypasses it | same; `references/automations.md` |
| F-3 | A project automation takes `--provider <agent>`, `--repo` (a new worktree per run) and `--base-branch`; `--extra-agent-args` accepts only model, effort and a few safe options | `automations create --help` |
| F-4 | `github.pr_merged` and `github.ci_failed` exist as bot event rules; they need an Orca Cloud that sends them and a GitHub connector the owner sets up; `--results-to thread` (the default for event-only rules) posts on the pull request | `references/automations.md` |
| F-5 | `worker-start` takes `--spec-file`, `--worktree current\|new-child\|…`, `--agent <id>`, `--model`, `--effort`; no option names an agent definition file | `worker-start --help` |
| F-6 | A coordinator ends its turn and is woken by `worker_done`, `ask` or an escalation; it never polls | `orchestration` skill |
| F-7 | `gate-create --task --question [--options]` blocks one task; `gate-resolve`, `gate-list` exist | `gate-create --help`, `orca --help` |
| F-8 | `serve` (headless runtime), `environment add` (pairing code) and `worker-start --on <server>` exist for a remote Orca | `orca --help`, `worker-start --help` |
| F-9 | A skill's loader prints its base directory; the bundle holds `agents/<name>.md` two levels up | this session's `epic-planning` load; `ls` of the plugin cache |

## Assumptions (not verified; the spike checks them)

- **A-1** Orchestration must be switched on under Settings → Experimental (handbook, from orca.dev).
- **A-2** A coordinator woken after a gate is resolved (F-7 does not say who is woken).
- **A-3** The precheck's working directory: unknown, so the scripts take the repository as an argument.
- **A-4** `--model sonnet` (an alias) is accepted by `worker-start` for Claude; else a full id.
- **A-5** A worker that is told "follow this agent body" behaves as that agent; tool limits in the
  agent's frontmatter are not enforced (F-5).
- **A-6** Claude Code hooks, so the navigator and Skillery's mods, run unchanged in Orca workers (handbook, Hooks).
- **A-7** "Look around" and "Memory upkeep" bot settings (handbook): irrelevant here, no bot is used.

## Questions and decisions (one concern each; decided by recommendation)

| Q | Concern | Recommendation taken | Rejected | Recorded as |
|---|---|---|---|---|
| Q-1 | Appetite after shaping | MEDIUM: one methodology (`epic-delivery`), the developer's machine, local automations | LARGE across every bundle with a server | DEC-3 |
| Q-2 | Where the binding lives | In `epic-delivery`: `references/orca-runtime.md`, `scripts/orca/` | A mod (mods are Claude Code hooks; Orca is not a hook); a new runtime bundle (a boundary move); every bundle now | DEC-4 |
| Q-3 | What starts the next stage | A scheduled project automation with a deterministic precheck, local (F-1, F-2, F-3) | A bot rule on `github.pr_merged` (F-4: Orca Cloud, a GitHub connector, a post on the PR: the owner's, X-9) | DEC-5 |
| Q-4 | Where the next stage is read | `## Next` "task n.m" of `handover.md` on the base branch (format `test_handover.py` already enforces) and that task open in `tasks.md` there | A new `next-stage:` field; a workflow schema extension (workflow-contract RISK-4 not triggered) | DEC-6 |
| Q-5 | The failed-check fixer | Deferred: under `merge-on: local-gates` CI is advisory and the nightly run already files an issue; the precheck refuses a stage on a red base head instead | An event-started fixer session (a new session type: a method change, a no-go) | DEC-7 |
| Q-6 | Builders commit (re-audit 2.1) | No: the lead commits, as today | Workers commit on the stage branch (a method change) | DEC-8 |
| Q-7 | How a worker plays an agent | Spec = the agent's body (frontmatter dropped) + the brief; model from the agent's tier; one worker per task in the stage worktree, sequential; read-only workers in one batch | A relay worker that spawns the subagent (two setups per task); a tester in `new-child` (later) | DEC-9 |
| Q-8 | Escalations | The unattended rule stands; under Orca the question also opens a decision gate on its task; tasks that do not depend on it go on; the merge waits | A gate instead of the `handover.md` note (DEC-2) | DEC-10 |
| Q-9 | Model spend | Spike and acceptance demo each wait for a dated owner row in `inputs/approvals.md` (X-7) | Running them on the subscription unasked | DEC-11 |
| Q-10 | If the automation does not fire | Additive: the session-end line with the Prompt stays; the developer starts the session as today | Removing today's line | DEC-12 |
| Q-11 | Spike go or no-go | Go when S-2, S-3 and S-6 hold; S-5 failing drops the gate path only; no-go re-shapes the EPIC | Building first, spiking later | DEC-13 |
| Q-12 | Remote server, Codex, outward channels | Out; open owner items (X-9) | Choosing now | X-9 |

## Test scenarios the EPIC must prove (interview, answered by recommendation)

1. A merged stage whose note names an open task starts exactly one coordinator; a second tick starts none.
2. A note only on the feature branch, a ticked task, an archived change or a red base head starts nothing.
3. A worker spec holds the agent body without frontmatter and the brief; a missing agent file is an error.
4. The rendered automation is a local project automation: no `--bot`, `--on` or `--results-to`.
5. In a stage under Orca the lead ends its turn after starting a worker and is woken by `worker_done`
   (`@manual`); a read-only worker that leaves the tree dirty stops the stage (`@manual`).
6. An unattended question opens a gate, independent tasks go on, nothing merges while it is open (`@manual`).

## Invariants (by recommendation)

INV-1 one coordinator per repository, change and stage; INV-2 no start without a merged note, an open
task and a base head not red; INV-3 the spec carries body and brief; INV-4 the automation never
leaves the machine through Orca's results. Rows in `design.md#invariants`.

## Risks (by recommendation)

RISK-1 orchestration changes under us (experimental, A-1); RISK-2 a pasted agent body grants all
tools (A-5); RISK-3 the precheck path breaks on a plugin update and runs skip silently; RISK-4 a
crashed session holds its claim; RISK-5 no approval row while the owner is away. In `design.md#risks`.
