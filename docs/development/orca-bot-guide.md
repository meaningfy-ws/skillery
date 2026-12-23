# Working with the skillery bot

**Audience:** a skillery developer who wants an EPIC delivered by the Orca bot `skillery-lead`.
Installing the bot: [`orca-bot.md`](orca-bot.md). A bot for another project:
[`orca-bot-new-project.md`](orca-bot-new-project.md).

Treat `develop` as a job board. You pin work to it. At each trigger, a pull request merged or the
full hour, the bot reads the board, takes the first free job, does it in one session and stops.
It takes nothing that is not on `develop`, and starts no EPIC whose plan pull request you have not
marked ready.

## Who does what

```mermaid
flowchart LR
  subgraph you[You]
    shape[1 Shape] --> plan[2 Plan] --> ready[3 Mark ready]
    answer[answer]
    verdict[accept or reject]
  end
  subgraph bot[The bot, one session per box]
    merge[Merge the plan PR] --> stage[Stage 1 … n<br/>one PR each] --> report[Close PR with<br/>the acceptance report]
    finish[Docs, archive,<br/>branch clean-up]
  end
  ready --> merge
  stage -. a question .-> answer -.-> stage
  report --> verdict --> finish
```

## Your part

`<id>` is the EPIC's short name in kebab case, for example `roadmap-dates`. The method of steps 1
and 2 is the [`epic-planning`](../../skills/epic-planning/SKILL.md) skill's.

| Step | Where | Session | Done when |
|---|---|---|---|
| 1. Shape | branch `feature/<id>` in `.worktrees/<id>` | a new Claude Code session: "Use the epic-planner agent to shape an EPIC from these seeds: …" | `openspec/changes/<id>/proposal.md` and `inputs/` are pushed, the EPIC has an entry in `openspec/roadmap.yaml`, and a draft PR is open |
| 2. Plan | the same branch | a fresh session: "Use the epic-planner agent to plan `<id>`" | `design.md` and `tasks.md` are pushed, `evidence/clarity-gate.md` logs a pass, and `evidence/decisions-log.md` holds `closing round · answered` |
| 3. Mark ready | GitHub | none | `gh pr ready <n>` |

Step 1 starts in the main checkout and ends with the draft PR:

```sh
git fetch origin
git worktree add -b feature/<id> .worktrees/<id> origin/develop
cd .worktrees/<id> && make worktree-setup && claude
# … shaping …
gh pr create --draft --base develop --title "docs: shape the <id> EPIC" --body "openspec/changes/<id>"
```

## What the bot picks up

At each trigger a precheck reads `develop` and the open pull requests and picks at most one item:

1. **A plan PR marked ready**, from `feature/<id>`, its body naming `openspec/changes/<id>`, with
   step 2 done and the EPIC listed in `openspec/roadmap.yaml` outside *Deferred EPICs*. The bot
   merges it.
2. **Else the first EPIC in roadmap order**, *Critical* before *Normal*, with something to start:
   its next stage, its close, or its stage 1 once every EPIC in its `starts_after` is archived. No
   new stage 1 starts while two EPICs are in progress.

It skips an EPIC that is busy: an open PR names it, its worktree has uncommitted changes or another
session working in it, or its hand-over note on `develop` holds an open question. It starts nothing
while the last CI run on `develop` failed, or after three starts that day (UTC).

## When the bot needs you

The bot posts each session's result in its chat in Orca (bot `skillery-lead`). Reply there:

| The bot reports | You write |
|---|---|
| A question, its stage PR back in draft | `answer <id>: <your answer>` |
| The PR `docs: <id> acceptance report` | `accept <id>`, or `reject <id>: <what is wrong>` |
| Your plan PR back in draft, with a comment | nothing: fix what the comment names, then `gh pr ready <n>` |

Everything else it does without asking. Read the merged PRs afterwards.

## Working efficiently

- **Shape several EPICs side by side**, each in its own worktree and session; order them with
  `starts_after`, never by timing.
- **One EPIC per plan PR.** A PR with several EPICs you merge yourself.
- **Settle everything at planning.** In delivery the bot asks only about a scope change, a breaking
  interface or an irreversible step.
- **Keep `develop` green**, and **stay out of a worktree the bot is using.**
- **Three starts a day** across all EPICs: each plan merge, stage or close is one.

## When nothing happens

Ask the precheck what it would pick, without counting a start. In the main checkout, after
`make install` once:

```sh
P=~/.claude/plugins/cache/meaningfy-skillery
b=$(ls -d $P/meaningfy-building/*/ | sort -V | tail -n 1)
c=$(ls -d $P/meaningfy-core/*/ | sort -V | tail -n 1)
.venv/bin/python -I "${b}skills/epic-delivery/scripts/lead-precheck.py" --repo "$PWD" \
  --claim-script "${c}skills/meaningfy-git-workflow/scripts/worktree_claim.py" --peek
```

Exit 0 prints the item. Exit 1 means nothing may start (`base head is red` when CI is why; otherwise
an item is busy, missing or over a cap). Exit 2 names the tool that failed. Past runs, skipped ones
included: `orca automations list`, then `orca automations runs --id <id>`.
