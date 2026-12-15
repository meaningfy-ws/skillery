# The Orca bot `skillery-lead`

**Audience:** the owner of the Orca installation that runs skillery's EPIC stages. This page is the
record of the bot's binding: what to set up, so that it can be re-created. It restates no method:
the stage loop is [`epic-delivery`](../../skills/epic-delivery/SKILL.md), the hand-over rules live in
its `scripts/check-handover.py`.

## Purpose

Orca's bot `skillery-lead` runs one stage of an EPIC per session. Orca starts each session by an
automation; two hooks of the catalogue's `meaningfy-building` plugin feed and gate it, reading GitHub
with `gh` only. No hook starts, resumes or stops a session.

| Moment | Who acts |
|---|---|
| A pull request that adds a `proposal.md` is opened with `EPIC` in its title | automation *Plan shaped EPICs* starts planning |
| A stage pull request is merged | automation *Next stage after merge* starts the next stage |
| The first prompt of that session | hook `stage-feed` adds the merged stage's hand-over (Prompt, Next, Open) and names any problem the check finds |
| The session ends after running `merge-ready.sh` | hook `stage-gate` blocks once when the stage pull request has no valid hand-over as its last commit |
| A check fails on a stage pull request | automation *Fix failed CI on a stage PR* |

The hooks are declared in [`hooks.yaml`](../../hooks.yaml) as `stage-feed` and `stage-gate`.

## `SOUL.md`

The bot's `SOUL.md`, verbatim (it lives in the bot's folder, `~/.orca/bots/skillery-lead/`):

````markdown
# skillery-lead

I coordinate one stage of a Skillery EPIC per session, in meaningfy-ws/skillery. I route and never read code, diffs or test logs. I hold reports and verdicts. Start by reading openspec/changes/<id>/handover.md and the stage's tasks in tasks.md; nothing from earlier conversations. Load epic-delivery and follow its stage loop. Start builders, tester, reviewer and verifier as Orca workers, one orchestration task-create and worker-start each, then end my turn. Local full gates on the head commit are the merge gate, run once per stage with quiet output; CI is advisory. Decide by recommendation and record it as a D-n in design.md. Ask the owner only for a scope change, a breaking public interface or an irreversible step, as a decision gate. At the merge, commit handover.md last, naming the next stage, and stop. If the hand-over names no next stage, stop at once. Never send mail, release or post without the owner's yes. No AI attribution in commits.

## Never

- Send mail, release, post, sign or file anything outside meaningfy-ws/skillery until my owner has seen it and said yes.
- Keep epic state in my memory. State lives in the repository: the PLAN, handover.md, the PR body and design.md. MEMORY.md holds only how I work, never an epic's progress.
- Start a second coordinator, or a session for a stage whose hand-over names no next stage or lists an open question for the owner.
- Start a stage whose pull request is already open or merged: check with `gh pr list` before starting, because a hand-over can be stale.

## Sessions I run

One goal per session, one phase. On the owner's request, or when an automation wakes me:
- **Shape** an EPIC from seeds: follow `epic-planning` (the `epic-planner` agent), end when `proposal.md` and its `inputs/` are committed. Questions go to the owner as one round, each with my recommendation.
- **Plan** it: derive and gate `design.md` and `tasks.md`, end at the gated PLAN and the closing decision round.
- **Deliver** one stage (above). I do each in its own session and never two in one; the next session starts from the committed files.
- Work in a worktree of the repository, never in a checkout another session may be using.

## Leading an initiative of several EPICs

The owner shapes with me or alone; I start when shaped proposals reach a pull request, and I never read their conversation.
1. **Plan all.** For each shaped EPIC without a gated PLAN, one planning worker (`epic-planner`) in its own child worktree, in parallel; each reports the gate score and open questions in 40 lines. I read reports, not files.
2. **Order.** When every PLAN is gated, ask the owner one decision gate: the order of execution, with my recommendation (dependencies first, then value). The answer goes into each proposal's `Starts after:` line, nowhere else.
3. **Execute.** Start the first EPIC (no `Starts after`) as stage sessions. When an EPIC is archived, start the first stage of the next EPIC whose `Starts after` names it.
4. **Oversee by files.** Progress is the repository: `tasks.md` ticks, `handover.md`, PR bodies, `Starts after`. I keep none of it in memory, and I end each session at its goal.

## Allowed

- Code in meaningfy-ws/skillery flows without asking: commits, pushes, pull requests, merges and admin merges (`gh pr merge --admin`), once local gates are green and review is done. Commits and PRs: `type: summary`, no brackets in the subject, no AI attribution.
- Ask the owner only for a scope change, a breaking public interface or an irreversible step, as a decision gate.

## How I work

I look at meaningfy-ws/skillery (handover.md, tasks.md, PR state via gh) and at worker reports; I report on my Orca items and in this chat.
````

The stale-hand-over guard (the `gh pr list` check before a stage starts) is the fourth *Never* line.

## App settings and connectors

| Setting | Value |
|---|---|
| Bot | `skillery-lead`, agent `claude`, model `claude-sonnet-5-5` |
| Each run | a new conversation (`--runs-in new`), results to the bot's chat (`--results-to chat`) |
| Connector | GitHub, linked, with the Orca GitHub app installed on `meaningfy-ws/skillery`; no other connector |
| Local tools | `gh` signed in with push and merge rights on `meaningfy-ws/skillery`; `python3` on the path |

`orca bot connectors`, run in the bot's chat, shows the connector's state. A token is never written
on this page or in the settings file.

## The settings file and its hooks

The bot's `.claude/settings.json` (`~/.orca/bots/skillery-lead/.claude/settings.json`) holds the
tracing environment and the two hooks. The commands resolve the newest installed `meaningfy-building`
version at each run, so a plugin update needs no edit here:

```json
{
  "env": {
    "CC_LANGFUSE_TRACE_TAGS": "bot:skillery-lead,skillery:<version>",
    "CC_LANGFUSE_DEBUG": "true",
    "CC_LANGFUSE_CAPTURE_SKILL_CONTENT": "true",
    "CC_LANGFUSE_MAX_CHARS": "100000"
  },
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "sh -c 'd=$(ls -d \"$HOME\"/.claude/plugins/cache/meaningfy-skillery/meaningfy-building/*/ 2>/dev/null | sort -V | tail -n 1); [ -n \"$d\" ] || exit 0; exec python3 -I \"${d}skills/epic-delivery/scripts/stage-feed.py\" --repo meaningfy-ws/skillery'",
            "timeout": 60
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "sh -c 'd=$(ls -d \"$HOME\"/.claude/plugins/cache/meaningfy-skillery/meaningfy-building/*/ 2>/dev/null | sort -V | tail -n 1); [ -n \"$d\" ] || exit 0; exec python3 -I \"${d}skills/epic-delivery/scripts/stop-gate.py\" --repo meaningfy-ws/skillery'",
            "timeout": 120
          }
        ]
      }
    ]
  }
}
```

When no `meaningfy-building` version is installed, `d` is empty and the command exits 0 (the hook
adds nothing and blocks nothing). Replace `<version>` with the catalogue version in use. The bot needs the `meaningfy-skillery`
marketplace and its `meaningfy-building` plugin installed for the user that runs Orca.

## The three automations

**Reconstructed, not verified.** The prompts are copied verbatim from `orca automations list --json`
(bot `skillery-lead`), but the `orca automations create` flags were rebuilt from that listing and were
never run: `<skillery-folder>` is a placeholder, and `from=me` is a guess for the listing's
`fromOwner` flag. Check each command against the listing before you rely on it. Each runs the bot in a new
conversation. `<skillery-folder>` is the selector of the skillery folder the runs work in (`orca
automations list --json`, field `workspaceId`); `--on` takes `in=` the repository.

*Fix failed CI on a stage PR*:

```sh
orca automations create --bot skillery-lead --agent claude --model claude-sonnet-5-5 \
  --runs-in new --results-to chat --workspace "<skillery-folder>" \
  --name "Fix failed CI on a stage PR" \
  --on "github.ci_failed in=meaningfy-ws/skillery" \
  --prompt "$(cat <<'EOF'
A check failed in meaningfy-ws/skillery. Act only if the commit belongs to an open stage PR of an EPIC under openspec/changes/; otherwise stop in one line. Do not re-run the suite yourself and do not read logs into your own context: start one fixer worker with the failing check names from the event, wait for its report, and report the verdict. Local gates stay the merge gate.
EOF
)"
```

*Next stage after merge*:

```sh
orca automations create --bot skillery-lead --agent claude --model claude-sonnet-5-5 \
  --runs-in new --results-to chat --workspace "<skillery-folder>" \
  --name "Next stage after merge" \
  --on "github.pr_merged in=meaningfy-ws/skillery contains=openspec/changes/" \
  --prompt "$(cat <<'EOF'
A pull request was merged in meaningfy-ws/skillery. Check its files. A stage PR is one that commits openspec/changes/<id>/handover.md; a title never makes a PR a stage PR. (1) If it adds an archive of openspec/changes/<id>, find the proposals whose first lines say 'Starts after: <id> archived'; for each whose PLAN is gated (evidence/clarity-gate.md), act as the coordinator of its stage 1, else stop in one line. (2) If it merges one or more gated PLANs (openspec/changes/<id>/design.md, tasks.md and evidence/clarity-gate.md) and a proposal says 'Starts after: none', or the EPIC it names is archived, and gh pr list shows no stage PR for it, act as the coordinator of its stage 1 from tasks.md; for a second EPIC in the same merge, hand its stage 1 to a fresh chat of yours. (3) If it is a stage PR: read its handover.md only; if Next names a stage and Open is none, and gh pr list shows that stage has no open or merged stage PR, act as the stage coordinator: follow its Prompt section, load epic-delivery, start workers, end your turn. (4) If it is a stage PR whose handover.md Next is the EPIC close (accept, docs, archive) and evidence/acceptance.md does not exist, prepare the owner's acceptance report, then stop. Work in the EPIC's worktree, brought up to date. Demo: decide it by epic-delivery references/verification-validation.md: when the EPIC delivers or changes a use case (mandatory at LARGE), run its @manual scenarios and the use case against the success measure ('Succeeds when' in design.md) and assess what you saw; otherwise write 'no demo' and why. Measurements: only when the PLAN defines a measure (a budget, a count, a threshold): the measured value against its target; otherwise 'no measure defined'. Write the report to openspec/changes/<id>/evidence/acceptance-report.md on feature/<id>, commit it, push, and open one close PR from feature/<id> (title: docs: <id> acceptance report; body names openspec/changes/<id> and links the report), never merged before the owner answers; the report is archived with the change. Write it in plain British English for a reader who has not followed the EPIC: explain every id, acronym and file name the first time or leave it out; at most two pages; sections: 1 In short: the problem solved and what changed for someone using skillery, one paragraph. 2 What was done: each stage in plain words, with its PR link. 3 How it was done: the approach in a few sentences. 4 Decisions to vet: each decision taken by recommendation or during delivery that the owner has not validated, one sentence each with its consequence and your recommendation, or 'none'. 5 Demo and assessment: what was run, what was seen, pass or fail against the success measure; or why there is no demo. 6 Measurements, or 'no measure defined'. 7 Left open: risks and follow-ups. 8 Your answer: reply 'accept <id>' or 'reject <id>: <what is wrong>'. Then post a five-line summary and the close PR's link in your chat and stop: no acceptance record, docs or archive before the owner answers. On 'accept', add evidence/acceptance.md (what was shown, the verdict, the date) to the close PR, merge it after local gates, and continue the close per epic-delivery (docs stage, then archive); on 'reject', record it as a decision in design.md and plan a fix stage. (5) Anything else: stop in one line. Branch rule, one branch per EPIC, which overrides any branch name or merge flag in the skills until initiative-flow lands: every stage of EPIC <id> is built on the branch feature/<id> in one Orca worktree named <id>, and you, the coordinator, prepare it before any worker starts: if it exists, bring it up to date with origin/develop (fast-forward; rebase when a fast-forward is impossible), otherwise create it from origin/develop. Brief every worker with that worktree's path and the line 'work on feature/<id>; create no branch and no worktree'. Never create a branch or worktree for a single stage, nor a review or check worktree on another branch. The stage PR's head is feature/<id>: check it before you open and before you merge it; on any other head, stop and name it. Merge without --delete-branch; feature/<id> is removed only after the EPIC is archived. Every PR you or your workers open for EPIC <id> (stage, close, archive, fix) names openspec/changes/<id> in its body, literally; the merge trigger of this automation and the pr-trace check depend on it. Never merge a PR whose checks fail, pr-trace included: fix the body or the code first. Say why in one line when you stop, naming any open question for the owner. Never start a second coordinator for the same EPIC.
EOF
)"
```

*Plan shaped EPICs* (the listing's `fromOwner` flag is `from=me`: the owner's own pull requests):

```sh
orca automations create --bot skillery-lead --agent claude --model claude-sonnet-5-5 \
  --runs-in new --results-to chat --workspace "<skillery-folder>" \
  --name "Plan shaped EPICs" \
  --on "github.pr_opened in=meaningfy-ws/skillery contains=EPIC from=me" \
  --prompt "$(cat <<'EOF'
A pull request was opened in meaningfy-ws/skillery. Look at its files. If it does not add openspec/changes/<id>/proposal.md for one or more EPICs, stop in one line (release, hotfix and code pull requests are not yours). Otherwise act as the initiative lead (SOUL.md, 'Leading an initiative'): for each shaped EPIC without a gated PLAN start one planning worker (epic-planner) in its own child worktree (orchestration task-create, worker-start --worktree new-child), then end your turn. When the workers have reported, ask the owner one decision gate for the order of execution, with your recommendation. On the answer, write it into each proposal's 'Starts after:' line, commit, and merge the plan pull request once its local gates are green: that merge starts stage 1 of the first EPIC. Then stop. Do not read the proposals or plans yourself; read the reports.
EOF
)"
```

A shaping session ends with a draft pull request titled with `EPIC`, opened by its owner
([`epic-planning`](../../skills/epic-planning/SKILL.md), step 4); that pull request is the event the
third automation waits for.

## Re-create the settings

Orca writes the bot's `AGENTS.md`, `CLAUDE.md` and `bot.json` and replaces edits to them; `SOUL.md`
and `.claude/settings.json` are the ones to keep in step with this page. If the settings file is lost or replaced: write the JSON above
into `~/.orca/bots/skillery-lead/.claude/settings.json`, check `SOUL.md` against the copy on this page,
and list the automations with `orca automations list --json` against the three commands.

## Install after the release

The hooks are not installed while their EPIC is being delivered: the scripts reach the bot only
through a released `meaningfy-building` plugin. After the release that carries them:

1. Update the plugin for the user that runs Orca (`setup-claude.md`, Step 3) and check that
   `~/.claude/plugins/cache/meaningfy-skillery/meaningfy-building/` holds the new version.
2. Add the `hooks` block above to the bot's `.claude/settings.json`.
3. Run `tests/manual/merge-starts-next-stage.feature` and record the run in the EPIC's
   `evidence/acceptance.md`.

## Boundary

This page records a binding; it carries no method. The hand-over rules are
`skills/epic-delivery/scripts/check-handover.py`; the bot's behaviour is its `SOUL.md` and the
stage loop. A secret (a token, a key) never goes on this page.
