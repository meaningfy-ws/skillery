# Harness spike: skillery 5.3.0 on Codex and Antigravity

2026-12-25. Version tested: **5.3.0** (`releases` at `fb55703a`). CLIs: Codex 0.180.0, Antigravity
(`agy`) 1.6.4, both freshly installed. **Neither is signed in, so no skill was run by a model.**
Everything below is what the CLIs report offline. "Not run" means blocked by the sign-in.

## Codex

| Question | Result |
|---|---|
| Install, `npx skills add` | **Works.** 67 skills copied to `<project>/.agents/skills`, identical to the release. No agents, no hooks. |
| Install, own plugin route | **Works on the Claude marketplace as it stands.** All 9 bundles are listed; `meaningfy-core` and `meaningfy-building` were installed to `~/.codex/plugins/cache/`. |
| Are the skills listed? | **Yes, by name only.** Codex leaves descriptions out of the prompt by default (feature `omit_skill_descriptions`, on). |
| Listed with descriptions switched on | With `--disable omit_skill_descriptions`: 67 skills alone, 41 descriptions whole and 26 cut. With the 2 plugins as well (109 entries), all cut to 136 characters or fewer, which removes the trigger phrases of `clarity-gate` and `epic-delivery`. |
| `clarity-gate` fires and follows its steps | **Not run.** The model would have only the name to go on. The skill itself names no Claude tool, path or model. |
| `epic-delivery` loads | Found and listed. **Run: not run.** |
| Breaks first | **Named agents.** The plugin copies the 8 agent files of `meaningfy-building`, but none appears in the prompt. Codex documents TOML agents in `.codex/agents`. The skill names `implementer`, `code-reviewer` and `verifier`. |
| Hooks | All 6 hooks of `meaningfy-core` are registered, paths resolved, but **`untrusted`**: Codex documents that they do not run until the user approves them. |
| `disable-model-invocation` | **Ignored.** `rule-steward` and `session-retrospective` are listed for the model like any other skill. |
| By hand today | Switch descriptions on, install only the bundles needed, approve the hooks, and write the agents as TOML or tell the lead to use generic subagents. |

## Antigravity

| Question | Result |
|---|---|
| Install, `npx skills add` | **Files land** in `<project>/.agents/skills` (67), the folder its documentation names. That `agy` reads them was not seen. |
| Install, own plugin route | **Works from a local clone, per bundle**, converting the Claude plugin to `~/.gemini/config/plugins/`. The release folder itself is refused by its checker (no `plugin.json`). |
| Are the skills listed? | **Yes, as counts:** its checker finds 18 skills in core and 20 in building. |
| `clarity-gate` fires and follows its steps | **Not run.** |
| `epic-delivery` loads | Installed and counted. **Run: not run.** |
| Breaks first | **Named agents: all 10 are skipped**, although the installer prints them as installed. Reason given: `Invalid model tier sonnet` (or `opus`). |
| Is that the only fault? | On a scratch copy of building with `model: inherit`, all 8 agents pass the checker. The Claude tool names pass it too, but the documentation warns that an unknown tool name can hang a subagent. |
| Hooks | **0 loaded, no warning at install.** With one `hooks.json` put at the plugin root by hand, the checker says `Bash` never matches (it wants `run_command`) and `${CLAUDE_PLUGIN_ROOT}` is not set. |
| By hand today | Clone the release, install each bundle, change the model in each agent, map the tool names. Do without the hooks. |

## Both harnesses, read from the skill text

- **The `mark:` line** is plain text, so any model can write it. Its reader, the navigator mod, was
  not installed; the earlier report found that it runs only in Claude Code.
- **Tool names:** `epic-delivery` mentions `Edit` and "the Agent tool" in `team-and-briefs.md`, and
  `sonnet` or `opus` in its team table, workflow file and hand-over template.
- **References:** the skill's own `references/`, `assets/` and `scripts/` arrive complete. Two links
  point to `docs/modules/...` pages that are not installed, and `stage-loop.md:125` calls
  `skills/epic-delivery/scripts/quiet-gate.sh`, a path that exists only in the skillery repository.

## Does the SMALL estimate for "skills only" hold?

**Yes for installing; not yet proven for triggering.** Both layouts work without a change to
skillery. The risk is Codex's name-only list: if skills do not fire from their names, the install
page must include that setting and advise installing few bundles. That still looks SMALL to me.
`epic-delivery` is not a "skills only" skill: it needs agents, which is the MEDIUM scope.

## What the owner must do

Run these two commands in a terminal and finish each sign-in in the browser. Any terms shown are the
owner's to accept. The credentials stay in the throwaway home, which a reboot may clear.

```sh
/tmp/harness-spike/run.sh codex login              # a ChatGPT account
/tmp/harness-spike/run.sh agy login --no-browser   # a Google account; paste the code back
```

What then remains: one `clarity-gate` run and one `epic-delivery` run per harness, on a toy spec.

## Files written

- Everything the installs wrote is under `/tmp/harness-spike` (1.1 GB): I set `HOME` to a folder
  there. To remove it all: `rm -rf /tmp/harness-spike`.
- Outside `/tmp`: this report, and npm's usual cache and log entries in `~/.npm` from two version
  lookups. No `~/.codex`, `~/.gemini` or shell profile was created or changed.
- No process was left running. No prompt reached a model. A signed-out `agy -p` started a Google
  sign-in and was stopped by a timeout.

## Not checked

- Any model behaviour: triggering, following the steps, writing the `mark:` line, delegating.
- Whether the hooks work in Codex once trusted, and whether its shell and edit tools match `Bash`
  and `Edit`.
- `agy plugin import claude`, the other 7 bundles as plugins, and Gemini CLI.
- The Codex documentation was read through a summarising fetcher. The Codex rows come from the CLI,
  except the TOML agent format and the hook approval rule.
