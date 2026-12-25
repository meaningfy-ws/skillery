# Skillery: how tied is it to Orca and to Claude Code?

Read-only analysis of `meaningfy-ws/skillery` at `origin/develop`, commit `eea9af15` (VERSION 5.2.0),
on 2026-12-25. No file of the repository was changed. Counts come from `git grep` and two small
counting scripts kept beside this report (`sweep.py`, `counts.py`). Facts about Codex, Gemini CLI and
Antigravity come from a web lookup of their documentation and source on the same day; section 2.3
says how far to trust them.

## Verdicts in short

1. **Orca: a narrow tie, in one activity.** The method (shape, plan, deliver a stage, close, release)
   runs without Orca today. Only the *unattended roadmap lead* needs it, because its triggers exist
   in one form only: Orca automations. Four sentences in skills and specs also state Orca as the rule
   instead of as one option. Making Orca fully optional is SMALL.
2. **Claude Code: the skills are nearly neutral, everything around them is not.** 53 of 67 skills
   name nothing Claude-specific. The 18 agents, the 6 mods (hooks), the packaging and the whole test
   tooling are Claude Code only, and an active rule (P-0008) says so on purpose. Publishing the
   skills to Codex and to Google's harness is SMALL. Agents and the five plain hooks as well is
   LARGE. Parity including the navigator and tested triggers is HUGE, and I advise against it.

---

## 1. Orca

### 1.1 Where Orca appears

191 tracked files name Orca. 120 are archived changes under `openspec/changes/archive/` (history, not
read one by one). The 71 live files:

| Area | Files | What |
|---|---|---|
| skills | 9 | see 1.2 |
| mods (navigator source) | 5 | plus 5 generated copies under `bundles/` |
| docs pages | 11 | three bot pages, navigation, index, README-level pointers |
| durable specs | 4 | `stage-automation`, `session-navigation`, `branch-lifecycle`, `epic-portfolio-review` |
| rules | 1 | P-0012 |
| tests | 24 | 6 navigator unit tests, 4 feature files, 14 Python tests |
| fixtures | 7 | recorded transcripts and scenario inputs |
| root files | 4 | `README.md`, `Makefile`, `hooks.yaml`, `CHANGELOG.md` |
| tools | 1 | `tools/mod_types.sh` |

No agent file (`agents/*.md`) names Orca. No workflow under `.github/` does. `meaningfy-release`
does not.

### 1.2 Each tie, classified

**Hard: the thing cannot run without Orca**

| Place | Why |
|---|---|
| `skills/epic-delivery/scripts/lead-automation.py` | Prints `orca automations create` commands and nothing else. It is the only renderer of the lead's triggers (a merged pull request, an hourly tick). |
| `skills/epic-delivery/scripts/stage-feed.py` | Acts only on a prompt that holds the marker `[Orca event: GitHub · pr merged`. Anywhere else it prints nothing. |
| `openspec/specs/stage-automation/spec.md` (12 mentions) | Normative: "A stage session SHALL be started only by the Orca bot's automations". It also requires the bot page to hold `orca automations create` commands. |
| `skills/guardrails/assets/requirements.yaml`, requirement C5 | "A bundle runs unattended: ... and an Orca binding for its triggers." A catalogue requirement that names Orca as the only binding. Nothing else cites C5. |
| `hooks.yaml`, intents `stage-feed` and `stage-gate` | Bound to `UserPromptSubmit (bot skillery-lead)` and `Stop (bot skillery-lead)`. They are not in any plugin's `hooks.json`; they are installed by hand in the bot's settings file. |
| `docs/.../development/orca-bot.adoc`, `orca-bot-guide.adoc`, `orca-bot-new-project.adoc` | The only instructions for running the lead unattended. The bot's `SOUL.md` there also tells it to start builders "as Orca workers". |
| `tests/features/roadmap-lead.feature`, `tests/manual/merge-starts-next-stage.feature`, `tests/features/workflow-engine-orca-demo.feature` | Manual acceptance scenarios that say "only a real Orca run shows the whole chain". |
| `tests/test_lead_automation.py`, parts of `tests/test_stage_feed.py` and `tests/test_branch_tools_adversarial.py` | Pin the Orca command line and the Orca marker. They need no Orca to run. |

**Soft: Orca is one option and a plain path exists**

| Place | Plain path |
|---|---|
| `skills/epic-planning/SKILL.md:67` | "the Orca bot merges it once the owner marks it ready". The wording is hard, the practice is soft: any lead session following `roadmap-lead.md`, or the owner, can merge the plan pull request. |
| `skills/epic-delivery/references/roadmap-lead.md:61,72` | "the runtime's decision channel (in Orca, a Needs-you item)". Orca is the example, but no other channel is named, so a user without Orca is left to guess. |
| `skills/epic-delivery/SKILL.md:68` | "Where the Orca bot runs the stages ..." A conditional sentence. |
| `skills/meaningfy-git-workflow/references/branch-lifecycle.md` (4), rule P-0012, spec `branch-lifecycle` | Two worktree makers, git and Orca. The git path (`<repo>/.worktrees/<id>`) is the default one. |
| `skills/meaningfy-git-workflow/scripts/worktree_claim.py:187` | Reads `ORCA_HOOK_AGENT_PID` if set, else `WORKTREE_CLAIM_PID`, else finds the `claude` parent process. |
| `mods/navigator/hook.ts`, `lib/guard.ts`, `lib/strict.ts`, `lib/progress.ts`, `lib/protect.ts` | `ORCA_CHAT_SCRATCH_DIR` only changes the wording of a denial and shows progress as a card; without it the one-line form is used. `protect.ts` also guards the `orca agent send` and `orca orchestration send` commands. Spec `session-navigation` has a scenario "Outside Orca". |
| `tools/mod_types.sh:13` | Orca's folder is one of several places it looks for a type declaration. |
| `Makefile:130` | A comment: `worktree-setup` is "Orca's repo setup hook". The target is plain `make`. |

**Mention: a doc line or an example only**

`README.md` (2 lines), `docs/.../nav.adoc` (3), `development/index.adoc` (4), `workflow-engine.adoc`
(4), `practice/index.adoc`, `work-shaper.adoc`, `token-setup.adoc`, `navigator.adoc` (6),
`CHANGELOG.md` (12), `skills/epic-planning/references/plan-shapes.md:20` (the id `orca-binding` as an
example), the seven fixtures, and the tests that only use `orca-binding` as a change id.

**Orca-free, checked:** `lead-precheck.py`, `stop-gate.py`, `check-handover.py`, `merge-ready.sh`,
`quiet-gate.sh`, `closeout.py`, `census.py`, the stage loop (`references/stage-loop.md`) and the
team page. The stage loop delegates to subagents through the harness's own agent tool, never to
Orca workers.

### 1.3 What a user without Orca can and cannot do today

| Activity | Without Orca | What is missing |
|---|---|---|
| Shape an EPIC | Yes, fully. A Claude Code session with the `epic-planner` agent in a git worktree. | Nothing. One sentence (`epic-planning:67`) says the Orca bot merges the pull request. |
| Plan | Yes, fully. | Nothing. |
| Deliver a stage | Yes, fully, attended. Subagents, local gates, `merge-ready.sh`, the merge. | The automatic feed of the hand-over at the first prompt (the lead reads `handover.md` itself, as the skill already says). The stage gate works in any Claude Code session if the user copies the `Stop` hook block from the bot page; nothing tells them to. |
| Close an EPIC | Yes, fully. `accept <id>` and `reject <id>` are typed in the session. | Nothing. |
| Release | Yes, fully. | Nothing. |
| Roadmap lead, by hand | Yes: the precheck runs from a terminal (the guide gives the command) and the person starts a session with the lead's prompt. | No page says so as a path of its own. |
| Roadmap lead, unattended | **No.** | The triggers (merge event, hourly tick), the failed-CI automation and the channel that tells the owner an EPIC is blocked exist only as Orca automations and items. |

So the owner's rule is broken in one place: unattended delivery. Everything else already has a plain
path, sometimes undocumented.

### 1.4 The smallest set of changes, ordered by value

1. **Give the unattended lead a plain trigger.** Let `lead-automation.py` render a second form beside
   the Orca one: a cron line, or a GitHub Actions workflow on `pull_request: closed` and `schedule`,
   that runs the precheck and, on exit 0, a headless session with the same prompt. The repository
   already does exactly this for two other skills (`rule-steward/references/schedule.md` and
   `vault-setup/references/scheduler.md` use cron with `claude -p`). This closes the only hard gap.
2. **Make the stage feed's trigger neutral.** Let `stage-feed.py` take the merged pull request from
   an argument or a neutral marker as well as the Orca marker, so the plain trigger of step 1 gets
   the same hand-over feed.
3. **Reword the four normative sentences** so Orca is one binding: requirement C5 ("a trigger
   binding"), `epic-planning:67` ("the lead, or the owner"), the first requirement of spec
   `stage-automation`, and the "decision channel" of `roadmap-lead.md`, which should name the plain
   channel (a comment on the pull request or an issue).
4. **One page "Run the lead without Orca"**, and label the three bot pages and the README rows as
   the optional Orca binding.
5. **Leave the navigator as it is.** Its Orca branch is a wording switch behind an environment
   variable and already has the plain form.

Adjacent, not part of the minimum: a lint check like the existing `opencode_retired` one that keeps
the word out of `skills/` and `agents/` except an allow-list, so the tie does not grow back.

Step 3 changes a durable spec, so by this repository's own rule the work is an EPIC. Appetite: SMALL.

---

## 2. Claude Code

### 2.1 What is Claude-specific

| Kind | In the repository | Count or evidence |
|---|---|---|
| Marketplace and plugin manifests | `.claude-plugin/marketplace.json`; one `bundles/<b>/.claude-plugin/plugin.json` per bundle, with `dependencies`, `hooks`, `types`, `userConfig` | 9 bundles; all generated by `tools/bundle_gen/gen.py` (437 lines) from `bundles.yaml` and `VERSION`; `bundles/` holds 96 symlinks and 62 files |
| Skill frontmatter | `name`, `description`, `license`, `metadata` follow the Agent Skills specification; two Claude-only keys are allowed by lint (`CLAUDE_ONLY_SKILL_KEYS`) | 67 skills; `argument-hint` in 7, `disable-model-invocation` in 6 (11 skills in all); longest description 764 characters, none over 1,024; longest `SKILL.md` 232 lines |
| Skill bodies | Lint `body_agnosticism` forbids `.claude/` paths and CLI command forms outside an allow-list of 4 skills | 53 of 67 skills hold no Claude-specific token in any Markdown file; only 5 `SKILL.md` bodies do (`epic-planning`, `guardrails`, `project-setup`, `skillery-feedback`, `vault-setup`) |
| Named agents | `agents/*.md` with `tools`, `model`, `color`, `skills` (preload), `type`; `disallowedTools` in 9, `effort` in 3 | 18 agents; 17 on `sonnet`, 1 on `opus`; tool lists use Claude tool names, `Agent(<names>)` spawn limits (3 agents) and `mcp__` tool names (3 agents) |
| Hook intents | `hooks.yaml` | 69 intents; bindings: git 31, ci 12, agent 23, mod 14; 34 intents need no harness at all (git or CI only) |
| Hook code (mods) | `mods/*/hooks.json` in Claude's format, commands through `${CLAUDE_PLUGIN_ROOT}` | 6 mods. Five plain ones (96 to 263 lines of `.mjs` each, 940 in all). `navigator`: about 6,190 lines of TypeScript plus an in-app module (`register.tsx`) that only Claude Code's engine loads |
| Hook events and formats | `PreToolUse`, `PostToolUse`, `PostToolUseFailure`, `UserPromptSubmit`, `SessionStart`, `Stop`, `SubagentStart`; input fields `tool_name`, `tool_input.command`, `agent_type`, `agent_id`, `transcript_path`; output by exit 2 with stderr, or JSON `hookSpecificOutput` (`additionalContext`, `permissionDecision`), `decision: block`, `systemMessage` | The navigator and `stop-gate.py` also parse Claude's transcript JSONL |
| Slash commands | `/plugin` (install), `/compact` (`epic-planning:116`, one agent), `/clear`, `/navigator`, `/openspec-*`, `/meaningfy-core:rule-steward` and `/vault-daily` in cron lines | few, all named |
| Tool names in prose | `guardrails/references/activity-tools.md` (a generated table with a "Claude Code" column and a "Fallback" column), `guardrails/assets/role-inventory.json` (tool allow lists and models per role), "the Skill tool" in 9 agents, `ToolSearch` in 4 agents, `AskUserQuestion` in 1 skill page | skills: 3 files, 29 backticked file-tool names; no `TodoWrite`, no plan mode anywhere |
| Model names | `sonnet`, `opus`, `haiku` as the model matrix of `guardrails` §5 and the role inventory; the generator rejects any other alias | 4 skill Markdown files, 18 agents, 15 other skill files |
| Settings and paths | `.claude/settings.json` (`vault-setup` ships a 62-line permissions template), `~/.claude/plugins/cache/...` (`rule-steward`, `rulebook`, `lead-automation.py`), `~/.claude/projects` (`session-retrospective` scripts), `CLAUDE_CONFIG_DIR` (`rulebook/scripts/rules.py`) | 8 skill Markdown files and 15 other skill files hold a `.claude` path |
| Instruction file | `AGENTS.md` canonical (5,229 bytes), `CLAUDE.md` a 573-byte pointer that imports it with `@AGENTS.md`; `project-setup` scaffolds both and a `.claude/` layout | lint `agents_canonical_invariant` |
| MCP | Documented, never committed; `dependencies.yaml` requires a `claude_install` field on every entry; 10 entries are an `.mcp.json` block | by spec `distribution` |
| Installer | None of its own: Claude Code's `/plugin marketplace add ...#releases`. The docs also name `npx skills add meaningfy-ws/skillery#releases` | `setup.adoc` is Claude-only |
| Tests and evaluation | `tools/scenarios/` and `tools/trigger_run.py` drive `claude -p --output-format stream-json`; `.github/workflows/plugin-eval.yml` runs `claude plugin eval`; scenario tests build a scratch `~/.claude` and run `claude plugin install`; `tests/test_bundle_gen.py` pins the `.claude-plugin` paths | every trigger probe and scenario is measured on Claude Code only |

### 2.2 What the repository already holds for other harnesses

Nothing live, and that is a decision, not an oversight:

- Rule **P-0008** (active): "target Claude Code only; opencode is retired and a revival is an EPIC".
  Lint `opencode_retired` fails on the word outside an allow-list.
- A second harness (opencode) was supported until release **v3.24.0** and removed on 2026-11-29.
  The removal commit `03ff1e52` deleted 2,168 lines: an installer (347), a hook plugin (60), a
  library (169), a generated catalogue (629), an agent map (40) and a test (538). The stated reason:
  "every opencode gate still ran and nobody at Meaningfy installed on opencode".
- **ADR-0004** kept four neutral habits on purpose "to keep a revival cheap": `AGENTS.md` canonical,
  strict YAML frontmatter, CLI-agnostic skill bodies, one `VERSION` and one manifest. These are why
  the skills are portable today.
- One trap: `.gitignore` ignores `.agents/` (OpenSpec writes generated skills there). `.agents/skills`
  is the one skills folder Codex, Gemini CLI and Antigravity all read.

### 2.3 What Codex and Google's harness offer today

Source: a documentation lookup on 2026-12-25 (Codex 0.180.0, Gemini CLI 0.74.1). Items marked
*(source)* were read in the tools' code, not their docs. The pages were read through a summarising
fetcher and **I did not re-check them myself, and no Codex, Gemini or Antigravity binary is
installed on this machine**, so treat every row as a claim to test in the first step.

**A fact that changes the question:** Google replaced Gemini CLI with **Antigravity CLI** (`agy`) for
individual accounts on 2026-06-18; Gemini CLI still ships for enterprise and API-key users
([announcement](https://github.com/google-gemini/gemini-cli/discussions/28017)). "Google's harness"
is now two targets. I would aim at Antigravity and treat Gemini CLI as a legacy target.

| Surface | Claude Code (skillery today) | Codex | Gemini CLI | Antigravity CLI |
|---|---|---|---|---|
| Skills | `SKILL.md`, plugin `skills/` | Yes. Reads `name`, `description` only *(source)*; folders `.agents/skills`, `~/.agents/skills`; use by `$name`. Since 0.176 descriptions are left out of the first listing by default. [docs](https://learn.chatgpt.com/docs/build-skills) | Yes. `name`, `description`; `.gemini/skills` or `.agents/skills`; the model calls `activate_skill`, the user confirms. [docs](https://geminicli.com/docs/cli/skills/) | Yes. `.agents/skills`; 20,000-token budget shared with agents and MCP. [docs](https://antigravity.google/docs/skills/) |
| `disable-model-invocation` | frontmatter key | Not read. Equivalent: `policy.allow_implicit_invocation: false` in `agents/openai.yaml` beside the skill | Not read; none documented | `disable-slash-command` only; no equivalent documented |
| Packaging | marketplace + `plugin.json`, with dependencies | Plugins; `.codex-plugin/plugin.json`, and falls back to `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` *(source)*. No plugin agents, no dependencies found. [docs](https://developers.openai.com/plugins/build/plugins) | Extensions, `gemini-extension.json`; skills, hooks, agents (preview), commands, MCP; no dependencies. [docs](https://geminicli.com/docs/extensions/reference/) | Plugins, `.antigravity-plugin/plugin.json`; skills, agents, rules, hooks, MCP; curated marketplace; `agy plugin import claude` (hooks not listed). [docs](https://antigravity.google/docs/build-plugins/) |
| Hooks | 7 events, exit 2 denies | Nearly the same: same event names incl. `SubagentStart` and `Stop`, exit 2 blocks, `CLAUDE_PLUGIN_ROOT` set, `Bash` matcher; edits arrive as `apply_patch`. The plugin page and the hooks page disagree on whether a plugin may ship hooks. [docs](https://learn.chatgpt.com/docs/hooks) | Other names (`BeforeTool`, `AfterTool`, `BeforeAgent`, `SessionStart`), other tool names, exit 2 blocks; `gemini hooks migrate --from-claude` exists *(source)*. [docs](https://geminicli.com/docs/hooks/reference/) | `PreToolUse`, `PostToolUse`, `SessionStart`, `Stop`; **non-zero exits are ignored**, so a deny by exit code fails open. [docs](https://antigravity.google/docs/hooks/) |
| Subagents | Markdown, tool allow list, model, effort, preloaded skills | TOML in `.codex/agents`; model and effort; **no per-agent tool allow list**; depth 1 *(source)*. [docs](https://learn.chatgpt.com/docs/agent-configuration/subagents) | Markdown in `.gemini/agents`; `tools` allow list, model; no nesting. [docs](https://geminicli.com/docs/core/subagents/) | Markdown in `.agents/agents`; `tools`, model `inherit/flash/pro`. [docs](https://antigravity.google/docs/subagents/) |
| Instruction file | `CLAUDE.md` importing `AGENTS.md` | `AGENTS.md` natively, 32 KiB combined, no import. [docs](https://learn.chatgpt.com/docs/agent-configuration/agents-md) | `GEMINI.md`; `AGENTS.md` through `context.fileName`; `@file` imports. [docs](https://geminicli.com/docs/cli/gemini-md/) | `AGENTS.md` and `GEMINI.md`, 24,000 bytes per file. [docs](https://antigravity.google/docs/rules/) |
| `/compact`, `/clear` | both | both | `/compress`, `/clear` | both |
| Tool names | `Read`, `Edit`, `Write`, `Bash`, `Grep`, `Glob`, `Skill`, `Agent`, `AskUserQuestion`, `ToolSearch` | `exec_command`, `apply_patch`, `spawn_agent`, `request_user_input` (Plan mode only), `tool_search`; no read, search or skill tool found *(source)* | `read_file`, `replace`, `write_file`, `run_shell_command`, `grep_search`, `glob`, `activate_skill`, `ask_user`. [docs](https://geminicli.com/docs/reference/tools/) | `read_file`, `edit_file`, `write_file`, `run_command`, `invoke_subagent`, `ask_question` |
| Settings, MCP | `settings.json`, `.mcp.json` | `~/.codex/config.toml`, `[mcp_servers.*]` | `.gemini/settings.json`, `mcpServers` | `.agents/mcp_config.json` |
| Headless run | `claude -p --output-format stream-json` | `codex exec --json`. [docs](https://learn.chatgpt.com/docs/non-interactive-mode) | `gemini -p --output-format stream-json`. [docs](https://geminicli.com/docs/cli/headless/) | `agy -p --output-format` |
| Import from Claude | n/a | `/import` (hooks and tool limits need review). [docs](https://learn.chatgpt.com/docs/import) | hooks only | `agy plugin import claude` |

The Agent Skills specification ([agentskills.io](https://agentskills.io/specification)) is the common
ground: `name`, `description`, optional `license` and `metadata`, the three sub-folders. Skillery
already validates against it. A neutral plugin format exists ("Agent Plugins") but its hooks part is
a draft; not something to build on yet.

**Not confirmed:** whether Codex plugins may ship hooks; whether Codex really installs skillery's
`.claude-plugin` marketplace as it stands; which modes allow Gemini's `ask_user`; how Antigravity
treats unknown frontmatter keys; whether `npx skills add` writes a usable layout for each harness.

### 2.4 Judgement

**Portable as it is**

- The 67 skill folders: frontmatter, bodies, `references/`, `assets/` and the 54 files under
  `scripts/` (Python and shell). The two Claude-only keys are ignored elsewhere, not refused.
- `AGENTS.md`, read natively by Codex and Antigravity.
- The 34 hook intents bound to git or CI only, and all the OpenSpec, roadmap and gate scripts.
- Possibly the whole Claude marketplace on Codex, through its fallback. Untested.

**Needs a thin generated layer per harness, from the sources that exist**

| Output | Single source | Note |
|---|---|---|
| Manifests and catalogue (`gemini-extension.json`, `.antigravity-plugin/plugin.json`, `.codex-plugin/`, `.agents/plugins/marketplace.json`) | `bundles.yaml` + `VERSION`, through `tools/bundle_gen` | The generator already renders two files per bundle from these; this is one more renderer per harness. |
| Agents (Codex TOML, Gemini and Antigravity Markdown) | `agents/*.md` | Needs one tool-name map and one model map per harness. The retired agent map was 40 lines. |
| `agents/openai.yaml` for the 6 skills that must not fire by themselves | the `disable-model-invocation` key | Codex only. |
| Hook configuration for the five plain mods | `mods/<m>/hooks.json` (keep Claude's format as the source) | Codex takes it almost unchanged. Gemini needs renamed events and tools plus a few lines in each script to read its input shape. |
| The tool table | `guardrails/assets/role-inventory.json` | `activity-tools.md` is already generated with one column per CLI and a fallback column; add columns. |
| Install pages and the dependency register | `dependencies.yaml` | It carried per-harness install fields before the retirement. |

**No equivalent: lost or degraded**

- **The navigator.** Its in-app module runs only in Claude Code's engine, and its hook half replays
  Claude's transcript format. It is the largest single piece of Claude-bound code (about 6,190
  lines). I would not port it; other harnesses get the method without the guard.
- **Tool limits on agents in Codex.** No per-agent allow list, so "read-only reviewer" is a request,
  not a bound. The `Agent(<names>)` spawn limits have no equivalent anywhere.
- **Deny hooks in Antigravity.** If non-zero exits are ignored, `no-shell-edits`, `no-poll-loops`
  and `lawyer-refusals` cannot deny by exit code there. The last one is a safety rule (the lawyer
  never sends, signs or registers), so the legal bundle should not ship there until this is tested.
- **Preloaded skills** (`skills:` in agent frontmatter) and **plugin dependencies** (eight bundles
  require `meaningfy-core`): no equivalent found; both become a sentence of instruction.
- **Nesting.** Codex allows one level and Gemini CLI none. Skillery's leads are main sessions, so
  the stage loop fits, but a lead cannot itself be delegated.
- **The model matrix.** `sonnet`, `opus`, `haiku` in `guardrails`, the role inventory and the
  navigator's spawn rule mean nothing elsewhere; each harness needs its own three names.
- **Structured questions in Codex** outside Plan mode.
- **Three skills that are about Claude Code itself**: `session-retrospective` (reads
  `~/.claude/projects`), the permissions part of `vault-setup`, the schedule of `rule-steward`.
- **Proof.** Trigger probes and scenarios run on Claude Code only. On another harness a skill would
  ship with no evidence that it fires, against the repository's own "proven triggers" rule. Codex
  hiding descriptions from the first listing by default makes this a real risk, not a formality.

**The lesson of the retired second harness.** The cost then was not the generated files. It was
that every change paid for two targets in `make validate` and CI. Whatever is built now should
render the other harnesses **at release only** (in `releases.yml`), with one smoke test per harness
there, and add no gate to the daily loop. That keeps P-0008's benefit (one target while developing).

### 2.5 Size, and the first step

| Scope | Appetite |
|---|---|
| Skills only, for Codex and Antigravity: layout, install page, one smoke test each | SMALL |
| Plus the 18 agents and the five plain hooks for Codex | MEDIUM |
| The same for Codex and for Google's harness, with release-time smoke tests | LARGE |
| Parity: navigator, tested triggers and scenarios on three harnesses | HUGE; not recommended |

**Recommendation.** Decide the Google target first (Antigravity, in my view). Then take the SMALL
scope as the first bet, and decide on agents and hooks from what it teaches.

**First step, a TINY spike before any EPIC:** on a scratch machine, install the `releases` branch
into Codex (through its Claude-marketplace fallback, then through `.agents/skills`) and into
Antigravity (`agy plugin import claude`, then `.agents/skills`). Run two skills in each, one plain
(`clarity-gate`) and one that delegates (`epic-delivery` on a scratch repository). Record what loads,
what fires and what breaks. It settles every "not confirmed" row above at almost no cost. It also
needs the owner's word on rule P-0008, which today forbids the work.

---

## 3. What I did not check

- I ran no Codex, Gemini or Antigravity binary: none is installed here. Section 2.3 rests on a web
  lookup I did not re-verify page by page.
- I ran no test and no `make validate`; this is a reading of the files.
- The 120 archived change files that name Orca were counted, not read.
- I did not test `npx skills add` against any harness, nor Orca's automation commands.
- Windows behaviour, and the private contents of the bot's folder outside the repository.
