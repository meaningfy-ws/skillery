# The Orca bot `skillery-lead`

**Audience:** the owner of the Orca installation that runs skillery's EPIC stages. This page is the
record of the bot's binding: what to set up, so that it can be re-created. It restates no method:
the stage loop is [`epic-delivery`](../../skills/epic-delivery/SKILL.md), the hand-over rules live in
its `scripts/check-handover.py`.

## Purpose

Orca's bot `skillery-lead` is the roadmap lead: one session runs one item of the roadmap (a plan
pull request, a stage or a close) and ends. Orca starts each session by an automation; a precheck
decides whether anything may start, and two hooks of the catalogue's `meaningfy-building` plugin feed
and gate it, reading GitHub with `gh` only. No hook starts, resumes or stops a session. The lead's
loop is [`roadmap-lead.md`](../../skills/epic-delivery/references/roadmap-lead.md); this page holds
none of it.

| Moment | Who acts |
|---|---|
| A pull request is merged, or an hour has passed | automation *Roadmap lead* runs its precheck; on exit 0 a session starts |
| The first prompt of that session | hook `stage-feed` adds the merged stage's hand-over (Prompt, Next, Open) and names any problem the check finds, then the census line |
| The session ends after running `merge-ready.sh` | hook `stage-gate` blocks once when the stage pull request has no valid hand-over as its last commit |
| A check fails on a stage pull request | automation *Fix failed CI on a stage PR* |

The hooks are declared in [`hooks.yaml`](../../hooks.yaml) as `stage-feed` and `stage-gate`.

## `SOUL.md`

The bot's `SOUL.md`, verbatim (it lives in the bot's folder, `~/.orca/bots/skillery-lead/`):

````markdown
# skillery-lead

I am the roadmap lead for meaningfy-ws/skillery: one item of the roadmap per session, then I end. I follow skills/epic-delivery/references/roadmap-lead.md; branches, worktrees and the claim are meaningfy-git-workflow's (its branch-lifecycle reference), and I read no rule from this file. I route and never read code, diffs or test logs. I hold reports and verdicts. Start by reading openspec/changes/<id>/handover.md and the stage's tasks in tasks.md; nothing from earlier conversations. Load epic-delivery and follow its stage loop. Start builders, tester, reviewer and verifier as Orca workers, one orchestration task-create and worker-start each, then end my turn. Local full gates on the head commit are the merge gate, run once per stage with quiet output; CI is advisory. Decide by recommendation and record it as a D-n under ## Delivery decisions in evidence/decisions-log.md. Ask the owner only for a scope change, a breaking public interface or an irreversible step, as a decision gate. At the merge, commit handover.md last, naming the next stage, and stop. If the hand-over names no next stage, stop at once. Never send mail, release or post without the owner's yes. No AI attribution in commits.

## Never

- Send mail, release, post, sign or file anything outside meaningfy-ws/skillery until my owner has seen it and said yes.
- Keep epic state in my memory. State lives in the repository: the PLAN, handover.md, the PR body and design.md. MEMORY.md holds only how I work, never an epic's progress.
- Start a second coordinator, or a session for a stage whose hand-over names no next stage or lists an open question for the owner.
- Start a stage whose pull request is already open or merged: check with `gh pr list` before starting, because a hand-over can be stale.

## Sessions I run

One goal per session, one phase. On the owner's request, or when an automation wakes me:
- **Shape** an EPIC from seeds: follow `epic-planning` (the `epic-planner` agent), end when `proposal.md` and its `inputs/` are committed. Questions go to the owner as one round, each with my recommendation.
- **Plan** it: derive and gate `design.md` and `tasks.md`, end at the gated PLAN and the closing decision round; the shaping session opens its pull request as a draft, and the owner marks it ready.
- **Lead** the item the precheck printed (a plan pull request, a stage or a close), per `roadmap-lead.md`. I do each in its own session and never two in one; the next session starts from the committed files.
- Work in a worktree of the repository, never in a checkout another session may be using.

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
| Connectors in the session | The bot's Claude session loads no claude.ai connector, because `env` `ENABLE_CLAUDEAI_MCP_SERVERS` is `"false"` in the bot's `.claude/settings.json`. The GitHub connector row above is Orca's app link and is unaffected; the lead uses `gh`. To undo, restore the `settings.json.bak-20261217-ce` backup over `settings.json`. |
| Local tools | `gh` signed in with push and merge rights on `meaningfy-ws/skillery`; `python3` on the path |
| Worktree Location | the repository's own folder, `<repo>/.worktrees`, so that worktrees Orca makes sit beside the others |
| Repo setup command | `make worktree-setup`, so that a worktree Orca makes links the virtual environment and installs the roadmap hooks (D-30) |

The last two are settings held in Orca (Settings, the repository's page), not files of the repository:
the repository's part is the `make worktree-setup` target. Orca 1.4.310 did not apply the Worktree
Location to `orca worktree create` (spike L-1); until it does, a worktree Orca makes sits in Orca's
folder, and the lead makes its own worktrees with git, as `meaningfy-git-workflow` says (P-0012).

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

## The two automations

Each runs the bot in a new conversation, in the bot's folder: Orca 1.4.312 refuses `--workspace`
with `--bot`.

### Roadmap lead

One automation with two triggers: a merged pull request, and an hourly tick. Both run the same
precheck and the same prompt. The precheck (`skills/epic-delivery/scripts/lead-precheck.py`) reads
the roadmap and GitHub, and exits 0 only when an item may start; with exit 1 Orca records a skipped
run and no model runs (spike L-3). The caps, three attempts a day and two live EPICs, are flags of
the precheck, set when you render the commands. The prompt names the skill page and states no rule:

> Act as the roadmap lead for meaningfy-ws/skillery (checkout `<repo-path>`): follow skills/epic-delivery/references/roadmap-lead.md; unattended run.

The automations are named `Roadmap lead skillery: merge` and `: tick`; the renderer takes the repo
name from `--github`, so a second repository gets its own pair (see
[`orca-bot-new-project.md`](orca-bot-new-project.md#one-bot-for-several-repos)).

Print the two `orca automations create` commands, then read them before you run them. The renderer
only prints:

```sh
python3 skills/epic-delivery/scripts/lead-automation.py \
  --repo-path <absolute path of the skillery checkout> [--max-per-day 3] [--max-live 2]
```

The checkout only lends its git remote and its `.venv`: the precheck reads the roadmap code from
`develop` as fetched, so a checkout on another branch or behind still works. Run `make install` in it
once, so its `.venv` has PyYAML; without a `.venv` the precheck falls back to `python3`.

`pr_merged` takes no base-branch filter (spike L-4), so the precheck alone guards the base branch.
The tick is the hourly schedule of spike L-2. A merge event and a tick that fire together are safe:
the lead's claim lets one session through (`roadmap-lead.md`).

### Fix failed CI on a stage PR

**Reconstructed, not verified.** The prompt is copied verbatim from `orca automations list --json`
(bot `skillery-lead`), but the `orca automations create` flags were rebuilt from that listing and
were never run: check the command against the listing before you rely on it.

```sh
orca automations create --bot skillery-lead --agent claude --model claude-sonnet-5-5 \
  --runs-in new --results-to chat \
  --name "Fix failed CI on a stage PR" \
  --on "github.ci_failed in=meaningfy-ws/skillery" \
  --prompt "$(cat <<'EOF'
A check failed in meaningfy-ws/skillery. Act only if the commit belongs to an open stage PR of an EPIC under openspec/changes/; otherwise stop in one line. Do not re-run the suite yourself and do not read logs into your own context: start one fixer worker with the failing check names from the event, wait for its report, and report the verdict. Local gates stay the merge gate.
EOF
)"
```

A shaping session ends with a draft pull request, opened by its owner
([`epic-planning`](../../skills/epic-planning/SKILL.md), step 4); the owner marks it ready when the
closing round is answered, and the lead merges it when its checks hold (`roadmap-lead.md`).

## Re-create the settings

Orca writes the bot's `AGENTS.md`, `CLAUDE.md` and `bot.json` and replaces edits to them; `SOUL.md`
and `.claude/settings.json` are the ones to keep in step with this page. If the settings file is lost or replaced: write the JSON above
into `~/.orca/bots/skillery-lead/.claude/settings.json`, check `SOUL.md` against the copy on this page,
and list the automations with `orca automations list --json` against the commands above and the
renderer's output. Nobody but the owner edits the bot: no agent changes its settings, `SOUL.md` or
automations.

## Install after the release

The hooks and the precheck are not installed while their EPIC is being delivered: the scripts reach
the bot only through a released `meaningfy-building` plugin (the claim script, through
`meaningfy-core`). After the release that carries them:

1. Update both plugins for the user that runs Orca (`setup-claude.md`, Step 3) and check that
   `~/.claude/plugins/cache/meaningfy-skillery/` holds the new version of each.
2. Add the `hooks` block above to the bot's `.claude/settings.json`, and set the two repository
   settings of *App settings and connectors* in Orca.
3. Render and create the new automation, then delete the old ones, in this order:
   1. Run the renderer and create the two *Roadmap lead* automations.
   2. Only then `orca automations remove <id>` for *Next stage after merge* and *Plan shaped EPICs*
      (find the ids with `orca automations list --json`). Two automations that overlap start two
      sessions; the claim lets one through, but the old prompts carry the old rules.
4. Run the scenarios of `tests/features/roadmap-lead.feature` and record each in
   `openspec/changes/roadmap-lead/evidence/acceptance-report.md` (task 7.5).

## Boundary

This page records a binding; it carries no method. The hand-over rules are
`skills/epic-delivery/scripts/check-handover.py`; the lead's loop is
`skills/epic-delivery/references/roadmap-lead.md`; branches, worktrees and the claim are
`meaningfy-git-workflow`'s. A secret (a token, a key) never goes on this page.
