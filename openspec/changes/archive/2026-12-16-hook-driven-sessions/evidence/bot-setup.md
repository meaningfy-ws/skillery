# Evidence: the `skillery-lead` bot as set up on 2026-12-14

What was done before this EPIC was shaped, recorded so it can be recreated and checked. No secret is
held here. State of the setup is outside the repository (`~/.orca/`, Orca's automation store); the
binding page of DEC-7 will replace this record as the home.

## Checks run, and what they showed

| Check | Command | Result |
| --- | --- | --- |
| Orca runtime reachable | `orca status --json` | app running, Orca 1.4.306, runtime ready |
| Orchestration enabled | `orca orchestration run-list --json` | answers (one legacy run, inspect only) |
| Agents installed | `orca agent installed --json` | claude, claude-agent-teams, opencode, hermes; **no codex** |
| Bot exists | folder `~/.orca/bots/skillery-lead/` | `bot.json` name `skillery-lead`, agent `claude`, no members |
| Bot creation route | Orca docs, `orca --help` | GUI only (Bots, then +); the CLI has no `bot create` and no bot list |
| Event names | `orca automations trigger-options` | `github.pr_merged`, `github.ci_failed`, `github.ci_finished`, `slack.*`, `linear.*` |
| Automations saved | `orca automations create ... --json` | two saved, repo resolved to a GitHub id (the Orca GitHub app is installed) |

Not run: any automation firing, the bot's connectors (`orca bot connectors` only runs from a bot's chat),
a stage delivered by the bot. The setup is therefore saved, not proven.

## The bot

- Name `skillery-lead`, agent Claude, model Sonnet (set on each automation: `claude-sonnet-5-5`).
- `SOUL.md` is the owner's purpose text plus a `Never` and an `Allowed` section. Orca's default
  `Never` section ("change nothing until the owner says") was replaced, at the owner's request, because it
  would have stopped the bot at its first commit.
- Allowed, by the owner (2026-12-14): commits, pushes, pull requests, merges and admin merges
  (`gh pr merge --admin`) in `meaningfy-ws/skillery`, once local gates are green and review is done.
- Never: mail, release, post, sign or file outside the repository without the owner's yes; epic state in
  `MEMORY.md`; a second coordinator; a stage whose hand-over names no next stage or lists an open question;
  a stage whose PR is already open or merged (`gh pr list` first).
- Orca-written files `AGENTS.md`, `CLAUDE.md` and `bot.json` are not edited (Orca replaces them).
- App settings the owner confirmed: Look around off, Memory upkeep weekly, Sonnet.

## The two automations

Both: bot `skillery-lead`, `--agent claude --model claude-sonnet-5-5 --runs-in new --results-to chat`.

1. **Next stage after merge**, `--on "github.pr_merged in=meaningfy-ws/skillery"`. Prompt: stop in one line
   unless the merged PR is a stage PR of an EPIC with a `handover.md`; if its Next names a stage and Open is
   none, act as that stage's coordinator (Prompt section, `epic-delivery`, workers, end the turn); never a
   second coordinator for one EPIC.
2. **Fix failed CI on a stage PR**, `--on "github.ci_failed in=meaningfy-ws/skillery"`. Prompt: act only on
   an open stage PR of an EPIC; start one fixer worker with the failing check names; no suite re-run and no
   logs in its own context; local gates stay the merge gate.

3. **Plan shaped EPICs** (added later the same day, at the owner's request),
   `--on "github.pr_opened from=me in=meaningfy-ws/skillery contains=EPIC"`. Prompt: stop in one line unless
   the PR adds `openspec/changes/<id>/proposal.md`; otherwise act as the initiative lead: one `epic-planner`
   worker per shaped EPIC without a gated PLAN, each in a child worktree, then end the turn; when they have
   reported, one decision gate for the order of execution, written into each proposal's `Starts after:`.
   Outside the scope of this EPIC (DEC-7's page will list it): the EPIC ships hooks and docs, the bot setup
   is configuration. `contains=EPIC` is untested: it is not known which PR text Orca matches.

Automation 1 was edited the same day, twice: when a merge archives an EPIC, it starts stage 1 of the EPIC
whose proposal says `Starts after: <id> archived`; and, closing a gap found by tracing the chain (a stage
coordinator starts from a `handover.md`, which does not exist before stage 1), a merge of a gated PLAN
whose proposal says `Starts after: none` (or whose predecessor is archived) starts stage 1 from
`tasks.md`. It checks `gh pr list` before starting any stage. Automation 3 now ends by merging the plan
pull request after the owner's ordering answer, once its local gates are green; that merge is what
starts stage 1.

Chain, as configured and not yet run: shaping PR opened (3), planners, ordering gate, plan PR merged
(1, stage 1), stage PRs merged one by one (1, hand-over), archive merged (1, next EPIC).

`SOUL.md` gained *Sessions I run* and *Leading an initiative of several EPICs* (plan all, ask the order, execute,
oversee by files). The lead is a sequence of short sessions linked by files, not one long session (handbook,
rule 2); `epic-planning` keeps the order in each proposal's `Starts after:`, not in a plan file.

Known cost: Orca cannot filter by file path, so every merged PR and every failed check starts one short
Sonnet session that stops in a line when it is not an EPIC stage.

## Findings that shaped the EPIC

- The `stage-sessions` EPIC left "no Orca binding, triggers or runtime field" as a later EPIC; this is it.
- No code reads `handover.md` at session start; `check_handover` exists only in tests.
- `docs/environment/navigator.md` says "there is no button" and still says a stage merge offers no fresh
  session, which `stage-sessions` DEC-2 reversed.
- The shared working tree was switched to `hotfix/4.1.2` by a release session while this was shaped; the
  EPIC moved to its own worktree (`as-hook-driven-sessions`) and nothing was written to the release tree.
